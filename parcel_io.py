import json
import os
import re
import zipfile
from dataclasses import dataclass
from urllib.parse import urlencode

from qgis.PyQt.QtCore import QEventLoop, QTimer, QUrl
from qgis.PyQt.QtNetwork import QNetworkReply, QNetworkRequest
from qgis.core import (
    Qgis,
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,
    QgsMessageLog,
    QgsNetworkAccessManager,
    QgsProject,
    QgsRectangle,
    QgsVectorLayer,
    QgsWkbTypes,
)

_POLYGON_GEOMETRY = (
    Qgis.GeometryType.Polygon
    if hasattr(Qgis, "GeometryType") and hasattr(Qgis.GeometryType, "Polygon")
    else QgsWkbTypes.GeometryType.PolygonGeometry
)

from .sources import (
    ADDRESS_FIELD_CANDIDATES,
    APN_FIELD_CANDIDATES,
    ONLINE_SOURCES,
    PLUGIN_VERSION,
)

ARCGIS_GEOCODER_URL = (
    "https://geocode.arcgis.com/arcgis/rest/services/World/GeocodeServer/findAddressCandidates"
)
ARCGIS_REVERSE_GEOCODER_URL = (
    "https://geocode.arcgis.com/arcgis/rest/services/World/GeocodeServer/reverseGeocode"
)
ARCGIS_ONLINE_SEARCH_URL = "https://www.arcgis.com/sharing/rest/search"

_DISCOVERED_US_CACHE = {}

US_STATE_TOKENS = (
    "AL|AK|AZ|AR|CA|CO|CT|DE|FL|GA|HI|ID|IL|IN|IA|KS|KY|LA|ME|MD|MA|MI|MN|MS|MO|"
    "MT|NE|NV|NH|NJ|NM|NY|NC|ND|OH|OK|OR|PA|RI|SC|SD|TN|TX|UT|VT|VA|WA|WV|WI|WY|DC|"
    "ALABAMA|ALASKA|ARIZONA|ARKANSAS|CALIFORNIA|COLORADO|CONNECTICUT|DELAWARE|"
    "FLORIDA|GEORGIA|HAWAII|IDAHO|ILLINOIS|INDIANA|IOWA|KANSAS|KENTUCKY|LOUISIANA|"
    "MAINE|MARYLAND|MASSACHUSETTS|MICHIGAN|MINNESOTA|MISSISSIPPI|MISSOURI|MONTANA|"
    "NEBRASKA|NEVADA|NEW HAMPSHIRE|NEW JERSEY|NEW MEXICO|NEW YORK|NORTH CAROLINA|"
    "NORTH DAKOTA|OHIO|OKLAHOMA|OREGON|PENNSYLVANIA|RHODE ISLAND|SOUTH CAROLINA|"
    "SOUTH DAKOTA|TENNESSEE|TEXAS|UTAH|VERMONT|VIRGINIA|WASHINGTON|WEST VIRGINIA|"
    "WISCONSIN|WYOMING"
)
_STATE_SPLIT_RE = re.compile(rf"\b(?:{US_STATE_TOKENS})\b(?:\s+\d{{5}}(?:-\d{{4}})?)?\s*$", re.IGNORECASE)


@dataclass
class ParcelCandidate:
    name: str
    source: str
    source_type: str
    status: str = ""
    apn_field: str = ""
    feature_count: int = -1
    crs_authid: str = ""
    valid: bool = False
    geometry_ok: bool = False
    companions_ok: bool = True


def _lower_field_map(layer):
    return {f.name().upper(): f.name() for f in layer.fields()}


def detect_apn_field_from_names(field_names):
    by_upper = {str(name).upper(): str(name) for name in (field_names or [])}
    for candidate in APN_FIELD_CANDIDATES:
        if candidate.upper() in by_upper:
            return by_upper[candidate.upper()]

    for name in field_names or []:
        n = str(name).upper().replace(" ", "_")
        if "APN" in n:
            return str(name)
    for name in field_names or []:
        n = str(name).upper().replace(" ", "_")
        if "PARCEL" in n and any(k in n for k in ("ID", "NO", "NUM", "NUMBER", "LABEL")):
            return str(name)
    if "PARCEL" in by_upper:
        return by_upper["PARCEL"]
    return ""


def detect_address_field_from_names(field_names):
    by_upper = {str(name).upper(): str(name) for name in (field_names or [])}
    for candidate in ADDRESS_FIELD_CANDIDATES:
        if candidate.upper() in by_upper:
            return by_upper[candidate.upper()]
    for name in field_names or []:
        n = str(name).upper()
        if ("SITUS" in n or "SITE" in n or "PHYSICAL" in n or "PROP" in n) and "ADDR" in n:
            return str(name)
    return ""


def detect_apn_field(layer):
    return detect_apn_field_from_names([f.name() for f in layer.fields()])


def _validate_vector_source(name, source, source_type, companions_ok=True):
    c = ParcelCandidate(name=name, source=source, source_type=source_type)
    c.companions_ok = companions_ok
    layer = QgsVectorLayer(source, name, "ogr")
    if not layer.isValid():
        c.status = "Invalid"
        return c

    c.valid = True
    c.geometry_ok = QgsWkbTypes.geometryType(layer.wkbType()) == _POLYGON_GEOMETRY
    try:
        c.feature_count = int(layer.featureCount())
    except Exception:
        c.feature_count = -1
    c.crs_authid = layer.crs().authid() if layer.crs().isValid() else "Unknown"
    c.apn_field = detect_apn_field(layer)

    messages = []
    if not c.geometry_ok:
        messages.append("Not Polygon")
    if not c.apn_field:
        messages.append("APN not detected")
    if not companions_ok:
        messages.append("SHP incomplete")
    if not messages:
        messages.append("Ready")
    c.status = "; ".join(messages)
    return c


def _shp_companions_ok(shp_path):
    stem, _ = os.path.splitext(shp_path)
    return os.path.exists(stem + ".dbf") and os.path.exists(stem + ".shx")


def scan_shapefile(shp_path):
    name = os.path.splitext(os.path.basename(shp_path))[0]
    return _validate_vector_source(
        name=name,
        source=os.path.abspath(shp_path),
        source_type="SHP",
        companions_ok=_shp_companions_ok(shp_path),
    )


def scan_vector_file(file_path, source_type="GPKG"):
    name = os.path.splitext(os.path.basename(file_path))[0]
    return _validate_vector_source(
        name=name,
        source=os.path.abspath(file_path),
        source_type=source_type,
        companions_ok=True,
    )


def scan_zip(zip_path):
    results = []
    abs_zip = os.path.abspath(zip_path)
    try:
        with zipfile.ZipFile(abs_zip, "r") as zf:
            names = zf.namelist()
    except Exception:
        return results

    lower = {n.lower(): n for n in names}
    shp_names = [n for n in names if n.lower().endswith(".shp")]
    for internal in shp_names:
        stem = internal[:-4]
        companions_ok = (stem + ".dbf").lower() in lower and (stem + ".shx").lower() in lower
        vsi_zip = abs_zip.replace("\\", "/")
        source = "/vsizip/" + vsi_zip + "/" + internal
        results.append(
            _validate_vector_source(
                name=os.path.splitext(os.path.basename(internal))[0],
                source=source,
                source_type="ZIP/SHP",
                companions_ok=companions_ok,
            )
        )
    return results


def scan_path(path):
    """Scan local SHP, GPKG, GeoJSON, ZIP, or folder (up to 3 levels deep) for parcel layers."""
    results = []
    path = os.path.abspath(path)
    if os.path.isfile(path):
        low = path.lower()
        if low.endswith(".shp"):
            results.append(scan_shapefile(path))
        elif low.endswith(".gpkg"):
            results.append(scan_vector_file(path, "GPKG"))
        elif low.endswith(".geojson") or low.endswith(".json"):
            results.append(scan_vector_file(path, "GeoJSON"))
        elif low.endswith(".zip"):
            results.extend(scan_zip(path))
        return results

    if not os.path.isdir(path):
        return results

    root_depth = path.rstrip(os.sep).count(os.sep)
    for root, dirs, files in os.walk(path):
        depth = root.rstrip(os.sep).count(os.sep) - root_depth
        if depth >= 3:
            dirs[:] = []
        parent_hint = os.path.basename(root).lower()
        for fn in files:
            full = os.path.join(root, fn)
            low = fn.lower()
            name_hint = (
                "parcel" in low
                or "apn" in low
                or "parcel" in parent_hint
                or "apn" in parent_hint
            )
            if low.endswith(".shp"):
                candidate = scan_shapefile(full)
                if candidate.apn_field or name_hint:
                    results.append(candidate)
            elif low.endswith(".gpkg"):
                candidate = scan_vector_file(full, "GPKG")
                if candidate.apn_field or name_hint:
                    results.append(candidate)
            elif low.endswith(".geojson"):
                candidate = scan_vector_file(full, "GeoJSON")
                if candidate.apn_field or name_hint:
                    results.append(candidate)
            elif low.endswith(".zip") and ("parcel" in low or "apn" in low):
                results.extend(scan_zip(full))

    results.sort(
        key=lambda c: (
            0 if (c.valid and c.geometry_ok and c.apn_field) else 1,
            0 if c.valid else 1,
            c.name.lower(),
        )
    )
    return results


def normalize_layer_url(url):
    url = (url or "").strip().rstrip("/")
    if url.lower().endswith("/query"):
        url = url[:-6].rstrip("/")
    return url


def query_url(layer_url):
    return normalize_layer_url(layer_url) + "/query"


def transform_canvas_extent_to_service(canvas, service_wkid):
    extent = canvas.extent()
    src = canvas.mapSettings().destinationCrs()
    dst = QgsCoordinateReferenceSystem(f"EPSG:{int(service_wkid)}")
    if not src.isValid():
        raise RuntimeError("Current QGIS project CRS is invalid.")
    if not dst.isValid():
        raise RuntimeError(f"Invalid service EPSG: {service_wkid}.")
    if src == dst:
        return QgsRectangle(extent)
    tx = QgsCoordinateTransform(src, dst, QgsProject.instance())
    return tx.transformBoundingBox(extent)


def transform_canvas_center_wgs84(canvas):
    center = canvas.extent().center()
    src = canvas.mapSettings().destinationCrs()
    dst = QgsCoordinateReferenceSystem("EPSG:4326")
    if not src.isValid() or src == dst:
        return center.x(), center.y()
    tx = QgsCoordinateTransform(src, dst, QgsProject.instance())
    pt = tx.transform(center)
    return pt.x(), pt.y()


def detect_us_source_by_lonlat(lon, lat, subregion="", state_abbr=""):
    """Return the ONLINE_SOURCES key matching the given US (lon, lat), county, or state."""
    norm_state = (state_abbr or "").strip().upper()
    norm_sub = re.sub(r"\b(?:county|parish|borough)\b", "", str(subregion or ""), flags=re.I).strip().lower().replace(" ", "_")

    if norm_sub:
        if norm_sub in ONLINE_SOURCES:
            cfg = ONLINE_SOURCES[norm_sub]
            if not norm_state or cfg.get("state") == norm_state:
                return norm_sub
        if norm_state:
            prefixed = f"{norm_state.lower()}_{norm_sub}"
            if prefixed in ONLINE_SOURCES:
                return prefixed
        for key, cfg in ONLINE_SOURCES.items():
            if cfg.get("county") == norm_sub and (not norm_state or cfg.get("state") == norm_state):
                return key

    if norm_state:
        for key, cfg in ONLINE_SOURCES.items():
            if cfg.get("state") == norm_state and cfg.get("county") == "*":
                return key

    try:
        lon = float(lon)
        lat = float(lat)
    except Exception:
        return ""

    # Ignore uninitialized (0, 0) canvas centers outside the US
    if abs(lon) < 1e-6 and abs(lat) < 1e-6:
        return ""

    county_matches = []
    state_matches = []
    for key, cfg in ONLINE_SOURCES.items():
        bbox = cfg.get("bbox_wgs84")
        if not bbox:
            continue
        xmin, ymin, xmax, ymax = bbox
        if xmin <= lon <= xmax and ymin <= lat <= ymax:
            cx = 0.5 * (xmin + xmax)
            cy = 0.5 * (ymin + ymax)
            dist2 = (lon - cx) ** 2 + (lat - cy) ** 2
            if cfg.get("county") == "*":
                state_matches.append((dist2, key))
            else:
                county_matches.append((dist2, key))

    if county_matches:
        county_matches.sort(key=lambda x: x[0])
        return county_matches[0][1]
    if state_matches:
        state_matches.sort(key=lambda x: x[0])
        return state_matches[0][1]
    return ""


def detect_az_county_by_lonlat(lon, lat, subregion=""):
    """Backward-compatible wrapper returning a matched source key (or '' if outside built-in coverage)."""
    return detect_us_source_by_lonlat(lon, lat, subregion=subregion)


def _await_reply_json(reply, timeout_ms=60000):
    timed_out = [False]
    if not reply.isFinished():
        loop = QEventLoop()
        timer = QTimer()
        timer.setSingleShot(True)

        def _on_timeout():
            timed_out[0] = True
            loop.quit()

        timer.timeout.connect(_on_timeout)
        reply.finished.connect(loop.quit)
        timer.start(int(timeout_ms))
        loop.exec()
        timer.stop()

    if timed_out[0] or not reply.isFinished():
        reply.abort()
        reply.deleteLater()
        raise TimeoutError("Online request timed out.")

    # Explicit enum comparison is required for PyQt6 / QGIS 4.x where
    # QNetworkReply.NetworkError is a strict Enum (bool(NoError) is True).
    if reply.error() != QNetworkReply.NetworkError.NoError:
        msg = reply.errorString() or str(reply.error())
        reply.deleteLater()
        raise RuntimeError(f"Network error: {msg}")

    raw = bytes(reply.readAll())
    reply.deleteLater()
    try:
        data = json.loads(raw.decode("utf-8"))
    except Exception as exc:
        snippet = raw[:240].decode("utf-8", errors="replace")
        raise RuntimeError(f"Server did not return JSON: {snippet}") from exc

    if isinstance(data, dict) and data.get("error"):
        err = data["error"]
        raise RuntimeError(f"ArcGIS service error: {err.get('message', err)}")
    return data


def _network_get_json(url, timeout_ms=60000):
    request = QNetworkRequest(QUrl(url))
    request.setRawHeader(b"User-Agent", f"QGIS-Parcel-APN-Data-Manager/{PLUGIN_VERSION}".encode("utf-8"))
    if hasattr(request, "setTransferTimeout"):
        request.setTransferTimeout(int(timeout_ms))
    reply = QgsNetworkAccessManager.instance().get(request)
    return _await_reply_json(reply, timeout_ms=timeout_ms)


def _network_post_json(url, params, timeout_ms=60000):
    """Send ArcGIS REST queries via HTTP POST to avoid HTTP 414 URI Too Long on large objectIds/WHERE lists."""
    request = QNetworkRequest(QUrl(url))
    request.setRawHeader(b"User-Agent", f"QGIS-Parcel-APN-Data-Manager/{PLUGIN_VERSION}".encode("utf-8"))
    request.setHeader(QNetworkRequest.KnownHeaders.ContentTypeHeader, "application/x-www-form-urlencoded")
    if hasattr(request, "setTransferTimeout"):
        request.setTransferTimeout(int(timeout_ms))
    payload = urlencode(params).encode("utf-8")
    reply = QgsNetworkAccessManager.instance().post(request, payload)
    return _await_reply_json(reply, timeout_ms=timeout_ms)


def esri_json_to_geojson(data):
    """Convert an ArcGIS Esri JSON FeatureSet (f=json) into a standard GeoJSON FeatureCollection.

    Enables fallback support for older county ArcGIS Server instances that reject f=geojson.
    """
    if isinstance(data, dict) and data.get("type") == "FeatureCollection":
        return data
    features = []
    for raw_feat in (data.get("features") or []) if isinstance(data, dict) else []:
        props = dict(raw_feat.get("attributes") or {})
        geom = raw_feat.get("geometry") or {}
        rings = geom.get("rings")
        geo_geom = None
        if rings:
            geo_geom = {"type": "Polygon", "coordinates": rings}
        elif "x" in geom and "y" in geom:
            geo_geom = {"type": "Point", "coordinates": [geom["x"], geom["y"]]}
        elif geom.get("paths"):
            paths = geom["paths"]
            if len(paths) == 1:
                geo_geom = {"type": "LineString", "coordinates": paths[0]}
            else:
                geo_geom = {"type": "MultiLineString", "coordinates": paths}
        if geo_geom is not None:
            features.append({
                "type": "Feature",
                "properties": props,
                "geometry": geo_geom,
            })
    return {"type": "FeatureCollection", "features": features}


def _query_geojson_with_fallback(layer_url, params, timeout_ms=60000, use_post=False):
    """Query an ArcGIS layer requesting GeoJSON, with automatic fallback to Esri JSON conversion."""
    url = query_url(layer_url)
    p_geo = dict(params)
    p_geo["f"] = "geojson"
    try:
        data = _network_post_json(url, p_geo, timeout_ms=timeout_ms) if use_post else _network_get_json(
            url + "?" + urlencode(p_geo), timeout_ms=timeout_ms
        )
        if isinstance(data, dict) and data.get("type") == "FeatureCollection":
            return data
    except Exception as exc:
        QgsMessageLog.logMessage(f"GeoJSON query fallback to Esri JSON: {exc}", "ParcelAPNManager", Qgis.MessageLevel.Info)

    p_esri = dict(params)
    p_esri["f"] = "json"
    data = _network_post_json(url, p_esri, timeout_ms=timeout_ms) if use_post else _network_get_json(
        url + "?" + urlencode(p_esri), timeout_ms=timeout_ms
    )
    return esri_json_to_geojson(data)


def inspect_arcgis_layer_metadata(layer_url):
    """Fetch ArcGIS layer ?f=json metadata to detect wkid, APN field, and address field."""
    base = normalize_layer_url(layer_url)
    if not base:
        return {}
    if not re.search(r"/(?:FeatureServer|MapServer)/\d+$", base, flags=re.I):
        base = base.rstrip("/") + "/0"
    data = _network_get_json(base + "?f=json", timeout_ms=20000)
    sr = (
        (data.get("extent") or {}).get("spatialReference")
        or data.get("sourceSpatialReference")
        or data.get("spatialReference")
        or {}
    )
    wkid = sr.get("latestWkid") or sr.get("wkid")
    if not wkid:
        parent = re.sub(r"/\d+$", "", base)
        try:
            pdata = _network_get_json(parent + "?f=json", timeout_ms=12000)
            psr = (
                (pdata.get("fullExtent") or {}).get("spatialReference")
                or pdata.get("spatialReference")
                or {}
            )
            wkid = psr.get("latestWkid") or psr.get("wkid") or 3857
        except Exception:
            wkid = 3857
    fields = [f.get("name") for f in (data.get("fields") or []) if f.get("name")]
    apn_field = detect_apn_field_from_names(fields)
    addr_field = detect_address_field_from_names(fields)
    return {
        "layer_url": base,
        "name": data.get("name") or "Custom",
        "geometry_type": data.get("geometryType") or "",
        "wkid": int(wkid) if str(wkid).isdigit() else 3857,
        "fields": fields,
        "apn_field": apn_field,
        "address_field": addr_field,
    }


def reverse_geocode_us_point(lon, lat):
    """Return {'county', 'state_abbr', 'state_name', 'city'} for any WGS84 point in the US."""
    params = {
        "location": f"{float(lon):.6f},{float(lat):.6f}",
        "f": "json",
    }
    try:
        data = _network_get_json(ARCGIS_REVERSE_GEOCODER_URL + "?" + urlencode(params), timeout_ms=15000)
        addr = data.get("address") or {}
        return {
            "county": addr.get("Subregion") or "",
            "state_abbr": addr.get("RegionAbbr") or "",
            "state_name": addr.get("Region") or "",
            "city": addr.get("City") or "",
        }
    except Exception:
        return {"county": "", "state_abbr": "", "state_name": "", "city": ""}


def _point_intersects_layer(lon, lat, layer_url, timeout_ms=10000):
    """Quickly verify that a discovered ArcGIS layer actually contains polygon data at (lon, lat)."""
    params = {
        "where": "1=1",
        "geometry": f"{float(lon):.6f},{float(lat):.6f}",
        "geometryType": "esriGeometryPoint",
        "inSR": "4326",
        "spatialRel": "esriSpatialRelIntersects",
        "returnCountOnly": "true",
        "f": "json",
    }
    try:
        data = _network_get_json(query_url(layer_url) + "?" + urlencode(params), timeout_ms=timeout_ms)
        return int(data.get("count", 0)) > 0
    except Exception:
        return False


def discover_us_parcel_service(lon, lat, county="", state_abbr="", state_name=""):
    """Resolve a US Parcel ArcGIS service for any location across all 50 US states.

    1) Checks built-in verified ONLINE_SOURCES by county, state, or bbox.
    2) Reverse-geocodes (lon, lat) if county/state are not yet known.
    3) Dynamically searches ArcGIS Online public Feature/Map Services for that US County/State
       and verifies spatial coverage at (lon, lat) before accepting.
    4) Returns None (with location info attached via last lookup) instead of silently falling back to AZ.
    """
    matched_key = detect_us_source_by_lonlat(lon, lat, subregion=county, state_abbr=state_abbr)
    if matched_key and matched_key in ONLINE_SOURCES:
        return dict(ONLINE_SOURCES[matched_key])

    if not county or not state_abbr:
        rev = reverse_geocode_us_point(lon, lat)
        county = county or rev.get("county", "")
        state_abbr = state_abbr or rev.get("state_abbr", "")
        state_name = state_name or rev.get("state_name", "")
        matched_key = detect_us_source_by_lonlat(lon, lat, subregion=county, state_abbr=state_abbr)
        if matched_key and matched_key in ONLINE_SOURCES:
            return dict(ONLINE_SOURCES[matched_key])

    cache_key = f"{state_abbr.upper()}_{county.lower()}".strip("_")
    if cache_key and cache_key in _DISCOVERED_US_CACHE:
        cached = _DISCOVERED_US_CACHE[cache_key]
        return dict(cached) if cached else None

    clean_county = re.sub(r"\b(?:county|parish|borough)\b", "", county or "", flags=re.I).strip()
    if clean_county and (state_abbr or state_name):
        q = (
            f'title:Parcels AND ("{clean_county} County" OR "{clean_county}") '
            f'AND ("{state_abbr}" OR "{state_name}") '
            f'AND (type:"Feature Service" OR type:"Map Service")'
        )
        params = {"q": q, "num": "10", "sortField": "numViews", "sortOrder": "desc", "f": "json"}
        fallback_candidate = None
        try:
            search_data = _network_get_json(ARCGIS_ONLINE_SEARCH_URL + "?" + urlencode(params), timeout_ms=20000)
            for item in search_data.get("results") or []:
                raw_url = item.get("url") or ""
                if not raw_url or "tiles.arcgis.com" in raw_url:
                    continue
                if "FeatureServer" not in raw_url and "MapServer" not in raw_url:
                    continue
                try:
                    meta = inspect_arcgis_layer_metadata(raw_url)
                    if meta.get("geometry_type") != "esriGeometryPolygon":
                        continue
                    apn_f = meta.get("apn_field") or "APN"
                    addr_f = meta.get("address_field") or ""
                    short = f"{state_abbr}_{clean_county.replace(' ', '')}" if state_abbr else clean_county.replace(" ", "")
                    cfg = {
                        "state": state_abbr.upper(),
                        "county": clean_county.lower(),
                        "short_name": short or "US_Parcels",
                        "layer_url": meta["layer_url"],
                        "wkid": meta["wkid"],
                        "address_layer_url": meta["layer_url"],
                        "address_field": addr_f,
                        "address_city_field": "",
                        "address_zip_field": "",
                        "address_apn_field": apn_f,
                        "apn_search_fields": [apn_f] if apn_f else [],
                    }
                    # Verify that the candidate layer actually covers (lon, lat) so similarly-named
                    # counties in other states or toy datasets are not selected.
                    if _point_intersects_layer(lon, lat, meta["layer_url"]):
                        if cache_key:
                            _DISCOVERED_US_CACHE[cache_key] = cfg
                        return dict(cfg)
                    if fallback_candidate is None:
                        fallback_candidate = cfg
                except Exception as exc:
                    QgsMessageLog.logMessage(str(exc), "ParcelAPNManager", Qgis.MessageLevel.Info)
        except Exception as exc:
            QgsMessageLog.logMessage(str(exc), "ParcelAPNManager", Qgis.MessageLevel.Info)

        if fallback_candidate is not None:
            if cache_key:
                _DISCOVERED_US_CACHE[cache_key] = fallback_candidate
            return dict(fallback_candidate)

    return None


def _extent_params(extent, service_wkid):
    return {
        "where": "1=1",
        "geometry": f"{extent.xMinimum()},{extent.yMinimum()},{extent.xMaximum()},{extent.yMaximum()}",
        "geometryType": "esriGeometryEnvelope",
        "inSR": str(int(service_wkid)),
        "spatialRel": "esriSpatialRelIntersects",
        "f": "json",
    }


def count_online_parcels(extent, layer_url, service_wkid):
    params = _extent_params(extent, service_wkid)
    params["returnCountOnly"] = "true"
    data = _network_post_json(query_url(layer_url), params, timeout_ms=45000)
    return int(data.get("count", 0))


def get_online_object_ids(extent, layer_url, service_wkid):
    params = _extent_params(extent, service_wkid)
    params["returnIdsOnly"] = "true"
    data = _network_post_json(query_url(layer_url), params, timeout_ms=60000)
    ids = data.get("objectIds") or []
    return [int(v) for v in ids]


def download_online_geojson(
    extent,
    layer_url,
    service_wkid,
    page_size=500,
    progress_callback=None,
    cancel_check=None,
):
    """Download parcels in extent via HTTP POST pagination with automatic Esri JSON fallback and cancel support."""
    object_ids = get_online_object_ids(extent, layer_url, service_wkid)
    if not object_ids:
        return {"type": "FeatureCollection", "features": []}

    merged = None
    total = len(object_ids)
    for start in range(0, total, page_size):
        if cancel_check and cancel_check():
            raise InterruptedError("Download canceled by user.")
        chunk = object_ids[start:start + page_size]
        params = {
            "objectIds": ",".join(str(x) for x in chunk),
            "outFields": "*",
            "returnGeometry": "true",
            "outSR": "4326",
        }
        data = _query_geojson_with_fallback(layer_url, params, timeout_ms=120000, use_post=True)
        if merged is None:
            merged = {k: v for k, v in data.items() if k != "features"}
            merged["features"] = []
        merged["features"].extend(data.get("features", []))
        if progress_callback:
            progress_callback(min(start + len(chunk), total), total)
    return merged or {"type": "FeatureCollection", "features": []}


# ---------------- Address & APN lookup helpers ----------------

def is_probable_apn_query(value):
    """Return True if user input looks like a US APN / Folio / PIN / Parcel ID rather than a street address.

    Supports nationwide formats including:
      - Arizona 3-part dashed/compact APNs: 219-47-413, 219-47-413A, 21947413
      - Florida 13-digit Folio: 3040120010010 or 01-3124-001-0010
      - Wisconsin / Minnesota / Indiana 12-18 digit PINs: 27163-3402921410080, 564130801801
      - Connecticut / NY slashed/dotted SBLs: 25/022/000019, 123.45-2-18
      - MassGIS LOC_ID: F_684115_2928985
      - Prefixed input: APN 219-47-413, PIN: 0600100001
    """
    text = (value or "").strip().strip('"').strip("'")
    if not text:
        return False
    if "\\" in text or ("/" in text and not re.fullmatch(r"\d{1,5}/\d{1,5}/\d{1,8}[A-Za-z]?", text)):
        text = re.split(r"[\\/]", text.rstrip("\\/"))[-1]
    text = re.sub(r"^(?:APN|PARCEL|PIN|FOLIO|SBL)[:\s#_-]*", "", text, flags=re.I).strip()
    if not text:
        return False

    # If it contains street-type words, treat as address (not APN)
    if re.search(r"\b(?:ST|STREET|RD|ROAD|AVE|AVENUE|DR|DRIVE|LN|LANE|PL|PLACE|CT|COURT|BLVD|WAY|PKWY|HWY|TRL|CIR)\b", text, re.I):
        return False

    # Dashed/underscored/slashed/dotted/spaced multi-segment numeric parcel IDs (2 to 5 segments)
    if re.fullmatch(r"[A-Za-z]?\d{1,6}(?:[-_./\s]\d{1,16}){1,4}[A-Za-z]?", text):
        digits_only = re.sub(r"\D", "", text)
        if len(digits_only) >= 5:
            return True
    # MassGIS-style F_684115_2928985 or alphanumeric code with >=6 digits and no spaces
    if re.fullmatch(r"[A-Za-z]{1,3}[-_]?\d{5,14}(?:[-_]\d{4,10})?[A-Za-z]?", text):
        return True
    # Compact 7-18 digit APN/Folio/PIN with optional trailing letter
    if re.fullmatch(r"\d{7,18}[A-Za-z]?", text):
        return True
    return False


def normalize_apn_input(value):
    """Return (formatted_apn, compact_apn) from an APN/Folio/PIN input string."""
    text = (value or "").strip().strip('"').strip("'")
    if "\\" in text or ("/" in text and not re.fullmatch(r"\d{1,5}/\d{1,5}/\d{1,8}[A-Za-z]?", text)):
        text = re.split(r"[\\/]", text.rstrip("\\/"))[-1]
    text = re.sub(r"^(?:APN|PARCEL|PIN|FOLIO|SBL)[:\s#_-]*", "", text, flags=re.I).strip().upper()
    compact = re.sub(r"[^A-Z0-9]", "", text)
    if re.search(r"[-_./\s]", text):
        # Preserve slashes/dots if present (e.g. CT 25/022/000019 or NY SBL), normalize spaces/underscores to '-'
        if "/" in text or "." in text:
            formatted = re.sub(r"\s+", "", text)
        else:
            formatted = re.sub(r"[-_\s]+", "-", text).strip("-")
    elif re.fullmatch(r"\d{8,9}[A-Z]?", compact):
        formatted = f"{compact[:3]}-{compact[3:5]}-{compact[5:]}"
    else:
        formatted = compact
    return formatted, compact


def normalize_address_input(value):
    """Normalize a typed address or an underscore-based project-folder name."""
    text = (value or "").strip().strip('"').strip("'")
    if not text:
        return ""

    text = re.split(r"[\\/]", text.rstrip("\\/"))[-1]
    text = re.sub(r"\.(shp|zip|gpkg|geojson)$", "", text, flags=re.I)
    text = text.replace("_", " ")
    text = re.sub(r"\s+", " ", text).strip()

    parts = text.split()
    if len(parts) >= 2 and re.fullmatch(r"\d{5,}", parts[0]):
        street_idx = None
        for i, token in enumerate(parts[1:], start=1):
            cleaned = token.strip(" ,.;()[]{}")
            if re.fullmatch(r"\d{1,6}[A-Za-z]?", cleaned):
                street_idx = i
                break
        if street_idx is not None or len(parts[0]) >= 6:
            parts = parts[street_idx:] if street_idx is not None else parts[1:]

    direction_map = {
        "NORTH": "N", "SOUTH": "S", "EAST": "E", "WEST": "W",
        "NORTHEAST": "NE", "NORTHWEST": "NW", "SOUTHEAST": "SE", "SOUTHWEST": "SW",
    }
    suffix_map = {
        "STREET": "ST", "ST": "ST",
        "ROAD": "RD", "RD": "RD",
        "DRIVE": "DR", "DR": "DR",
        "PLACE": "PL", "PL": "PL",
        "LANE": "LN", "LN": "LN",
        "COURT": "CT", "CT": "CT",
        "AVENUE": "AVE", "AVE": "AVE",
        "BOULEVARD": "BLVD", "BLVD": "BLVD",
        "HIGHWAY": "HWY", "HWY": "HWY",
        "PARKWAY": "PKWY", "PKWY": "PKWY",
        "TRAIL": "TRL", "TRL": "TRL",
        "TERRACE": "TER", "TER": "TER",
        "CIRCLE": "CIR", "CIR": "CIR",
        "WAY": "WAY",
    }

    normalized = []
    for token in parts:
        t = token.strip(" ,.;()[]{}").upper()
        if not t:
            continue
        t = direction_map.get(t, t)
        t = suffix_map.get(t, t)
        normalized.append(t)
    return " ".join(normalized)


def extract_street_portion(raw_address, normalized_address):
    """Extract the street portion before comma/city/state/ZIP for street-only SQL LIKE matching."""
    raw = (raw_address or "").strip()
    if "," in raw:
        before_comma = normalize_address_input(raw.split(",", 1)[0])
        if before_comma:
            return before_comma

    cleaned = _STATE_SPLIT_RE.sub("", normalized_address or "").strip(" ,")
    cleaned = re.sub(r"\s+\d{5}(?:-\d{4})?\s*$", "", cleaned).strip(" ,")
    return cleaned or normalized_address


def _sql_escape_literal(text):
    return (text or "").replace("'", "''")


def search_online_apn(apn_text, layer_url, apn_fields=None, result_limit=30):
    """Search an online ArcGIS Parcel layer by APN/Folio/PIN using HTTP POST + Esri JSON fallback."""
    formatted, compact = normalize_apn_input(apn_text)
    if not compact:
        return formatted, {"type": "FeatureCollection", "features": []}

    fields = [f for f in (apn_fields or []) if f]
    if not fields:
        try:
            meta = inspect_arcgis_layer_metadata(layer_url)
            if meta.get("apn_field"):
                fields = [meta["apn_field"]]
        except Exception as exc:
            QgsMessageLog.logMessage(str(exc), "ParcelAPNManager", Qgis.MessageLevel.Info)
    if not fields:
        fields = ["APN_DASH", "APN"]

    candidates = [c for c in dict.fromkeys([formatted, compact]) if c]

    clauses = []
    for f in fields:
        col = f.replace('"', "")
        for cand in candidates:
            esc = _sql_escape_literal(cand)
            clauses.append(f"UPPER(CAST({col} AS VARCHAR(64))) LIKE '%{esc}%'")

    where = " OR ".join(clauses) if clauses else "1=0"
    params = {
        "where": where,
        "outFields": "*",
        "returnGeometry": "true",
        "outSR": "4326",
        "resultRecordCount": str(int(result_limit)),
    }
    try:
        data = _query_geojson_with_fallback(layer_url, params, timeout_ms=60000, use_post=True)
    except Exception:
        clauses_simple = []
        for f in fields:
            col = f.replace('"', "")
            for cand in candidates:
                esc = _sql_escape_literal(cand)
                clauses_simple.append(f"UPPER({col}) LIKE '%{esc}%'")
        params["where"] = " OR ".join(clauses_simple) if clauses_simple else "1=0"
        data = _query_geojson_with_fallback(layer_url, params, timeout_ms=60000, use_post=True)

    return formatted, data


def geocode_us_address(address_text, max_locations=5, bias_lonlat=None):
    """Geocode any US address using the public ArcGIS World Geocoder."""
    query = (address_text or "").strip()
    if not query:
        return []

    params = {
        "SingleLine": query,
        "countryCode": "USA",
        "outFields": "StAddr,City,Subregion,Region,RegionAbbr,Postal,Match_addr",
        "maxLocations": str(int(max_locations)),
        "f": "json",
    }
    if bias_lonlat and len(bias_lonlat) == 2:
        try:
            lon, lat = float(bias_lonlat[0]), float(bias_lonlat[1])
            if not (abs(lon) < 1e-6 and abs(lat) < 1e-6):
                params["location"] = f"{lon:.5f},{lat:.5f}"
        except Exception as exc:
            QgsMessageLog.logMessage(str(exc), "ParcelAPNManager", Qgis.MessageLevel.Info)

    try:
        data = _network_get_json(ARCGIS_GEOCODER_URL + "?" + urlencode(params), timeout_ms=25000)
    except Exception:
        return []

    results = []
    for cand in data.get("candidates") or []:
        if (cand.get("score") or 0) < 70:
            continue
        loc = cand.get("location") or {}
        lon = loc.get("x")
        lat = loc.get("y")
        if lon is None or lat is None:
            continue
        attrs = cand.get("attributes") or {}
        results.append({
            "lon": float(lon),
            "lat": float(lat),
            "address": attrs.get("StAddr") or cand.get("address") or query,
            "city": attrs.get("City") or "",
            "county": attrs.get("Subregion") or "",
            "state": attrs.get("RegionAbbr") or "",
            "state_name": attrs.get("Region") or "",
            "zip": attrs.get("Postal") or "",
            "match_addr": cand.get("address") or "",
        })
    return results


def query_parcel_at_point(lon, lat, layer_url, result_limit=10):
    """Query an ArcGIS polygon Parcel layer by WGS84 point-in-polygon intersection."""
    params = {
        "where": "1=1",
        "geometry": f"{float(lon):.7f},{float(lat):.7f}",
        "geometryType": "esriGeometryPoint",
        "inSR": "4326",
        "spatialRel": "esriSpatialRelIntersects",
        "outFields": "*",
        "returnGeometry": "true",
        "outSR": "4326",
        "resultRecordCount": str(int(result_limit)),
    }
    return _query_geojson_with_fallback(layer_url, params, timeout_ms=45000, use_post=False)


def search_online_address(
    address_text,
    layer_url,
    address_field="PHYSICAL_ADDRESS",
    result_limit=30,
    fallback_point_layer_url="",
    apn_fields=None,
    bias_lonlat=None,
):
    """Search an ArcGIS polygon layer for a property address (or APN) and return GeoJSON.

    1) If input looks like an APN/Folio/PIN, searches APN fields directly.
    2) Otherwise searches address_field via SQL LIKE (stripping city/state/ZIP across all 50 states).
    3) If SQL LIKE returns 0 features (or address_field is empty), geocodes the address with
       map-center bias and performs a spatial point-in-polygon query on the parcel layer.
    """
    if is_probable_apn_query(address_text):
        formatted, data = search_online_apn(
            address_text,
            fallback_point_layer_url or layer_url,
            apn_fields=apn_fields,
            result_limit=result_limit,
        )
        return f"APN {formatted}", data

    normalized = normalize_address_input(address_text)
    if not normalized:
        return normalized, {"type": "FeatureCollection", "features": []}

    street_only = extract_street_portion(address_text, normalized)
    query_tokens = [t for t in (street_only or normalized).split() if t]

    if address_field and layer_url and query_tokens:
        wildcard = "%" + "%".join(_sql_escape_literal(t) for t in query_tokens) + "%"
        field = address_field.replace('"', "")
        where = f"UPPER({field}) LIKE '{wildcard}'"
        params = {
            "where": where,
            "outFields": "*",
            "returnGeometry": "true",
            "outSR": "4326",
            "resultRecordCount": str(int(result_limit)),
        }
        try:
            data = _query_geojson_with_fallback(layer_url, params, timeout_ms=60000, use_post=True)
            if data.get("type") == "FeatureCollection" and data.get("features"):
                return normalized, data
        except Exception as exc:
            QgsMessageLog.logMessage(str(exc), "ParcelAPNManager", Qgis.MessageLevel.Info)

    # Fallback: Geocode raw address with current map center bias -> spatial point-in-polygon query
    geocode_query = (address_text or "").strip() if "," in (address_text or "") else normalized
    candidates = geocode_us_address(geocode_query, max_locations=3, bias_lonlat=bias_lonlat)
    target_url = normalize_layer_url(fallback_point_layer_url or layer_url)
    if candidates and target_url:
        merged_features = []
        seen_keys = set()
        for cand in candidates:
            try:
                fc = query_parcel_at_point(cand["lon"], cand["lat"], target_url, result_limit=5)
                for feat in fc.get("features") or []:
                    props = feat.setdefault("properties", {})
                    if not props.get(address_field or "PHYSICAL_ADDRESS") and not props.get("PHYSICAL_ADDRESS"):
                        props["PHYSICAL_ADDRESS"] = cand.get("address") or normalized
                    if not props.get("PHYSICAL_CITY"):
                        props["PHYSICAL_CITY"] = cand.get("city") or ""
                    if not props.get("PHYSICAL_ZIP"):
                        props["PHYSICAL_ZIP"] = cand.get("zip") or ""
                    key = json.dumps(feat.get("geometry"), sort_keys=True)
                    if key not in seen_keys:
                        seen_keys.add(key)
                        merged_features.append(feat)
            except Exception as exc:
                QgsMessageLog.logMessage(str(exc), "ParcelAPNManager", Qgis.MessageLevel.Info)
        if merged_features:
            return normalized, {"type": "FeatureCollection", "features": merged_features}

    return normalized, {"type": "FeatureCollection", "features": []}
