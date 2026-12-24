import csv
import json
import os
import re
import uuid
from datetime import datetime

from qgis.PyQt.QtCore import QSettings, Qt, QStandardPaths, QUrl
from qgis.PyQt.QtGui import QColor, QDesktopServices
from qgis.PyQt.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QProgressBar,
    QScrollArea,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)
from qgis.core import (
    Qgis,
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,
    QgsDatumTransform,
    QgsExpression,
    QgsFeatureRequest,
    QgsFillSymbol,
    QgsGeometry,
    QgsMessageLog,
    QgsPalLayerSettings,
    QgsPointXY,
    QgsProject,
    QgsRasterLayer,
    QgsRectangle,
    QgsSingleSymbolRenderer,
    QgsTextBufferSettings,
    QgsTextFormat,
    QgsVectorFileWriter,
    QgsVectorLayer,
    QgsVectorLayerSimpleLabeling,
    QgsWkbTypes,
)
from qgis.gui import QgsMapToolEmitPoint, QgsRubberBand

_POLYGON_GEOMETRY = (
    Qgis.GeometryType.Polygon
    if hasattr(Qgis, "GeometryType") and hasattr(Qgis.GeometryType, "Polygon")
    else QgsWkbTypes.GeometryType.PolygonGeometry
)

from .parcel_io import (
    count_online_parcels,
    detect_apn_field,
    detect_us_source_by_lonlat,
    discover_us_parcel_service,
    download_online_geojson,
    geocode_us_address,
    inspect_arcgis_layer_metadata,
    is_probable_apn_query,
    normalize_address_input,
    normalize_layer_url,
    query_parcel_at_point,
    reverse_geocode_us_point,
    scan_path,
    search_online_address,
    search_online_apn,
    transform_canvas_center_wgs84,
    transform_canvas_extent_to_service,
)
from .i18n import (
    EXTENT_PROMPT_TEXTS,
    READY_TEXTS,
    SUPPORTED_LANG_CODES,
    SUPPORTED_LANG_SET,
    format_msg,
    translate,
)
from .sources import (
    ACRES_FIELD_CANDIDATES,
    ADDRESS_FIELD_CANDIDATES,
    ADDRESS_RESULT_LIMIT,
    APN_FIELD_CANDIDATES,
    AUTO_US_KEY,
    EXPORT_FORMATS,
    LANGUAGES,
    LEGAL_FIELD_CANDIDATES,
    ONLINE_SOFT_LIMIT,
    ONLINE_SOURCES,
    OWNER_FIELD_CANDIDATES,
    PLUGIN_NAME,
    SERVICE_PAGE_SIZE,
    SETTINGS_ROOT,
    SQFT_FIELD_CANDIDATES,
    VALUE_FIELD_CANDIDATES,
    ZONING_FIELD_CANDIDATES,
    resolve_official_parcel_url,
    sanitize_http_url,
)


class ParcelDialog(QWidget):
    def __init__(self, iface, parent=None):
        super().__init__(parent or iface.mainWindow())
        self.iface = iface
        self.canvas = iface.mapCanvas()
        self.settings = QSettings()
        self.candidates = []
        self._current_layer_id = None
        self.current_apn_field = ""
        self._current_local_layer_id = None
        self._current_online_layer_id = None
        self.address_features = []
        self.address_normalized = ""
        self._custom_meta = {}
        self._custom_bookmarks = []
        self._active_search_cfg = {}
        self._cancel_download_flag = False
        self.map_tool = None
        self.previous_map_tool = None
        self.preview_band = None
        self.lang = self.settings.value(f"{SETTINGS_ROOT}/ui_lang", "en", type=str)
        if self.lang not in SUPPORTED_LANG_SET:
            self.lang = "en"

        self._load_bookmarks()
        self.setObjectName("ParcelAPNDataManagerPanel")
        self.setMinimumWidth(420)
        self._build_ui()
        self._restore_settings()
        self._retranslate_ui()

    @staticmethod
    def _resolve_layer(layer_id):
        if not layer_id:
            return None
        try:
            layer = QgsProject.instance().mapLayer(layer_id)
            if layer is not None and layer.isValid():
                return layer
        except RuntimeError:
            return None
        return None

    @property
    def current_layer(self):
        return self._resolve_layer(self._current_layer_id)

    @current_layer.setter
    def current_layer(self, layer):
        try:
            self._current_layer_id = layer.id() if layer is not None else None
        except RuntimeError:
            self._current_layer_id = None

    @property
    def current_local_layer(self):
        return self._resolve_layer(self._current_local_layer_id)

    @current_local_layer.setter
    def current_local_layer(self, layer):
        try:
            self._current_local_layer_id = layer.id() if layer is not None else None
        except RuntimeError:
            self._current_local_layer_id = None

    @property
    def current_online_layer(self):
        return self._resolve_layer(self._current_online_layer_id)

    @current_online_layer.setter
    def current_online_layer(self, layer):
        try:
            self._current_online_layer_id = layer.id() if layer is not None else None
        except RuntimeError:
            self._current_online_layer_id = None

    def tr(self, zh, en, es="", fr=""):
        return translate(self.lang, zh, en, es=es, fr=fr)

    # ---------------- Bookmarks ----------------

    def _load_bookmarks(self):
        raw = self.settings.value(f"{SETTINGS_ROOT}/customBookmarks", "[]", type=str)
        try:
            data = json.loads(raw)
            self._custom_bookmarks = [b for b in data if isinstance(b, dict) and b.get("url")]
        except Exception:
            self._custom_bookmarks = []

    def _save_bookmarks(self):
        try:
            self.settings.setValue(
                f"{SETTINGS_ROOT}/customBookmarks",
                json.dumps(self._custom_bookmarks, ensure_ascii=False),
            )
        except Exception as exc:
            QgsMessageLog.logMessage(str(exc), PLUGIN_NAME, Qgis.MessageLevel.Info)

    # ---------------- Map overlays & cleanup ----------------

    def _clear_preview(self):
        if self.preview_band is not None:
            try:
                self.preview_band.reset(_POLYGON_GEOMETRY)
            except Exception as exc:
                QgsMessageLog.logMessage(str(exc), PLUGIN_NAME, Qgis.MessageLevel.Info)

    def cleanup_map_overlays(self):
        try:
            if self.map_tool and self.canvas.mapTool() == self.map_tool:
                if self.previous_map_tool and self.previous_map_tool != self.map_tool:
                    self.canvas.setMapTool(self.previous_map_tool)
                else:
                    self.canvas.unsetMapTool(self.map_tool)
        except Exception as exc:
            QgsMessageLog.logMessage(str(exc), PLUGIN_NAME, Qgis.MessageLevel.Info)
        self._clear_preview()

    def _ensure_preview_band(self):
        if self.preview_band is None:
            self.preview_band = QgsRubberBand(self.canvas, _POLYGON_GEOMETRY)
            self.preview_band.setColor(QColor(0, 140, 255, 235))
            self.preview_band.setFillColor(QColor(0, 180, 255, 65))
            self.preview_band.setWidth(2.5)
        return self.preview_band

    def _geojson_geom_to_qgs(self, geom_dict):
        if not isinstance(geom_dict, dict):
            return None
        gtype = geom_dict.get("type")
        coords = geom_dict.get("coordinates")
        if not coords:
            return None
        try:
            if gtype == "Polygon":
                rings = [[QgsPointXY(float(pt[0]), float(pt[1])) for pt in ring] for ring in coords if ring]
                return QgsGeometry.fromPolygonXY(rings) if rings else None
            if gtype == "MultiPolygon":
                polys = [
                    [[QgsPointXY(float(pt[0]), float(pt[1])) for pt in ring] for ring in poly if ring]
                    for poly in coords if poly
                ]
                return QgsGeometry.fromMultiPolygonXY(polys) if polys else None
        except Exception as exc:
            QgsMessageLog.logMessage(str(exc), PLUGIN_NAME, Qgis.MessageLevel.Info)
        return None

    def _preview_selected_features_on_map(self, features, zoom=True):
        self._clear_preview()
        if not features:
            return
        band = self._ensure_preview_band()
        wgs84 = QgsCoordinateReferenceSystem("EPSG:4326")
        dst = self.canvas.mapSettings().destinationCrs()
        tx = QgsCoordinateTransform(wgs84, dst, QgsProject.instance()) if (dst.isValid() and dst != wgs84) else None

        combined_bbox = None
        for feat in features:
            qgeom = self._geojson_geom_to_qgs(feat.get("geometry"))
            if qgeom is None or qgeom.isEmpty():
                continue
            if tx is not None:
                try:
                    qgeom.transform(tx)
                except Exception as exc:
                    QgsMessageLog.logMessage(str(exc), PLUGIN_NAME, Qgis.MessageLevel.Info)
                    continue
            band.addGeometry(qgeom, None)
            bb = qgeom.boundingBox()
            if combined_bbox is None:
                combined_bbox = QgsRectangle(bb)
            else:
                combined_bbox.combineExtentWith(bb)

        if zoom and combined_bbox is not None and not combined_bbox.isNull():
            rect = QgsRectangle(combined_bbox)
            if rect.isEmpty():
                rect.grow(50.0)
            else:
                rect.scale(2.2)
            self.canvas.setExtent(rect)
        self.canvas.refresh()

    # ---------------- UI Construction ----------------

    def _build_ui(self):
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        self.scroll = QScrollArea(self)
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        outer_layout.addWidget(self.scroll)

        self.content = QWidget()
        self.content.setMinimumWidth(395)
        self.scroll.setWidget(self.content)

        root = QVBoxLayout(self.content)
        root.setContentsMargins(8, 6, 8, 8)
        root.setSpacing(6)

        # Clean 2-part header: toolbar row + intro text
        top_controls = QHBoxLayout()
        top_controls.setSpacing(5)
        self.btn_basemap = QPushButton()
        self.btn_basemap.clicked.connect(self.add_us_basemap)
        self.btn_support = QPushButton("☕ Support")
        self.btn_support.clicked.connect(
            lambda: QDesktopServices.openUrl(QUrl("https://ko-fi.com/susnzhe"))
        )
        self.lang_combo = QComboBox()
        self.lang_combo.setFixedWidth(108)
        for label, code in LANGUAGES:
            self.lang_combo.addItem(label, code)
        idx = self.lang_combo.findData(self.lang)
        self.lang_combo.setCurrentIndex(idx if idx >= 0 else 0)
        self.lang_combo.currentIndexChanged.connect(self._on_language_changed)
        self.btn_language = self.lang_combo
        top_controls.addWidget(self.btn_basemap)
        top_controls.addStretch(1)
        top_controls.addWidget(self.btn_support)
        top_controls.addWidget(self.lang_combo)
        root.addLayout(top_controls)

        self.intro = QLabel()
        self.intro.setWordWrap(True)
        root.addWidget(self.intro)

        self.tabs = QTabWidget()
        self.tabs.setUsesScrollButtons(False)
        self.local_tab = self._build_local_tab()
        self.online_tab = self._build_online_tab()
        self.tabs.addTab(self.local_tab, "")
        self.tabs.addTab(self.online_tab, "")
        self.tabs.setCurrentIndex(1)  # Open directly to Online Parcel tab by default
        root.addWidget(self.tabs, 1)

        self.search_box = QGroupBox()
        search_layout = QHBoxLayout(self.search_box)
        search_layout.setContentsMargins(6, 6, 6, 6)
        self.search_label = QLabel("APN:")
        self.apn_search = QLineEdit()
        self.apn_search.returnPressed.connect(self.search_loaded_apn)
        self.btn_search_apn = QPushButton()
        self.btn_search_apn.clicked.connect(self.search_loaded_apn)
        search_layout.addWidget(self.search_label)
        search_layout.addWidget(self.apn_search, 1)
        search_layout.addWidget(self.btn_search_apn)
        root.addWidget(self.search_box)

        bottom = QHBoxLayout()
        self.status = QLabel()
        self.status.setWordWrap(True)
        self.close_btn = QPushButton()
        self.close_btn.clicked.connect(self.close)
        bottom.addWidget(self.status, 1)
        bottom.addWidget(self.close_btn)
        root.addLayout(bottom)

    def _build_local_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(6)

        self.local_source_box = QGroupBox()
        source_layout = QGridLayout(self.local_source_box)
        source_layout.setContentsMargins(6, 6, 6, 6)
        self.local_path = QLineEdit()
        self.btn_file = QPushButton()
        self.btn_folder = QPushButton()
        self.btn_scan = QPushButton()
        self.btn_file.clicked.connect(self.choose_local_file)
        self.btn_folder.clicked.connect(self.choose_local_folder)
        self.btn_scan.clicked.connect(self.scan_local)
        source_layout.addWidget(self.local_path, 0, 0, 1, 4)
        source_layout.addWidget(self.btn_file, 1, 0)
        source_layout.addWidget(self.btn_folder, 1, 1)
        source_layout.addWidget(self.btn_scan, 1, 2)
        source_layout.setColumnStretch(3, 1)
        layout.addWidget(self.local_source_box)

        self.local_table = QTableWidget(0, 7)
        self.local_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.local_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.local_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.local_table.horizontalHeader().setStretchLastSection(True)
        self.local_table.doubleClicked.connect(self.load_selected_local)
        layout.addWidget(self.local_table, 1)

        action_row = QHBoxLayout()
        self.chk_label = QCheckBox()
        self.chk_label.setChecked(True)
        self.chk_label.toggled.connect(self._toggle_local_labels_live)
        self.btn_load = QPushButton()
        self.btn_load.clicked.connect(self.load_selected_local)
        action_row.addWidget(self.chk_label)
        action_row.addStretch(1)
        action_row.addWidget(self.btn_load)
        layout.addLayout(action_row)
        return tab

    def _build_online_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(6)

        self.online_source_box = QGroupBox()
        form = QFormLayout(self.online_source_box)
        form.setContentsMargins(6, 6, 6, 6)
        self.source_combo = QComboBox()
        self.source_combo.currentIndexChanged.connect(self._online_source_changed)
        self.service_url = QLineEdit()
        self.service_epsg = QSpinBox()
        self.service_epsg.setRange(1, 999999)
        self.service_epsg.setValue(3857)
        self.btn_detect_service = QPushButton()
        self.btn_detect_service.clicked.connect(self.detect_custom_service)
        self.btn_save_bookmark = QPushButton()
        self.btn_save_bookmark.clicked.connect(self.save_custom_bookmark)
        self.btn_del_bookmark = QPushButton()
        self.btn_del_bookmark.clicked.connect(self.delete_selected_bookmark)
        epsg_row = QHBoxLayout()
        epsg_row.setContentsMargins(0, 0, 0, 0)
        epsg_row.setSpacing(4)
        epsg_row.addWidget(self.service_epsg, 1)
        epsg_row.addWidget(self.btn_detect_service, 0)
        epsg_row.addWidget(self.btn_save_bookmark, 0)
        epsg_row.addWidget(self.btn_del_bookmark, 0)
        self.lbl_source = QLabel()
        self.lbl_url = QLabel()
        self.lbl_epsg = QLabel()
        form.addRow(self.lbl_source, self.source_combo)
        form.addRow(self.lbl_url, self.service_url)
        form.addRow(self.lbl_epsg, epsg_row)
        layout.addWidget(self.online_source_box)

        self.online_info = QLabel()
        self.online_info.setWordWrap(True)
        layout.addWidget(self.online_info)

        # Section 2: Address / Folder / APN / Batch APNs / Map Click + Live Preview + Property Card
        self.address_box = QGroupBox()
        address_layout = QVBoxLayout(self.address_box)
        address_layout.setContentsMargins(6, 6, 6, 6)
        address_layout.setSpacing(5)

        address_input_row = QHBoxLayout()
        address_input_row.setSpacing(4)
        self.lbl_address = QLabel()
        self.address_search = QLineEdit()
        self.btn_address_search = QPushButton()
        self.btn_address_search.clicked.connect(self.search_address_online)
        self.address_search.returnPressed.connect(self.search_address_online)
        address_input_row.addWidget(self.lbl_address)
        address_input_row.addWidget(self.address_search, 1)
        address_input_row.addWidget(self.btn_address_search)
        address_layout.addLayout(address_input_row)

        quick_tools_row = QHBoxLayout()
        quick_tools_row.setSpacing(4)
        self.btn_pick_map_parcel = QPushButton()
        self.btn_pick_map_parcel.clicked.connect(self.activate_pick_parcel_on_map)
        self.btn_address_folder = QPushButton()
        self.btn_address_folder.clicked.connect(self.choose_address_folder)
        self.btn_batch_apns = QPushButton()
        self.btn_batch_apns.clicked.connect(self.batch_search_apns)
        quick_tools_row.addWidget(self.btn_pick_map_parcel, 1)
        quick_tools_row.addWidget(self.btn_address_folder, 1)
        quick_tools_row.addWidget(self.btn_batch_apns, 1)
        address_layout.addLayout(quick_tools_row)

        pick_opts_row = QHBoxLayout()
        pick_opts_row.setSpacing(8)
        self.chk_continuous_pick = QCheckBox()
        self.chk_continuous_pick.setChecked(False)
        self.chk_sync_project_output = QCheckBox()
        self.chk_sync_project_output.setChecked(True)
        pick_opts_row.addWidget(self.chk_continuous_pick)
        pick_opts_row.addWidget(self.chk_sync_project_output, 1)
        address_layout.addLayout(pick_opts_row)

        self.address_normalized_label = QLabel()
        self.address_normalized_label.setWordWrap(True)
        address_layout.addWidget(self.address_normalized_label)

        self.address_table = QTableWidget(0, 4)
        self.address_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.address_table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.address_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.address_table.horizontalHeader().setStretchLastSection(True)
        self.address_table.itemSelectionChanged.connect(self._on_address_selection_changed)
        self.address_table.doubleClicked.connect(self.download_selected_address_parcel)
        self.address_table.setMaximumHeight(165)
        address_layout.addWidget(self.address_table)

        # Assessor Property Summary Card
        self.prop_summary = QLabel()
        self.prop_summary.setWordWrap(True)
        self.prop_summary.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.prop_summary.setStyleSheet(
            "background: rgba(128,128,128,0.08); border: 1px solid rgba(128,128,128,0.22); "
            "border-radius: 4px; padding: 5px; font-size: 11px;"
        )
        self.prop_summary.setVisible(False)
        address_layout.addWidget(self.prop_summary)

        self.address_result_status = QLabel()
        self.address_result_status.setWordWrap(True)
        address_layout.addWidget(self.address_result_status)

        address_action_row = QHBoxLayout()
        address_action_row.setSpacing(4)
        self.btn_copy_apn = QPushButton()
        self.btn_copy_apn.clicked.connect(self.copy_selected_parcel_info)
        self.btn_copy_apn.setEnabled(False)
        self.btn_open_assessor = QPushButton()
        self.btn_open_assessor.clicked.connect(self.open_official_assessor_page)
        self.btn_open_assessor.setEnabled(False)
        self.btn_export_csv = QPushButton()
        self.btn_export_csv.clicked.connect(self.export_results_csv)
        self.btn_export_csv.setEnabled(False)
        self.btn_clear_results = QPushButton()
        self.btn_clear_results.clicked.connect(self.clear_address_results)
        self.btn_clear_results.setEnabled(False)
        self.btn_download_address = QPushButton()
        self.btn_download_address.clicked.connect(self.download_selected_address_parcel)
        self.btn_download_address.setEnabled(False)
        address_action_row.addWidget(self.btn_copy_apn)
        address_action_row.addWidget(self.btn_open_assessor)
        address_action_row.addWidget(self.btn_export_csv)
        address_action_row.addWidget(self.btn_clear_results)
        address_action_row.addStretch(1)
        address_action_row.addWidget(self.btn_download_address)
        address_layout.addLayout(address_action_row)
        layout.addWidget(self.address_box)

        # Section 3: Current Map Extent
        self.extent_box = QGroupBox()
        extent_layout = QFormLayout(self.extent_box)
        extent_layout.setContentsMargins(6, 6, 6, 6)
        self.extent_info = QLabel()
        self.extent_info.setWordWrap(True)
        self.check_btn = QPushButton()
        self.check_btn.clicked.connect(self.check_online_extent)
        self.lbl_extent_status = QLabel()
        extent_layout.addRow(self.lbl_extent_status, self.extent_info)
        extent_layout.addRow("", self.check_btn)
        layout.addWidget(self.extent_box)

        # Section 4: Output Folder & Format
        self.output_box = QGroupBox()
        output_layout = QGridLayout(self.output_box)
        output_layout.setContentsMargins(6, 6, 6, 6)
        self.output_dir = QLineEdit()
        self.btn_output = QPushButton()
        self.btn_output.clicked.connect(self.choose_output_folder)
        self.lbl_output_folder = QLabel()
        self.lbl_export_fmt = QLabel()
        self.export_fmt_combo = QComboBox()
        for label, code in EXPORT_FORMATS:
            self.export_fmt_combo.addItem(label, code)
        output_layout.addWidget(self.lbl_output_folder, 0, 0)
        output_layout.addWidget(self.output_dir, 0, 1)
        output_layout.addWidget(self.btn_output, 0, 2)
        output_layout.addWidget(self.lbl_export_fmt, 1, 0)
        output_layout.addWidget(self.export_fmt_combo, 1, 1, 1, 2)
        layout.addWidget(self.output_box)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        layout.addWidget(self.progress)

        row = QHBoxLayout()
        self.chk_online_label = QCheckBox()
        self.chk_online_label.setChecked(True)
        self.chk_online_label.toggled.connect(self._toggle_online_labels_live)
        self.btn_cancel_extent = QPushButton()
        self.btn_cancel_extent.setEnabled(False)
        self.btn_cancel_extent.clicked.connect(self._request_cancel_download)
        self.btn_download = QPushButton()
        self.btn_download.clicked.connect(self.download_current_extent)
        row.addWidget(self.chk_online_label)
        row.addStretch(1)
        row.addWidget(self.btn_cancel_extent)
        row.addWidget(self.btn_download)
        layout.addLayout(row)
        layout.addStretch(1)
        return tab

    # ---------------- Language ----------------

    def _on_language_changed(self, _idx=0):
        lang = self.lang_combo.currentData() or "en"
        self.lang = lang if lang in SUPPORTED_LANG_SET else "en"
        self.settings.setValue(f"{SETTINGS_ROOT}/ui_lang", self.lang)
        self._retranslate_ui()

    def toggle_language(self):
        order = SUPPORTED_LANG_CODES
        nxt = order[(order.index(self.lang) + 1) % len(order)] if self.lang in order else "en"
        self.lang = nxt
        self.settings.setValue(f"{SETTINGS_ROOT}/ui_lang", self.lang)
        idx = self.lang_combo.findData(self.lang)
        if idx >= 0:
            self.lang_combo.blockSignals(True)
            self.lang_combo.setCurrentIndex(idx)
            self.lang_combo.blockSignals(False)
        self._retranslate_ui()

    def _retranslate_ui(self):
        self.intro.setText(self.tr(
            "全美通用 Parcel/APN 地块管理器（内置 16 个全州官方源 + 21 个核心县源，覆盖全美 50 州）。支持点击高亮预览、连续取地块、批量 APN 导出及 GPKG/SHP/DXF。",
            "Nationwide US Parcel/APN Manager (16 official statewide + 21 major county services + 50-state discovery). Live map preview, continuous pick, batch APNs & GPKG/SHP/DXF export.",
            "Gestor Nacional de Parcelas/APN de EE. UU. (16 fuentes estatales + 21 condales + 50 estados). Vista previa en mapa, selección continua, lotes APN y exportación GPKG/SHP/DXF.",
            "Gestionnaire national de parcelles/APN US (16 sources d'État + 21 comtés + 50 États). Aperçu carte, clic continu, lot APN et export GPKG/SHP/DXF.",
        ))
        self.btn_basemap.setText(self.tr("卫星底图", "Satellite Basemap", "Mapa Base", "Fond Carte"))
        self.btn_basemap.setToolTip(self.tr(
            "一键加载 Esri 全球高清卫星影像底图（置于图层树最底层）",
            "Add Esri World Imagery satellite basemap at the bottom of the layer tree",
            "Añadir mapa base satelital Esri World Imagery al fondo del árbol de capas",
            "Ajouter le fond satellite Esri World Imagery tout en bas de l'arbre des couches",
        ))
        self.btn_support.setText(self.tr("☕ 赞赏", "☕ Support", "☕ Apoyar", "☕ Soutenir"))
        self.btn_support.setToolTip(self.tr(
            "如果本插件帮到了您的项目，欢迎在 Ko-fi 请作者喝杯咖啡：https://ko-fi.com/susnzhe",
            "Support open-source development on Ko-fi: https://ko-fi.com/susnzhe",
            "Apoyar el desarrollo en Ko-fi: https://ko-fi.com/susnzhe",
            "Soutenir le développement sur Ko-fi : https://ko-fi.com/susnzhe",
        ))
        idx = self.lang_combo.findData(self.lang)
        if idx >= 0 and self.lang_combo.currentIndex() != idx:
            self.lang_combo.blockSignals(True)
            self.lang_combo.setCurrentIndex(idx)
            self.lang_combo.blockSignals(False)

        self.tabs.setTabText(0, self.tr("本地地块", "Local Parcel", "Parcela Local", "Parcelle Locale"))
        self.tabs.setTabText(1, self.tr("在线地块", "Online Parcel", "Parcela en Línea", "Parcelle en Ligne"))

        self.search_box.setTitle(self.tr("已加载图层 APN 定位", "Search APN in Loaded Layer", "Buscar APN en Capa Cargada", "Rechercher APN dans la Couche"))
        self.apn_search.setPlaceholderText(self.tr("例如：219-47-413、3040120010010（回车直接定位）", "e.g. 219-47-413 or 3040120010010 (press Enter)", "Ej.: 219-47-413 o 3040120010010 (Enter)", "Ex. : 219-47-413 ou 3040120010010 (Entrée)"))
        self.btn_search_apn.setText(self.tr("选择并缩放", "Select + Zoom", "Seleccionar + Zoom", "Sélectionner + Zoom"))
        if self.status.text() in READY_TEXTS:
            self.status.setText(self.tr("就绪", "Ready", "Listo", "Prêt"))
        self.close_btn.setText(self.tr("关闭", "Close", "Cerrar", "Fermer"))

        self.local_source_box.setTitle(self.tr("1. 扫描本地 Parcel 数据 (SHP / GPKG / GeoJSON / ZIP)", "1. Scan Local Parcel Data (SHP / GPKG / GeoJSON / ZIP)", "1. Escanear Datos Locales (SHP / GPKG / GeoJSON / ZIP)", "1. Analyser Données Locales (SHP / GPKG / GeoJSON / ZIP)"))
        self.local_path.setPlaceholderText(self.tr(
            "选择 SHP、GPKG、GeoJSON、ZIP 或 GIS 文件夹",
            "Choose a SHP, GPKG, GeoJSON, ZIP, or GIS folder",
            "Elija un SHP, GPKG, GeoJSON, ZIP o carpeta GIS",
            "Choisir un SHP, GPKG, GeoJSON, ZIP ou dossier SIG",
        ))
        self.btn_file.setText(self.tr("选择文件", "Choose File", "Archivo", "Fichier"))
        self.btn_folder.setText(self.tr("选择文件夹", "Choose Folder", "Carpeta", "Dossier"))
        self.btn_scan.setText(self.tr("扫描", "Scan", "Escanear", "Analyser"))
        self.local_table.setHorizontalHeaderLabels([
            self.tr("数据集", "Dataset", "Conjunto", "Jeu de données"),
            self.tr("类型", "Type", "Tipo", "Type"),
            self.tr("状态", "Status", "Estado", "État"),
            self.tr("APN字段", "APN Field", "Campo APN", "Champ APN"),
            self.tr("地块数", "Features", "Objetos", "Entités"),
            self.tr("坐标系", "CRS", "SRC", "SCR"),
            self.tr("来源", "Source", "Origen", "Source"),
        ])
        for row, c in enumerate(self.candidates):
            if row < self.local_table.rowCount():
                status_item = self.local_table.item(row, 2)
                if status_item is not None:
                    status_item.setText(self._localize_scan_status(c.status))
                crs_item = self.local_table.item(row, 5)
                if crs_item is not None:
                    crs_item.setText(
                        self.tr("未知", "Unknown", "Desconocido", "Inconnu")
                        if c.crs_authid in ("", "Unknown")
                        else c.crs_authid
                    )
        self.chk_label.setText(self.tr("显示 APN 数字（实时开关）", "Show APN labels (live toggle)", "Mostrar etiquetas APN (en vivo)", "Afficher étiquettes APN (en direct)"))
        self.btn_load.setText(self.tr("加载选中地块", "Load Selected Parcel", "Cargar Parcela Seleccionada", "Charger la Parcelle Sélectionnée"))

        self.online_source_box.setTitle(self.tr("1. 全美在线数据源（37 个内置官方源 + 50 州自动发现）", "1. Nationwide US Data Source (37 Verified Sources + 50-State Discovery)", "1. Fuente de EE. UU. (37 fuentes verificadas + 50 estados)", "1. Source US (37 sources vérifiées + 50 États)"))
        self.lbl_source.setText(self.tr("数据源：", "Source:", "Fuente:", "Source :"))
        self.lbl_url.setText(self.tr("图层 URL：", "Layer URL:", "URL de capa:", "URL couche :"))
        self.lbl_epsg.setText(self.tr("服务 EPSG：", "Service EPSG:", "EPSG:", "EPSG :"))
        self.btn_detect_service.setText(self.tr("探测", "Detect", "Detectar", "Détecter"))
        self.btn_save_bookmark.setText(self.tr("☆ 收藏", "☆ Save", "☆ Guardar", "☆ Favori"))
        self.btn_save_bookmark.setToolTip(self.tr("保存当前自定义 ArcGIS 图层到常用下拉列表", "Bookmark this custom ArcGIS URL for quick reuse"))
        self.btn_del_bookmark.setText(self.tr("✕ 删", "✕ Del", "✕ Elim.", "✕ Suppr."))
        self.service_url.setPlaceholderText(self.tr("ArcGIS 图层 URL，例如 https://.../FeatureServer/0", "ArcGIS layer URL, e.g. https://.../FeatureServer/0", "URL de capa ArcGIS, ej. https://.../FeatureServer/0", "URL de couche ArcGIS, ex. https://.../FeatureServer/0"))
        self._rebuild_source_combo()
        self.online_info.setText(self.tr(
            "内置 NC/FL/NY/CO/WA/WI/NJ/UT/VA/IN/MA/CT/MN/AR/ID/DE 全州源与 TX/CA/AZ 核心县源；其余州自动空间校验匹配县级公开源，也支持收藏自定义 URL。",
            "Built-in statewide sources for NC, FL, NY, CO, WA, WI, NJ, UT, VA, IN, MA, CT, MN, AR, ID, DE + TX/CA/AZ major counties; spatially verified county discovery & custom bookmarks.",
            "Fuentes estatales integradas para 16 estados + condados TX/CA/AZ; descubrimiento verificado para otros estados y marcadores personalizados.",
            "Sources d'État intégrées pour 16 États + comtés TX/CA/AZ ; découverte vérifiée pour les autres États et favoris personnalisés.",
        ))

        self.address_box.setTitle(self.tr("2. 按地址 / 文件夹 / APN / 批量 / 地图点击查找", "2. Find Parcels (Address / Folder / APN / Map)", "2. Buscar Parcelas (Dirección / Carpeta / APN / Mapa)", "2. Chercher Parcelles (Adresse / Dossier / APN / Carte)"))
        self.lbl_address.setText(self.tr("地址/APN：", "Addr/APN:", "Dir./APN:", "Adr./APN :"))
        self.address_search.setPlaceholderText(self.tr(
            "地址、项目文件夹名或任意美国 APN/Folio/PIN（如 219-47-413）",
            "US street address, project folder name, or any APN/Folio/PIN",
            "Dirección de EE. UU., carpeta de proyecto o APN/Folio/PIN",
            "Adresse US, nom de dossier projet ou APN/Folio/PIN",
        ))
        self.btn_address_search.setText(self.tr("搜索", "Search", "Buscar", "Chercher"))
        self.btn_pick_map_parcel.setText(self.tr("① 地图点选地块", "① Pick on Map", "① Clic Mapa", "① Clic Carte"))
        self.btn_pick_map_parcel.setToolTip(self.tr(
            "左键点击地图拾取地块，右键随时退出拾取模式",
            "Left-click map to pick parcel; right-click anytime to exit pick mode",
        ))
        self.btn_address_folder.setText(self.tr("读项目文件夹", "Project Folder", "Carpeta Proy.", "Dossier Projet"))
        self.btn_batch_apns.setText(self.tr("批量 APN 列表", "Batch APNs", "Lote APNs", "Lot APNs"))
        self.btn_batch_apns.setToolTip(self.tr(
            "粘贴多行或逗号分隔的 APN 列表批量检索并合并导出",
            "Paste a multi-line or comma-separated list of APNs to query & export together",
        ))
        self.chk_continuous_pick.setText(self.tr("连续点选多地块（右键结束）", "Continuous pick (right-click stops)", "Selección continua", "Clic continu"))
        self.chk_sync_project_output.setText(self.tr("读文件夹同步输出目录", "Sync output to project folder", "Sincronizar salida", "Sync dossier sortie"))
        self.address_table.setHorizontalHeaderLabels([
            self.tr("APN / PIN", "APN / PIN", "APN / PIN", "APN / PIN"),
            self.tr("产权地址", "Property Address", "Dirección", "Adresse"),
            self.tr("城市", "City", "Ciudad", "Ville"),
            self.tr("邮编", "ZIP", "CP", "Code postal"),
        ])
        if self.address_normalized:
            self.address_normalized_label.setText(format_msg(self.lang, "parsed_query", q=self.address_normalized))
        else:
            self.address_normalized_label.setText(self.tr(
                "提示：点击结果行可先在地图高亮预览轮廓，按 Ctrl/Shift 可多选合并下载。",
                "Tip: Click any row to preview its polygon outline on the map; Ctrl/Shift-click to export multiple parcels together.",
            ))
        self.btn_copy_apn.setText(self.tr("复制 APN", "Copy APN", "Copiar APN", "Copier APN"))
        self.btn_open_assessor.setText(self.tr("官方网页 ↗", "Assessor ↗", "Catastro ↗", "Cadastre ↗"))
        self._update_assessor_button_state(self._selected_address_features())
        self.btn_export_csv.setText(self.tr("导出 CSV", "CSV", "CSV", "CSV"))
        self.btn_export_csv.setToolTip(self.tr(
            "将搜索结果表导出为 CSV 属性表",
            "Export search results table to CSV",
            "Exportar tabla de resultados a CSV",
            "Exporter le tableau des résultats en CSV",
        ))
        self.btn_clear_results.setText(self.tr("清空", "Clear", "Limpiar", "Effacer"))
        self.btn_download_address.setText(self.tr("下载选中地块", "Export Selected", "Exportar Sel.", "Exporter Sél."))

        self.extent_box.setTitle(self.tr("3. 当前地图工作范围（POST 分页防超时）", "3. Current Map Work Extent (POST Pagination)", "3. Extensión Actual del Mapa", "3. Emprise Actuelle de la Carte"))
        if self.extent_info.text() in EXTENT_PROMPT_TEXTS:
            self.extent_info.setText(self.tr("点击“检查范围”查询地块数量。", "Click 'Check Extent' to query the parcel count.", "Haga clic en 'Verificar Extensión' para contar parcelas.", "Cliquez sur 'Vérifier l'emprise' pour compter les parcelles."))
        self.lbl_extent_status.setText(self.tr("状态：", "Status:", "Estado:", "État :"))
        self.check_btn.setText(self.tr("检查范围", "Check Extent", "Verificar Extensión", "Vérifier l'emprise"))

        self.output_box.setTitle(self.tr("4. 输出目录与格式", "4. Output Folder && Format", "4. Carpeta y Formato de Salida", "4. Dossier et Format de Sortie"))
        self.lbl_output_folder.setText(self.tr("目录：", "Folder:", "Carpeta:", "Dossier :"))
        self.lbl_export_fmt.setText(self.tr("格式：", "Format:", "Formato:", "Format :"))
        self.btn_output.setText(self.tr("选择文件夹", "Choose Folder", "Elegir Carpeta", "Choisir Dossier"))
        self.chk_online_label.setText(self.tr("显示 APN 数字", "Show APN labels", "Etiquetas APN", "Étiquettes APN"))
        self.btn_cancel_extent.setText(self.tr("取消", "Cancel", "Cancelar", "Annuler"))
        self.btn_download.setText(self.tr("下载当前范围", "Download Work Extent", "Descargar Extensión", "Télécharger Emprise"))

    # ---------------- Source Selection & Bookmarks ----------------

    def _resolve_auto_us_source_from_canvas(self, allow_network=False):
        lonlat = transform_canvas_center_wgs84(self.canvas)
        if lonlat is not None:
            matched_key = detect_us_source_by_lonlat(lonlat[0], lonlat[1])
            if matched_key and matched_key in ONLINE_SOURCES:
                return dict(ONLINE_SOURCES[matched_key])
            if allow_network:
                return discover_us_parcel_service(lonlat[0], lonlat[1])
        return None

    def _rebuild_source_combo(self):
        current_key = self.source_combo.currentData()
        self.source_combo.blockSignals(True)
        self.source_combo.clear()
        self.source_combo.addItem(
            self.tr(
                "全美自动识别州/县（覆盖美国 50 州）",
                "Auto-Detect US State / County (All 50 States)",
                "Detección automática de Estado/Condado (50 estados)",
                "Détection auto État/Comté US (50 États)",
            ),
            AUTO_US_KEY,
        )
        label_field = f"label_{self.lang}" if self.lang in ("en", "zh", "es", "fr") else "label_en"
        for key, cfg in ONLINE_SOURCES.items():
            label = cfg.get(label_field) or cfg.get("label_en") or key
            self.source_combo.addItem(label, key)
        for idx, bm in enumerate(self._custom_bookmarks):
            self.source_combo.addItem(f"★ {bm.get('name', 'Custom')}", f"bookmark:{idx}")
        self.source_combo.addItem(
            self.tr("自定义美国 ArcGIS 图层", "Custom US ArcGIS Layer", "Capa ArcGIS Personalizada", "Couche ArcGIS Personnalisée"),
            "custom",
        )
        idx = self.source_combo.findData(current_key)
        self.source_combo.setCurrentIndex(idx if idx >= 0 else 0)
        self.source_combo.blockSignals(False)
        self._online_source_changed()

    def _bookmark_config(self, key):
        try:
            idx = int(str(key).split(":", 1)[1])
            bm = self._custom_bookmarks[idx]
            apn_f = bm.get("apn_field") or ""
            return {
                "layer_url": bm["url"],
                "address_layer_url": bm["url"],
                "wkid": int(bm.get("wkid") or 3857),
                "address_field": bm.get("address_field") or "",
                "address_city_field": "",
                "address_zip_field": "",
                "address_apn_field": apn_f,
                "apn_search_fields": [apn_f] if apn_f else [],
                "short_name": bm.get("name") or "Custom",
            }
        except Exception:
            return None

    def _online_source_changed(self):
        if not hasattr(self, "source_combo"):
            return
        key = self.source_combo.currentData()
        if key == "custom":
            self.service_url.setReadOnly(False)
            self.btn_detect_service.setEnabled(True)
            self.btn_save_bookmark.setEnabled(True)
            self.btn_del_bookmark.setEnabled(False)
            self.address_result_status.setText(self.tr(
                "粘贴自定义 ArcGIS URL 后点“探测”即可自动识别字段与 EPSG，点“☆ 收藏”可永久保存。",
                "Paste any US county ArcGIS URL, click Detect to inspect fields/EPSG, and ☆ Save to bookmark.",
            ))
            return
        if isinstance(key, str) and key.startswith("bookmark:"):
            cfg = self._bookmark_config(key)
            self.btn_detect_service.setEnabled(True)
            self.btn_save_bookmark.setEnabled(False)
            self.btn_del_bookmark.setEnabled(True)
            if cfg:
                self.service_url.setText(cfg.get("layer_url", ""))
                self.service_epsg.setValue(int(cfg.get("wkid", 3857)))
            self.service_url.setReadOnly(True)
            return

        self.btn_detect_service.setEnabled(False)
        self.btn_save_bookmark.setEnabled(False)
        self.btn_del_bookmark.setEnabled(False)
        if key == AUTO_US_KEY:
            cfg = self._resolve_auto_us_source_from_canvas(allow_network=False)
            if cfg:
                self.service_url.setText(cfg.get("layer_url", ""))
                self.service_epsg.setValue(int(cfg.get("wkid", 3857)))
            else:
                self.service_url.setText("")
                self.service_url.setPlaceholderText(self.tr(
                    "查询时将按地图位置/地址自动匹配全美 50 州服务",
                    "Will auto-resolve a US state/county service on search or map click",
                ))
        else:
            cfg = ONLINE_SOURCES.get(key)
            if cfg:
                self.service_url.setText(cfg.get("layer_url", ""))
                self.service_epsg.setValue(int(cfg.get("wkid", 3857)))
        self.service_url.setReadOnly(True)

    def save_custom_bookmark(self):
        url = normalize_layer_url(self.service_url.text())
        if not url:
            QMessageBox.information(self, PLUGIN_NAME, self.tr("请先输入自定义 ArcGIS URL。", "Enter a custom ArcGIS URL first."))
            return
        if self._custom_meta.get("url") != url:
            self.detect_custom_service(interactive=False)
        default_name = self._custom_meta.get("name") or "My County Parcels"
        name, ok = QInputDialog.getText(
            self,
            PLUGIN_NAME,
            self.tr("为该自定义县级数据源命名：", "Bookmark name for this custom ArcGIS layer:"),
            text=default_name,
        )
        if not ok or not name.strip():
            return
        entry = {
            "name": name.strip(),
            "url": url,
            "wkid": int(self.service_epsg.value()),
            "apn_field": self._custom_meta.get("apn_field") or "",
            "address_field": self._custom_meta.get("address_field") or "",
        }
        self._custom_bookmarks.append(entry)
        self._save_bookmarks()
        self._rebuild_source_combo()
        bm_key = f"bookmark:{len(self._custom_bookmarks) - 1}"
        idx = self.source_combo.findData(bm_key)
        if idx >= 0:
            self.source_combo.setCurrentIndex(idx)
        self.status.setText(self.tr(f"已收藏数据源：{entry['name']}", f"Bookmarked custom source: {entry['name']}"))

    def delete_selected_bookmark(self):
        key = self.source_combo.currentData()
        if not (isinstance(key, str) and key.startswith("bookmark:")):
            return
        try:
            idx = int(key.split(":", 1)[1])
            removed = self._custom_bookmarks.pop(idx)
            self._save_bookmarks()
            self._rebuild_source_combo()
            self.status.setText(self.tr(f"已删除收藏：{removed.get('name')}", f"Removed bookmark: {removed.get('name')}"))
        except Exception as exc:
            QgsMessageLog.logMessage(str(exc), PLUGIN_NAME, Qgis.MessageLevel.Info)

    def detect_custom_service(self, interactive=True):
        url = normalize_layer_url(self.service_url.text())
        if not url:
            if interactive:
                QMessageBox.information(
                    self,
                    PLUGIN_NAME,
                    self.tr("请先输入自定义 ArcGIS 图层 URL。", "Please enter a custom ArcGIS layer URL first."),
                )
            return {}
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            meta = inspect_arcgis_layer_metadata(url)
        except Exception as exc:
            if interactive:
                QMessageBox.warning(
                    self,
                    PLUGIN_NAME,
                    self.tr(f"探测图层元数据失败：\n{exc}", f"Failed to inspect layer metadata:\n{exc}"),
                )
            return {}
        finally:
            QApplication.restoreOverrideCursor()

        wkid = int(meta.get("wkid") or 4326)
        self.service_url.setText(meta.get("layer_url") or url)
        self.service_epsg.setValue(wkid)
        self._custom_meta = {
            "url": meta.get("layer_url") or url,
            "wkid": wkid,
            "apn_field": meta.get("apn_field") or "",
            "address_field": meta.get("address_field") or "",
            "name": meta.get("name") or "Custom",
        }
        msg = self.tr(
            f"已探测图层：{self._custom_meta['name']} | EPSG:{wkid} | APN字段：{self._custom_meta['apn_field'] or '未识别'} | 地址字段：{self._custom_meta['address_field'] or '地理编码回退'}",
            f"Detected layer: {self._custom_meta['name']} | EPSG:{wkid} | APN: {self._custom_meta['apn_field'] or 'none'} | Address: {self._custom_meta['address_field'] or 'geocode fallback'}",
        )
        self.status.setText(msg)
        if interactive:
            QMessageBox.information(self, PLUGIN_NAME, msg)
        return self._custom_meta

    def _restore_settings(self):
        local = self.settings.value(f"{SETTINGS_ROOT}/localPath", "", type=str)
        out = self.settings.value(f"{SETTINGS_ROOT}/outputDir", "", type=str)
        fmt = self.settings.value(f"{SETTINGS_ROOT}/exportFormat", "gpkg", type=str)
        if not out:
            docs = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.DocumentsLocation)
            out = os.path.join(docs, "QGIS_Parcel_APN")
        self.local_path.setText(local)
        self.output_dir.setText(out)
        fidx = self.export_fmt_combo.findData(fmt)
        if fidx >= 0:
            self.export_fmt_combo.setCurrentIndex(fidx)

    def _save_settings(self):
        self.settings.setValue(f"{SETTINGS_ROOT}/localPath", self.local_path.text().strip())
        self.settings.setValue(f"{SETTINGS_ROOT}/outputDir", self.output_dir.text().strip())
        self.settings.setValue(f"{SETTINGS_ROOT}/exportFormat", self.export_fmt_combo.currentData() or "gpkg")
        self.settings.setValue(f"{SETTINGS_ROOT}/ui_lang", self.lang)

    def closeEvent(self, event):
        self.cleanup_map_overlays()
        self._save_settings()
        super().closeEvent(event)

    # ---------------- Basemap & Map Point Pick ----------------

    def add_us_basemap(self):
        name = "Esri World Imagery (Satellite)"
        for lyr in QgsProject.instance().mapLayers().values():
            if lyr.name() == name:
                self.status.setText(self.tr("卫星底图已在工程中。", "Satellite basemap is already in the project."))
                return
        uri = (
            "type=xyz&url=https://server.arcgisonline.com/ArcGIS/rest/services/"
            "World_Imagery/MapServer/tile/%7Bz%7D/%7By%7D/%7Bx%7D&zmax=19&zmin=0"
        )
        layer = QgsRasterLayer(uri, name, "wms")
        if layer.isValid():
            QgsProject.instance().addMapLayer(layer, False)
            QgsProject.instance().layerTreeRoot().insertLayer(-1, layer)
            self.canvas.refresh()
            self.status.setText(self.tr(
                "已加载 Esri 全球高清卫星影像底图（置于底层）。",
                "Added Esri World Imagery satellite basemap at the bottom of the layer tree.",
            ))
        else:
            QMessageBox.warning(
                self,
                PLUGIN_NAME,
                self.tr("无法加载在线卫星底图。", "Could not load the online satellite basemap."),
            )

    def activate_pick_parcel_on_map(self):
        self.tabs.setCurrentIndex(1)
        if self.map_tool is None:
            self.map_tool = QgsMapToolEmitPoint(self.canvas)
            self.map_tool.canvasClicked.connect(self._point_parcel_clicked)
        current_tool = self.canvas.mapTool()
        if current_tool != self.map_tool:
            self.previous_map_tool = current_tool
        self.canvas.setMapTool(self.map_tool)
        msg = self.tr(
            "请在 QGIS 地图上左键点击目标地块（右键退出拾取模式）…",
            "Left-click target parcel on the map (right-click to stop picking)…",
        )
        self.status.setText(msg)
        self.iface.messageBar().pushMessage(PLUGIN_NAME, msg, level=Qgis.MessageLevel.Info, duration=4)

    def _no_service_found_message(self, lon=None, lat=None, loc_hint=""):
        if not loc_hint and lon is not None and lat is not None:
            rev = reverse_geocode_us_point(lon, lat)
            parts = [p for p in (rev.get("county"), rev.get("state_abbr")) if p]
            loc_hint = ", ".join(parts)
        loc_part = f" ({loc_hint})" if loc_hint else ""
        return self.tr(
            f"未能自动发现该区域{loc_part}的公开县级 ArcGIS 地块服务。\n请在上方将数据源切为“自定义美国 ArcGIS 图层”，粘贴该县的 FeatureServer/MapServer 链接并收藏即可长期使用。",
            f"No public ArcGIS parcel service was auto-discovered for this location{loc_part}.\nSwitch Source to 'Custom US ArcGIS Layer', paste the county's FeatureServer/MapServer URL, and bookmark it for reuse.",
        )

    def _point_parcel_clicked(self, point, button):
        if button == Qt.MouseButton.RightButton:
            self.cleanup_map_overlays()
            self.status.setText(self.tr("已退出地图点选模式。", "Exited map parcel pick mode."))
            return
        if button != Qt.MouseButton.LeftButton:
            return

        continuous = bool(self.chk_continuous_pick.isChecked())
        if not continuous:
            if self.previous_map_tool and self.previous_map_tool != self.map_tool:
                self.canvas.setMapTool(self.previous_map_tool)
            else:
                self.canvas.unsetMapTool(self.map_tool)

        canvas_crs = self.canvas.mapSettings().destinationCrs()
        if not canvas_crs.isValid():
            QMessageBox.warning(self, PLUGIN_NAME, self.tr("当前工程坐标系无效。", "Current project CRS is invalid."))
            return
        try:
            wgs84 = QgsCoordinateReferenceSystem("EPSG:4326")
            transform = QgsCoordinateTransform(canvas_crs, wgs84, QgsProject.instance())
            pt = transform.transform(QgsPointXY(point))
            lon, lat = float(pt.x()), float(pt.y())
        except Exception as exc:
            QMessageBox.warning(self, PLUGIN_NAME, self.tr(f"坐标转换失败：{exc}", f"Coordinate transform failed: {exc}"))
            return

        if not continuous:
            self.address_table.setRowCount(0)
            self.address_features = []
            self._current_assessor_url = ""
            self.prop_summary.setVisible(False)
            self.btn_download_address.setEnabled(False)
            self.btn_copy_apn.setEnabled(False)
            self.btn_open_assessor.setEnabled(False)
            self.btn_export_csv.setEnabled(False)
            self.btn_clear_results.setEnabled(False)
            self._clear_preview()
        self.address_result_status.setText(self.tr("正在查询点击位置地块…", "Querying parcel at clicked point…"))

        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            key = self.source_combo.currentData()
            if key == AUTO_US_KEY:
                cfg = discover_us_parcel_service(lon, lat)
                if not cfg:
                    raise RuntimeError(self._no_service_found_message(lon, lat))
                self.service_url.setText(cfg.get("layer_url", ""))
                self.service_epsg.setValue(int(cfg.get("wkid", 3857)))
            else:
                cfg = self._address_source_config()
                if not cfg:
                    raise RuntimeError(self._no_service_found_message(lon, lat))

            self._active_search_cfg = cfg
            layer_url = normalize_layer_url(cfg.get("layer_url") or cfg.get("address_layer_url") or "")
            if not layer_url:
                raise RuntimeError(self.tr("未找到可用的在线地块图层 URL。", "No online parcel layer URL available."))
            data = query_parcel_at_point(lon, lat, layer_url, result_limit=5)
        except Exception as exc:
            self.address_result_status.setText(self.tr(f"查询失败：{exc}", f"Query failed: {exc}"))
            QMessageBox.warning(self, PLUGIN_NAME, str(exc))
            return
        finally:
            QApplication.restoreOverrideCursor()

        coord_label = f"Point ({lon:.5f}, {lat:.5f})"
        self.address_normalized = coord_label
        new_feats = data.get("features", []) or []
        if continuous:
            self._append_unique_features(new_feats)
        else:
            self.address_features = new_feats
        self._populate_address_results(cfg, coord_label, auto_zoom=not continuous)

    def _append_unique_features(self, new_feats):
        seen = {json.dumps(f.get("geometry"), sort_keys=True) for f in self.address_features}
        for feat in new_feats:
            key = json.dumps(feat.get("geometry"), sort_keys=True)
            if key not in seen:
                seen.add(key)
                self.address_features.append(feat)

    # ---------------- Batch APN Search ----------------

    def batch_search_apns(self):
        dlg = QDialog(self)
        dlg.setWindowTitle(self.tr("批量 APN 列表查询", "Batch APN List Search"))
        dlg.resize(440, 320)
        v = QVBoxLayout(dlg)
        v.addWidget(QLabel(self.tr(
            "粘贴一列 APN / Folio / PIN（每行一个，或用逗号/分号分隔）：",
            "Paste a list of APNs / Folios / PINs (one per line, or comma/semicolon separated):",
        )))
        editor = QPlainTextEdit()
        editor.setPlaceholderText("219-47-413\n219-47-414\n219-47-415")
        v.addWidget(editor, 1)
        btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btns.accepted.connect(dlg.accept)
        btns.rejected.connect(dlg.reject)
        v.addWidget(btns)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return

        raw_tokens = re.split(r"[\r\n,;]+", editor.toPlainText())
        apns = [t.strip() for t in raw_tokens if t.strip()]
        if not apns:
            return

        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            cfg = self._address_source_config(raw_query=apns[0])
            if not cfg:
                raise RuntimeError(self._no_service_found_message())
            self._active_search_cfg = cfg
            layer_url = normalize_layer_url(cfg.get("layer_url") or cfg.get("address_layer_url") or "")
            if not layer_url:
                raise RuntimeError(self.tr("请先选择或配置有效的在线数据源。", "Select a valid online parcel source first."))

            self.address_features = []
            batch_errors = []
            self.progress.setValue(0)
            self._cancel_download_flag = False
            self.btn_cancel_extent.setEnabled(True)
            for idx, apn in enumerate(apns, start=1):
                if self._cancel_download_flag:
                    break
                self.progress.setValue(int(idx * 100 / len(apns)))
                self.status.setText(self.tr(
                    f"批量查询 APN ({idx}/{len(apns)})：{apn}…",
                    f"Batch APN lookup ({idx}/{len(apns)}): {apn}…",
                ))
                QApplication.processEvents()
                try:
                    _, data = search_online_apn(apn, layer_url, apn_fields=cfg.get("apn_search_fields"), result_limit=5)
                    self._append_unique_features(data.get("features") or [])
                except Exception as exc:
                    batch_errors.append(str(exc))
                    QgsMessageLog.logMessage(f"Batch APN {apn}: {exc}", PLUGIN_NAME, Qgis.MessageLevel.Info)
        except Exception as exc:
            QMessageBox.warning(self, PLUGIN_NAME, str(exc))
            return
        finally:
            self.btn_cancel_extent.setEnabled(False)
            QApplication.restoreOverrideCursor()

        label = f"Batch ({len(apns)} APNs)"
        self.address_normalized = label
        self._populate_address_results(cfg, label, auto_zoom=True)
        if self.address_features:
            self.address_table.selectAll()
        elif batch_errors:
            first_err = batch_errors[0]
            self.status.setText(self.tr(
                f"批量 APN 查询失败：{first_err}",
                f"Batch APN lookup failed: {first_err}",
            ))
            QMessageBox.warning(
                self,
                PLUGIN_NAME,
                self.tr(
                    f"批量 APN 查询全部失败（{len(batch_errors)}/{len(apns)}）：\n{first_err}",
                    f"All batch APN lookups failed ({len(batch_errors)}/{len(apns)}):\n{first_err}",
                ),
            )

    # ---------------- Selection, Property Card, Copy, CSV ----------------

    def _selected_address_features(self):
        selected_rows = sorted({idx.row() for idx in self.address_table.selectionModel().selectedRows()})
        feats = []
        for row in selected_rows:
            item = self.address_table.item(row, 0)
            fidx = item.data(Qt.ItemDataRole.UserRole) if item is not None else row
            try:
                fidx = int(fidx)
            except Exception:
                fidx = row
            if 0 <= fidx < len(self.address_features):
                feats.append(self.address_features[fidx])
        return feats

    def _selected_address_feature(self):
        feats = self._selected_address_features()
        return feats[0] if feats else None

    def _format_property_summary(self, feature):
        props = feature.get("properties") or {}
        owner = self._extract_prop_value(props, OWNER_FIELD_CANDIDATES)
        acres = self._extract_prop_value(props, ACRES_FIELD_CANDIDATES)
        sqft = self._extract_prop_value(props, SQFT_FIELD_CANDIDATES)
        val = self._extract_prop_value(props, VALUE_FIELD_CANDIDATES)
        zoning = self._extract_prop_value(props, ZONING_FIELD_CANDIDATES)
        legal = self._extract_prop_value(props, LEGAL_FIELD_CANDIDATES)

        parts = []
        if owner:
            parts.append(f"<b>{self.tr('业主', 'Owner')}:</b> {owner}")
        area_bits = []
        if acres:
            try:
                area_bits.append(f"{float(acres):,.2f} ac")
            except (TypeError, ValueError):
                area_bits.append(f"{acres} ac")
        if sqft:
            try:
                area_bits.append(f"{float(sqft):,.0f} sq ft")
            except (TypeError, ValueError):
                area_bits.append(f"{sqft} sq ft")
        if area_bits:
            parts.append(f"<b>{self.tr('面积', 'Area')}:</b> {' / '.join(area_bits)}")
        if zoning:
            parts.append(f"<b>{self.tr('用途/分区', 'Zoning/Use')}:</b> {zoning}")
        if val:
            try:
                val_num = float(str(val).replace(",", "").replace("$", "").strip())
                val_disp = f"${val_num:,.0f}"
            except (TypeError, ValueError):
                val_disp = str(val)
            parts.append(f"<b>{self.tr('估值', 'Value')}:</b> {val_disp}")
        if legal:
            short_legal = legal if len(legal) <= 95 else legal[:94] + "…"
            parts.append(f"<b>{self.tr('地籍描述', 'Legal')}:</b> {short_legal}")
        if not parts:
            # Show first 4 non-empty fields as fallback
            for k, v in list(props.items())[:5]:
                if v is not None and str(v).strip() != "" and "shape" not in k.lower() and "objectid" not in k.lower():
                    parts.append(f"<b>{k}:</b> {str(v)[:50]}")
        return " &nbsp;|&nbsp; ".join(parts)

    def _update_assessor_button_state(self, feats):
        if not feats:
            self._current_assessor_url = ""
            self.btn_open_assessor.setEnabled(False)
            self.btn_open_assessor.setToolTip(self.tr(
                "选中地块后可一键打开官方 Assessor / 地籍网页（查看契约、税单或地块详情）",
                "Select a parcel to open its official County Assessor / Parcel Viewer webpage",
                "Seleccione una parcela para abrir la web oficial del Catastro / Assessor",
                "Sélectionnez une parcelle pour ouvrir la page officielle du Cadastre / Assessor",
            ))
            return
        url, kind = resolve_official_parcel_url(feats[0], self._active_search_cfg)
        self._current_assessor_url = url
        if url:
            self.btn_open_assessor.setEnabled(True)
            if kind in ("attribute", "assessor_direct"):
                self.btn_open_assessor.setToolTip(format_msg(self.lang, "assessor_tip_direct", url=url))
            else:
                self.btn_open_assessor.setToolTip(format_msg(self.lang, "assessor_tip_portal", url=url))
        else:
            self.btn_open_assessor.setEnabled(False)
            self.btn_open_assessor.setToolTip(self.tr(
                "当前动态图层未提供官方 Assessor 网址（仅在属性含官方链接或使用内置官方源时可用）",
                "No verified official Assessor/Viewer URL available for this county layer",
                "No hay una URL oficial del Catastro verificada para esta capa",
                "Aucune URL officielle de cadastre vérifiée pour cette couche",
            ))

    def open_official_assessor_page(self):
        feats = self._selected_address_features()
        url = getattr(self, "_current_assessor_url", "")
        if not url and feats:
            url, _ = resolve_official_parcel_url(feats[0], self._active_search_cfg)
        safe = sanitize_http_url(url)
        if not safe:
            self.btn_open_assessor.setEnabled(False)
            return
        QDesktopServices.openUrl(QUrl(safe))
        self.status.setText(format_msg(self.lang, "assessor_opened", url=safe))

    def _on_address_selection_changed(self):
        feats = self._selected_address_features()
        has_sel = bool(feats)
        self.btn_download_address.setEnabled(has_sel)
        self.btn_copy_apn.setEnabled(has_sel)
        self._update_assessor_button_state(feats)
        if not feats:
            self.prop_summary.setVisible(False)
            self._clear_preview()
            return
        if len(feats) == 1:
            self.btn_download_address.setText(self.tr("下载选中地块", "Export Selected", "Exportar Sel.", "Exporter Sél."))
            summary = self._format_property_summary(feats[0])
            self.prop_summary.setText(summary)
            self.prop_summary.setVisible(bool(summary))
        else:
            self.btn_download_address.setText(format_msg(self.lang, "export_n", n=len(feats)))
            self.prop_summary.setText(format_msg(self.lang, "multi_summary", n=len(feats)))
            self.prop_summary.setVisible(True)
        self._preview_selected_features_on_map(feats, zoom=(not self.chk_continuous_pick.isChecked()))

    def clear_address_results(self):
        self.address_table.setRowCount(0)
        self.address_features = []
        self.address_normalized = ""
        self._current_assessor_url = ""
        self.prop_summary.setVisible(False)
        self.btn_download_address.setEnabled(False)
        self.btn_copy_apn.setEnabled(False)
        self.btn_open_assessor.setEnabled(False)
        self.btn_export_csv.setEnabled(False)
        self.btn_clear_results.setEnabled(False)
        self.address_result_status.setText("")
        self._clear_preview()

    def copy_selected_parcel_info(self):
        selected_rows = sorted({idx.row() for idx in self.address_table.selectionModel().selectedRows()})
        if not selected_rows:
            return
        lines = []
        for row in selected_rows:
            vals = []
            for col in range(self.address_table.columnCount()):
                it = self.address_table.item(row, col)
                if it and it.text().strip():
                    vals.append(it.text().strip())
            if vals:
                lines.append(" | ".join(vals))
        if lines:
            text = "\n".join(lines)
            QApplication.clipboard().setText(text)
            self.status.setText(self.tr(
                f"已复制 {len(lines)} 条地块信息到剪贴板。",
                f"Copied {len(lines)} parcel row(s) to clipboard.",
            ))

    def export_results_csv(self):
        if not self.address_features:
            return
        out_dir = self.output_dir.text().strip() or os.path.expanduser("~")
        default_file = os.path.join(out_dir, f"parcels_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
        csv_path, _ = QFileDialog.getSaveFileName(
            self,
            self.tr("导出地块属性 CSV", "Export Parcel Attributes to CSV"),
            default_file,
            "CSV (*.csv)",
        )
        if not csv_path:
            return
        cfg = self._active_search_cfg or {}
        apn_cands = [cfg.get("address_apn_field", "")] + list(APN_FIELD_CANDIDATES)
        addr_cands = [cfg.get("address_field", "")] + list(ADDRESS_FIELD_CANDIDATES)
        city_cands = [cfg.get("address_city_field", ""), "PHYSICAL_CITY", "site_city", "SITE_CITY", "SITUS_CITY", "city", "City", "PLACENAME", "MUNI_NAME"]
        zip_cands = [cfg.get("address_zip_field", ""), "PHYSICAL_ZIP", "site_zip", "SITE_ZIP", "SITUS_ZIP", "zip_code", "ZIP", "ZIPCODE", "Postal"]

        try:
            with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow(["APN", "Address", "City", "ZIP", "Owner", "Acres", "SqFt", "Zoning_Use", "Value", "Legal"])
                for feat in self.address_features:
                    p = feat.get("properties") or {}
                    writer.writerow([
                        self._extract_prop_value(p, apn_cands),
                        self._extract_prop_value(p, addr_cands),
                        self._extract_prop_value(p, city_cands),
                        self._extract_prop_value(p, zip_cands),
                        self._extract_prop_value(p, OWNER_FIELD_CANDIDATES),
                        self._extract_prop_value(p, ACRES_FIELD_CANDIDATES),
                        self._extract_prop_value(p, SQFT_FIELD_CANDIDATES),
                        self._extract_prop_value(p, ZONING_FIELD_CANDIDATES),
                        self._extract_prop_value(p, VALUE_FIELD_CANDIDATES),
                        self._extract_prop_value(p, LEGAL_FIELD_CANDIDATES),
                    ])
            self.iface.messageBar().pushMessage(
                PLUGIN_NAME,
                self.tr(f"已导出 CSV：{csv_path}", f"Exported CSV: {csv_path}"),
                level=Qgis.MessageLevel.Success,
                duration=5,
            )
        except Exception as exc:
            QMessageBox.critical(self, PLUGIN_NAME, self.tr(f"导出 CSV 失败：\n{exc}", f"Failed to export CSV:\n{exc}"))

    # ---------------- Local Scanner (SHP / GPKG / GeoJSON / ZIP) ----------------

    def choose_local_file(self):
        fn, _ = QFileDialog.getOpenFileName(
            self,
            self.tr("选择 Parcel 数据", "Choose Parcel Dataset"),
            self.local_path.text() or "",
            "Parcel data (*.shp *.gpkg *.geojson *.zip);;GeoPackage (*.gpkg);;Shapefile (*.shp);;GeoJSON (*.geojson);;ZIP (*.zip);;All files (*.*)",
        )
        if fn:
            self.local_path.setText(fn)
            self.scan_local()

    def choose_local_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self, self.tr("选择 Parcel 根目录", "Choose Parcel Root Folder"), self.local_path.text() or ""
        )
        if folder:
            self.local_path.setText(folder)
            self.scan_local()

    def choose_output_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self, self.tr("选择输出目录", "Choose Output Folder"), self.output_dir.text() or ""
        )
        if folder:
            self.output_dir.setText(folder)

    def _localize_scan_status(self, status):
        mapping = {
            "Ready": self.tr("可用", "Ready", "Listo", "Prêt"),
            "Invalid": self.tr("无效", "Invalid", "Inválido", "Invalide"),
            "Not Polygon": self.tr("非面图层", "Not Polygon", "No es polígono", "Non polygone"),
            "APN not detected": self.tr("未识别 APN 字段", "APN not detected", "APN no detectado", "APN non détecté"),
            "SHP incomplete": self.tr("SHP 配套文件不完整", "SHP incomplete", "SHP incompleto", "SHP incomplet"),
        }
        parts = [p.strip() for p in str(status or "").split(";") if p.strip()]
        return "; ".join(mapping.get(p, p) for p in parts)

    def scan_local(self):
        path = self.local_path.text().strip()
        if not path:
            QMessageBox.warning(self, PLUGIN_NAME, self.tr("请先选择 SHP、GPKG、GeoJSON、ZIP 或文件夹。", "Choose a SHP, GPKG, GeoJSON, ZIP, or folder first."))
            return
        if not os.path.exists(path):
            QMessageBox.warning(self, PLUGIN_NAME, self.tr("所选路径不存在。", "The selected path does not exist."))
            return

        self.status.setText(self.tr("正在扫描本地 Parcel 数据…", "Scanning local Parcel data…"))
        self.local_table.setRowCount(0)
        try:
            self.candidates = scan_path(path)
        except Exception as exc:
            QMessageBox.critical(self, PLUGIN_NAME, self.tr(f"本地扫描失败：\n{exc}", f"Local scan failed:\n{exc}"))
            self.status.setText(self.tr("扫描失败", "Scan failed"))
            return

        for c in self.candidates:
            row = self.local_table.rowCount()
            self.local_table.insertRow(row)
            status = self._localize_scan_status(c.status)
            crs_label = (
                self.tr("未知", "Unknown", "Desconocido", "Inconnu")
                if c.crs_authid in ("", "Unknown")
                else c.crs_authid
            )
            values = [
                c.name, c.source_type, status, c.apn_field or "—",
                f"{c.feature_count:,}" if c.feature_count >= 0 else "?", crs_label, c.source,
            ]
            for col, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                if col == 0:
                    item.setData(Qt.ItemDataRole.UserRole, row)
                self.local_table.setItem(row, col, item)

        self.local_table.resizeColumnsToContents()
        self.local_table.horizontalHeader().setStretchLastSection(True)
        self.status.setText(self.tr(
            f"发现 {len(self.candidates)} 个候选地块图层。",
            f"Found {len(self.candidates)} candidate layer(s).",
        ))
        if self.candidates:
            self.local_table.selectRow(0)
        self._save_settings()

    def _selected_candidate(self):
        row = self.local_table.currentRow()
        if row < 0 or row >= len(self.candidates):
            return None
        return self.candidates[row]

    def load_selected_local(self, *args):
        c = self._selected_candidate()
        if c is None:
            QMessageBox.information(self, PLUGIN_NAME, self.tr("请先选择一个数据集。", "Select a dataset first."))
            return
        if not c.valid:
            QMessageBox.warning(self, PLUGIN_NAME, self.tr("该数据源无效。", "The selected vector source is invalid."))
            return

        work_extent = QgsRectangle(self.canvas.extent())
        layer = self._find_project_layer_by_source(c.source)
        if layer is None:
            layer = QgsVectorLayer(c.source, c.name, "ogr")
            if not layer.isValid():
                QMessageBox.critical(self, PLUGIN_NAME, self.tr("QGIS 无法加载该地块图层。", "QGIS could not load this Parcel layer."))
                return
            QgsProject.instance().addMapLayer(layer)

        apn_field = c.apn_field or detect_apn_field(layer)
        self._apply_parcel_style(layer, apn_field, self.chk_label.isChecked())
        self.current_layer = layer
        self.current_apn_field = apn_field
        self.current_local_layer = layer
        self.iface.setActiveLayer(layer)
        if not work_extent.isEmpty():
            self.canvas.setExtent(work_extent)
        self.canvas.refresh()
        self.status.setText(self.tr(
            f"已加载：{layer.name()} | APN：{apn_field or '未识别'} | {layer.featureCount():,} 个地块",
            f"Loaded: {layer.name()} | APN: {apn_field or 'not detected'} | {layer.featureCount():,} parcels",
        ))
        self._check_layer_crs_transform(layer, interactive=True)

    # ---------------- CRS check & Parcel styling ----------------

    def _crs_name(self, crs):
        if crs is None or not crs.isValid():
            return self.tr("未知坐标系", "Unknown CRS")
        auth = crs.authid() or ""
        desc = crs.description() or ""
        if auth and desc:
            return f"{auth} — {desc}"
        return auth or desc or self.tr("未知坐标系", "Unknown CRS")

    def _format_accuracy(self, accuracy):
        try:
            value = float(accuracy)
        except Exception:
            return self.tr("未知", "unknown")
        if value < 0:
            return self.tr("未知", "unknown")
        return f"{value:g} m"

    def _check_layer_crs_transform(self, layer, interactive=True):
        result = {"status": "unknown", "missing_grids": [], "message": ""}
        if layer is None or not layer.isValid():
            return result

        src = layer.crs()
        dst = QgsProject.instance().crs()
        if not src.isValid() or not dst.isValid():
            result["message"] = self.tr(
                "图层或工程坐标系无效，无法检查坐标转换。",
                "The layer or project CRS is invalid, so the coordinate transform cannot be checked.",
            )
            return result

        if src == dst:
            result["status"] = "same"
            return result

        try:
            operations = list(QgsDatumTransform.operations(src, dst))
        except Exception:
            operations = []

        if not operations:
            return result

        preferred = operations[0]
        available = next((op for op in operations if getattr(op, "isAvailable", False)), None)
        missing = []
        for grid in getattr(preferred, "grids", []) or []:
            if not getattr(grid, "isAvailable", False):
                missing.append({
                    "short_name": getattr(grid, "shortName", "") or getattr(grid, "fullName", "") or "grid",
                    "url": getattr(grid, "url", "") or "",
                    "open_license": bool(getattr(grid, "openLicense", False)),
                })
        result["missing_grids"] = missing

        if getattr(preferred, "isAvailable", False):
            result["status"] = "precise"
            return result

        if available is not None:
            result["status"] = "fallback"
            grid_names = ", ".join(g["short_name"] for g in missing) or self.tr("未识别网格文件", "unidentified grid file")
            urls = [g["url"] for g in missing if g["url"]]
            result["message"] = self.tr(
                f"坐标转换可用，但缺少高精度网格：{grid_names}（将使用备用转换）。",
                f"Coordinate transform usable via fallback; missing high-accuracy grid(s): {grid_names}.",
            )
            if interactive:
                self.iface.messageBar().pushMessage(
                    PLUGIN_NAME,
                    result["message"],
                    level=Qgis.MessageLevel.Warning,
                    duration=8,
                )
            return result

        result["status"] = "unavailable"
        grid_names = ", ".join(g["short_name"] for g in missing) or self.tr("未知", "unknown")
        result["message"] = self.tr(
            f"没有找到可用的 {src.authid()} → {dst.authid()} 坐标转换。缺失网格：{grid_names}。",
            f"No usable coordinate operation for {src.authid()} → {dst.authid()}. Missing grid(s): {grid_names}.",
        )
        if interactive:
            QMessageBox.warning(self, PLUGIN_NAME, result["message"])
        return result

    def _find_project_layer_by_source(self, source):
        norm = source.replace("\\", "/")
        for layer in QgsProject.instance().mapLayers().values():
            try:
                if layer.source().replace("\\", "/") == norm:
                    return layer
            except Exception as exc:
                QgsMessageLog.logMessage(str(exc), PLUGIN_NAME, Qgis.MessageLevel.Info)
        return None

    def _apply_parcel_style(self, layer, apn_field, enable_labels=True):
        try:
            symbol = QgsFillSymbol.createSimple({
                "color": "245,177,38,135",
                "outline_color": "86,74,31,235",
                "outline_width": "0.45",
                "outline_style": "solid",
            })
            layer.setRenderer(QgsSingleSymbolRenderer(symbol))
        except Exception as exc:
            QgsMessageLog.logMessage(str(exc), PLUGIN_NAME, Qgis.MessageLevel.Info)

        self._set_apn_labels(layer, apn_field, enable_labels)

    def _set_apn_labels(self, layer, apn_field, enabled):
        if layer is None or not layer.isValid():
            return False
        if enabled and apn_field:
            try:
                pal = QgsPalLayerSettings()
                pal.enabled = True
                pal.fieldName = apn_field
                if hasattr(Qgis, "LabelPlacement") and hasattr(Qgis.LabelPlacement, "Horizontal"):
                    pal.placement = Qgis.LabelPlacement.Horizontal
                else:
                    pal.placement = QgsPalLayerSettings.Placement.Horizontal
                pal.scaleVisibility = False

                text_format = QgsTextFormat()
                text_format.setSize(8.5)
                text_format.setColor(QColor(35, 31, 20))
                buffer = QgsTextBufferSettings()
                buffer.setEnabled(True)
                buffer.setSize(0.8)
                buffer.setColor(QColor(255, 248, 222, 220))
                text_format.setBuffer(buffer)
                pal.setFormat(text_format)

                layer.setLabeling(QgsVectorLayerSimpleLabeling(pal))
                layer.setLabelsEnabled(True)
            except Exception:
                return False
        else:
            try:
                layer.setLabelsEnabled(False)
            except Exception:
                return False
        layer.triggerRepaint()
        self.canvas.refresh()
        return True

    def _toggle_local_labels_live(self, checked):
        layer = self.current_local_layer
        if layer is None or not layer.isValid():
            return
        field = detect_apn_field(layer)
        enabled = bool(checked)
        if enabled and not field:
            self.status.setText(self.tr("当前本地图层未识别到 APN 字段。", "No APN field detected in the current local layer."))
            return
        if self._set_apn_labels(layer, field, enabled):
            self.status.setText(self.tr(
                "本地图层 APN 数字已显示。" if enabled else "本地图层 APN 数字已隐藏。",
                "Local APN labels are now visible." if enabled else "Local APN labels are now hidden.",
            ))

    def _toggle_online_labels_live(self, checked):
        layer = self.current_online_layer
        if layer is None or not layer.isValid():
            return
        field = detect_apn_field(layer)
        enabled = bool(checked)
        if enabled and not field:
            self.status.setText(self.tr("当前在线地块图层未识别到 APN 字段。", "No APN field detected in the current online parcel layer."))
            return
        if self._set_apn_labels(layer, field, enabled):
            self.status.setText(self.tr(
                "APN 数字已实时显示。" if enabled else "APN 数字已实时隐藏。",
                "APN labels are now visible." if enabled else "APN labels are now hidden.",
            ))

    # ---------------- Address / APN Search ----------------

    def choose_address_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self,
            self.tr("选择项目文件夹", "Choose Project Folder"),
            self.local_path.text().strip() or "",
        )
        if folder:
            name = folder.rstrip("\\/").replace("\\", "/").split("/")[-1]
            self.address_search.setText(name)
            normalized = normalize_address_input(name)
            self.address_normalized = normalized
            if hasattr(self, "chk_sync_project_output") and self.chk_sync_project_output.isChecked():
                self.output_dir.setText(folder)
                self._save_settings()
            self.address_normalized_label.setText(self.tr(
                f"识别查询：{normalized or '未识别'}",
                f"Parsed query: {normalized or 'not recognized'}",
            ))

    @staticmethod
    def _extract_prop_value(props, candidates):
        if not props:
            return ""
        lower_map = {str(k).lower(): v for k, v in props.items() if v is not None and str(v).strip() != ""}
        for cand in candidates:
            if not cand:
                continue
            val = lower_map.get(str(cand).lower())
            if val is not None and str(val).strip() != "":
                return str(val).strip()
        return ""

    def _address_source_config(self, raw_query=""):
        key = self.source_combo.currentData()
        if key == "custom":
            url = normalize_layer_url(self.service_url.text())
            if url and self._custom_meta.get("url") != url:
                self.detect_custom_service(interactive=False)
            apn_field = self._custom_meta.get("apn_field") or "APN_DASH"
            addr_field = self._custom_meta.get("address_field") or ""
            return {
                "layer_url": url,
                "address_layer_url": url,
                "wkid": int(self.service_epsg.value()),
                "address_field": addr_field,
                "address_city_field": "PHYSICAL_CITY",
                "address_zip_field": "PHYSICAL_ZIP",
                "address_apn_field": apn_field,
                "apn_search_fields": [apn_field] if apn_field else [],
                "short_name": self._custom_meta.get("name") or "Custom",
            }
        if isinstance(key, str) and key.startswith("bookmark:"):
            return self._bookmark_config(key)
        if key == AUTO_US_KEY:
            cfg = None
            if raw_query and not is_probable_apn_query(raw_query):
                cands = geocode_us_address(
                    raw_query if "," in raw_query else normalize_address_input(raw_query),
                    max_locations=1,
                    bias_lonlat=transform_canvas_center_wgs84(self.canvas),
                )
                if cands:
                    cfg = discover_us_parcel_service(
                        cands[0]["lon"],
                        cands[0]["lat"],
                        county=cands[0].get("county", ""),
                        state_abbr=cands[0].get("state", ""),
                        state_name=cands[0].get("state_name", ""),
                    )
                    if not cfg:
                        loc_hint = ", ".join(p for p in (cands[0].get("county"), cands[0].get("state")) if p)
                        raise RuntimeError(self._no_service_found_message(loc_hint=loc_hint))
            if not cfg:
                cfg = self._resolve_auto_us_source_from_canvas(allow_network=True)
            if not cfg:
                lonlat = transform_canvas_center_wgs84(self.canvas)
                raise RuntimeError(self._no_service_found_message(lonlat[0], lonlat[1]))
            self.service_url.setText(cfg.get("layer_url", ""))
            self.service_epsg.setValue(int(cfg.get("wkid", 3857)))
            return cfg
        return dict(ONLINE_SOURCES.get(key, {}))

    def _populate_address_results(self, cfg, normalized, auto_zoom=True):
        self.address_table.blockSignals(True)
        self.address_table.setRowCount(0)

        self.address_normalized_label.setText(self.tr(
            f"识别查询：{normalized or '未识别'}（数据源：{cfg.get('short_name', 'Online')}）",
            f"Parsed query: {normalized or 'not recognized'} (Source: {cfg.get('short_name', 'Online')})",
        ))
        apn_candidates = [cfg.get("address_apn_field", "")] + list(APN_FIELD_CANDIDATES)
        addr_candidates = [cfg.get("address_field", "")] + list(ADDRESS_FIELD_CANDIDATES)
        city_candidates = [
            cfg.get("address_city_field", ""),
            "PHYSICAL_CITY", "PHY_CITY", "site_city", "SITE_CITY", "SITUS_CITY", "situs_city",
            "SITUS_COMM", "PARCEL_CITY", "MUNI_NAME", "Property_City", "PLACENAME", "ctu_name",
            "city", "City", "CITY", "JURIS_OL", "Jurisdiction", "LOCALITY", "COUNTY",
        ]
        zip_candidates = [
            cfg.get("address_zip_field", ""),
            "PHYSICAL_ZIP", "PHY_ZIPCD", "site_zip", "SITE_ZIP", "SITUS_ZIP", "situs_zip",
            "PARCEL_ZIP", "LOC_ZIP", "ZIP_CODE", "zip_code", "ZIPCODE", "ZIP", "zip", "adrzip5", "Postal",
        ]

        for idx, feature in enumerate(self.address_features):
            props = feature.get("properties") or {}
            apn = self._extract_prop_value(props, apn_candidates)
            address = self._extract_prop_value(props, addr_candidates)
            city = self._extract_prop_value(props, city_candidates)
            zipcode = self._extract_prop_value(props, zip_candidates)
            row = self.address_table.rowCount()
            self.address_table.insertRow(row)
            for col, value in enumerate((apn, address, city, zipcode)):
                item = QTableWidgetItem(str(value or ""))
                if col == 0:
                    item.setData(Qt.ItemDataRole.UserRole, idx)
                self.address_table.setItem(row, col, item)

        self.address_table.resizeColumnsToContents()
        self.address_table.horizontalHeader().setStretchLastSection(True)
        self.address_table.blockSignals(False)

        src_name = cfg.get("short_name", "Online")
        if self.address_features:
            self.btn_export_csv.setEnabled(True)
            self.btn_clear_results.setEnabled(True)
            self.address_table.selectRow(len(self.address_features) - 1 if self.chk_continuous_pick.isChecked() else 0)
            self._on_address_selection_changed()
            if not auto_zoom:
                self._preview_selected_features_on_map(self._selected_address_features(), zoom=False)
            self.address_result_status.setText(self.tr(
                f"[{src_name}] 共 {len(self.address_features)} 个匹配地块（已高亮预览，可多选合并导出）。",
                f"[{src_name}] {len(self.address_features)} match(es) — previewed on map; select 1 or more to export.",
            ))
        else:
            self._current_assessor_url = ""
            self.btn_download_address.setEnabled(False)
            self.btn_copy_apn.setEnabled(False)
            self.btn_open_assessor.setEnabled(False)
            self.btn_export_csv.setEnabled(False)
            self.btn_clear_results.setEnabled(False)
            self.prop_summary.setVisible(False)
            self._clear_preview()
            self.address_result_status.setText(self.tr(
                f"[{src_name}] 未找到：{normalized}",
                f"[{src_name}] No match found: {normalized}",
            ))

    def search_address_online(self):
        raw = self.address_search.text().strip()
        if not raw:
            QMessageBox.information(self, PLUGIN_NAME, self.tr(
                "请输入地址、项目文件夹名或 APN。",
                "Enter an address, project folder name, or APN.",
            ))
            return

        self.address_table.setRowCount(0)
        self.address_features = []
        self._current_assessor_url = ""
        self.prop_summary.setVisible(False)
        self.btn_download_address.setEnabled(False)
        self.btn_copy_apn.setEnabled(False)
        self.btn_open_assessor.setEnabled(False)
        self.btn_export_csv.setEnabled(False)
        self.btn_clear_results.setEnabled(False)
        self._clear_preview()
        self.address_result_status.setText(self.tr("正在搜索…", "Searching…"))

        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            cfg = self._address_source_config(raw_query=raw)
            if not cfg:
                raise RuntimeError(self._no_service_found_message())
            self._active_search_cfg = cfg
            layer_url = normalize_layer_url(cfg.get("address_layer_url") or cfg.get("layer_url") or "")
            fallback_url = normalize_layer_url(cfg.get("layer_url") or layer_url)
            address_field = cfg.get("address_field", "")
            if not layer_url:
                raise RuntimeError(self.tr(
                    "当前数据源没有可用于搜索的在线图层。",
                    "The current source has no online layer available for search.",
                ))

            normalized, data = search_online_address(
                raw,
                layer_url,
                address_field=address_field,
                result_limit=ADDRESS_RESULT_LIMIT,
                fallback_point_layer_url=fallback_url,
                apn_fields=cfg.get("apn_search_fields"),
                bias_lonlat=transform_canvas_center_wgs84(self.canvas),
            )
        except Exception as exc:
            self.address_result_status.setText(self.tr(f"搜索失败：{exc}", f"Search failed: {exc}"))
            QMessageBox.warning(self, PLUGIN_NAME, str(exc))
            return
        finally:
            QApplication.restoreOverrideCursor()

        self.address_normalized = normalized
        self.address_features = data.get("features", []) or []
        self._populate_address_results(cfg, normalized, auto_zoom=True)

    # ---------------- Multi-Format Export (GPKG / SHP / DXF / GeoJSON) ----------------

    def _export_feature_collection(self, collection, out_dir, base, layer_name, temp_layer_name=None):
        """Export a GeoJSON FeatureCollection to GPKG/SHP/DXF/GeoJSON without leaving temp files on Windows."""
        fmt = self.export_fmt_combo.currentData() or "gpkg"
        raw_text = json.dumps(collection, ensure_ascii=False)

        if fmt == "geojson":
            geojson_path = os.path.join(out_dir, base + ".geojson")
            with open(geojson_path, "w", encoding="utf-8") as f:
                f.write(raw_text)
            return QgsVectorLayer(geojson_path, temp_layer_name or layer_name, "ogr"), geojson_path

        ext_map = {"gpkg": ".gpkg", "shp": ".shp", "dxf": ".dxf"}
        drv_map = {"gpkg": "GPKG", "shp": "ESRI Shapefile", "dxf": "DXF"}
        out_path = os.path.join(out_dir, base + ext_map.get(fmt, ".gpkg"))
        driver = drv_map.get(fmt, "GPKG")

        # Stage intermediate GeoJSON in GDAL in-memory filesystem (/vsimem/) to avoid Windows OGR pool file locks.
        from osgeo import gdal

        vsi_path = f"/vsimem/parcel_export_{uuid.uuid4().hex}.geojson"
        gdal.FileFromMemBuffer(vsi_path, raw_text.encode("utf-8"))
        ok = False
        try:
            temp_layer = QgsVectorLayer(vsi_path, temp_layer_name or layer_name, "ogr")
            if temp_layer.isValid():
                ok = self._write_vector_file(temp_layer, out_path, driver, layer_name)
            temp_layer = None
        finally:
            gdal.Unlink(vsi_path)

        if ok and os.path.exists(out_path):
            return QgsVectorLayer(out_path, layer_name, "ogr"), out_path

        # Fallback: write GeoJSON directly if target driver failed
        geojson_path = os.path.join(out_dir, base + ".geojson")
        with open(geojson_path, "w", encoding="utf-8") as f:
            f.write(raw_text)
        return QgsVectorLayer(geojson_path, temp_layer_name or layer_name, "ogr"), geojson_path

    def _write_vector_file(self, layer, out_path, driver_name="GPKG", layer_name="Parcels"):
        try:
            options = QgsVectorFileWriter.SaveVectorOptions()
            options.driverName = driver_name
            options.fileEncoding = "UTF-8"
            if driver_name == "GPKG":
                options.layerName = layer_name
            if driver_name == "DXF":
                # AutoCAD DXF driver rejects arbitrary attribute schemas unless skipAttributeCreation is enabled.
                options.skipAttributeCreation = True
            options.actionOnExistingFile = QgsVectorFileWriter.ActionOnExistingFile.CreateOrOverwriteFile
            result = QgsVectorFileWriter.writeAsVectorFormatV3(
                layer, out_path, QgsProject.instance().transformContext(), options
            )
            error_code = result[0] if isinstance(result, tuple) else result
            return error_code == QgsVectorFileWriter.WriterError.NoError
        except Exception as exc:
            QgsMessageLog.logMessage(f"Export {driver_name} failed: {exc}", PLUGIN_NAME, Qgis.MessageLevel.Warning)
            return False

    def download_selected_address_parcel(self, *args):
        features = self._selected_address_features()
        if not features:
            QMessageBox.information(self, PLUGIN_NAME, self.tr(
                "请先搜索地址或 APN 并选择至少一个结果。",
                "Search an address/APN (or click the map) and select at least one result first.",
            ))
            return

        out_dir = self.output_dir.text().strip()
        if not out_dir:
            QMessageBox.warning(self, PLUGIN_NAME, self.tr("请先选择输出目录。", "Choose an output folder first."))
            return
        os.makedirs(out_dir, exist_ok=True)
        self._save_settings()

        cfg = self._active_search_cfg or {}
        first_props = features[0].get("properties") or {}
        apn = (
            self._extract_prop_value(first_props, [cfg.get("address_apn_field", "")] + list(APN_FIELD_CANDIDATES))
            or "Parcel"
        )
        address = (
            self._extract_prop_value(first_props, [cfg.get("address_field", "")] + list(ADDRESS_FIELD_CANDIDATES))
            or self.address_normalized
            or "Address"
        )

        def safe_name(value, max_len=60):
            text = re.sub(r"[^A-Za-z0-9_-]+", "_", str(value or "").strip())
            text = re.sub(r"_+", "_", text).strip("_")
            return (text[:max_len] or "Parcel")

        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        if len(features) == 1:
            base = f"{safe_name(cfg.get('short_name', 'Parcel'))}_{safe_name(apn, 24)}_{safe_name(address, 45)}_{stamp}"
            layer_name = f"APN_{safe_name(apn, 30)}"
        else:
            base = f"{safe_name(cfg.get('short_name', 'Parcel'))}_Batch_{len(features)}parcels_{stamp}"
            layer_name = f"{safe_name(cfg.get('short_name', 'Parcels'))}_{len(features)}lots"

        collection = {"type": "FeatureCollection", "features": features}
        try:
            final_layer, saved_path = self._export_feature_collection(collection, out_dir, base, layer_name)
        except Exception as exc:
            QMessageBox.critical(self, PLUGIN_NAME, self.tr(f"保存地块失败：\n{exc}", f"Could not save parcel(s):\n{exc}"))
            return

        if not final_layer.isValid():
            QMessageBox.critical(self, PLUGIN_NAME, self.tr(
                "地块已找到，但 QGIS 无法读取或加载导出的文件。",
                "Parcel found, but QGIS could not read or load the exported file.",
                "Parcela encontrada, pero QGIS no pudo leer o cargar el archivo exportado.",
                "Parcelle trouvée, mais QGIS n'a pas pu lire ou charger le fichier exporté.",
            ))
            return

        self._clear_preview()
        QgsProject.instance().addMapLayer(final_layer)
        apn_field = detect_apn_field(final_layer)
        if not saved_path.lower().endswith(".dxf"):
            self._apply_parcel_style(final_layer, apn_field, self.chk_online_label.isChecked())
        self.current_layer = final_layer
        self.current_apn_field = apn_field
        self.current_online_layer = final_layer
        self.iface.setActiveLayer(final_layer)

        ids = [f.id() for f in final_layer.getFeatures()]
        if ids:
            final_layer.selectByIds(ids)
            try:
                self.canvas.zoomToSelected(final_layer)
                self.canvas.zoomOut()
            except Exception as exc:
                QgsMessageLog.logMessage(str(exc), PLUGIN_NAME, Qgis.MessageLevel.Info)
        self.canvas.refresh()
        self._check_layer_crs_transform(final_layer, interactive=True)

        msg = self.tr(
            f"已导出 {len(features)} 个地块 → {saved_path}",
            f"Exported {len(features)} parcel(s) → {saved_path}",
        )
        self.status.setText(msg)
        self.iface.messageBar().pushMessage(PLUGIN_NAME, msg, level=Qgis.MessageLevel.Success, duration=6)

    # ---------------- Extent Download with POST & Cancel ----------------

    def _request_cancel_download(self):
        self._cancel_download_flag = True
        self.status.setText(self.tr("正在取消下载…", "Canceling download…"))

    def _current_online_source(self):
        key = self.source_combo.currentData()
        if key == AUTO_US_KEY:
            cfg = self._resolve_auto_us_source_from_canvas(allow_network=True)
            if not cfg:
                lonlat = transform_canvas_center_wgs84(self.canvas)
                raise RuntimeError(self._no_service_found_message(lonlat[0], lonlat[1]))
            layer_url = normalize_layer_url(cfg.get("layer_url", ""))
            wkid = int(cfg.get("wkid", 3857))
            self.service_url.setText(layer_url)
            self.service_epsg.setValue(wkid)
            short_name = cfg.get("short_name", "Parcels") + "_Parcels"
            return layer_url, wkid, short_name

        if isinstance(key, str) and key.startswith("bookmark:"):
            cfg = self._bookmark_config(key)
            if cfg:
                return normalize_layer_url(cfg["layer_url"]), int(cfg["wkid"]), cfg["short_name"] + "_Parcels"

        layer_url = normalize_layer_url(self.service_url.text())
        if not layer_url:
            raise RuntimeError(self.tr("请输入 ArcGIS 图层 URL。", "Enter an ArcGIS layer URL."))
        if key == "custom":
            if self._custom_meta.get("url") != layer_url:
                self.detect_custom_service(interactive=False)
            wkid = int(self.service_epsg.value())
            short_name = (self._custom_meta.get("name") or "Custom") + "_Parcels"
        else:
            wkid = int(self.service_epsg.value())
            short_name = ONLINE_SOURCES.get(key, {}).get("short_name", "Parcels") + "_Parcels"
        return layer_url, wkid, short_name

    def check_online_extent(self):
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            layer_url, wkid, _ = self._current_online_source()
            extent = transform_canvas_extent_to_service(self.canvas, wkid)
            count = count_online_parcels(extent, layer_url, wkid)
        except Exception as exc:
            self.extent_info.setText(self.tr(f"查询失败：{exc}", f"Query failed: {exc}"))
            QMessageBox.warning(self, PLUGIN_NAME, str(exc))
            return
        finally:
            QApplication.restoreOverrideCursor()
        if count > ONLINE_SOFT_LIMIT:
            suffix = self.tr("建议缩小地图范围后再下载。", "Zoom in before downloading.")
        else:
            suffix = self.tr("可以下载。", "Ready to download.")
        self.extent_info.setText(self.tr(
            f"当前工作范围约 {count:,} 个地块。{suffix}",
            f"Current work extent: about {count:,} parcels. {suffix}",
        ))
        self.status.setText(self.tr(f"在线检查：{count:,} 个地块", f"Online check: {count:,} parcels"))

    def download_current_extent(self):
        out_dir = self.output_dir.text().strip()
        if not out_dir:
            QMessageBox.warning(self, PLUGIN_NAME, self.tr("请先选择输出目录。", "Choose an output folder first."))
            return
        os.makedirs(out_dir, exist_ok=True)
        self._save_settings()

        work_extent = QgsRectangle(self.canvas.extent())
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            layer_url, wkid, short_name = self._current_online_source()
            service_extent = transform_canvas_extent_to_service(self.canvas, wkid)
            count = count_online_parcels(service_extent, layer_url, wkid)
        except Exception as exc:
            QMessageBox.warning(self, PLUGIN_NAME, str(exc))
            return
        finally:
            QApplication.restoreOverrideCursor()

        if count <= 0:
            QMessageBox.information(self, PLUGIN_NAME, self.tr(
                "当前工作范围没有返回地块。请确认地图位置、数据源和 EPSG。",
                "No parcels returned for the current work extent. Check map location, source, and EPSG.",
            ))
            return

        if count > ONLINE_SOFT_LIMIT:
            answer = QMessageBox.question(self, PLUGIN_NAME, self.tr(
                f"当前范围约有 {count:,} 个地块，下载量较大。建议缩小地图范围。仍然继续？",
                f"The current extent contains about {count:,} parcels. Zooming in is recommended. Continue anyway?",
            ))
            if answer != QMessageBox.StandardButton.Yes:
                return

        self._cancel_download_flag = False
        self.btn_cancel_extent.setEnabled(True)
        self.progress.setValue(0)
        self.status.setText(self.tr(f"正在下载 {count:,} 个地块…", f"Downloading {count:,} parcels…"))

        def progress(done, total):
            pct = int((done / total) * 100) if total else 0
            self.progress.setValue(pct)
            self.status.setText(self.tr(f"下载中：{done:,} / {total:,}", f"Downloading: {done:,} / {total:,}"))
            QApplication.processEvents()

        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            geojson = download_online_geojson(
                service_extent,
                layer_url,
                wkid,
                SERVICE_PAGE_SIZE,
                progress,
                cancel_check=lambda: self._cancel_download_flag,
            )
        except InterruptedError:
            self.status.setText(self.tr("下载已取消。", "Download canceled."))
            return
        except Exception as exc:
            QMessageBox.critical(self, PLUGIN_NAME, self.tr(f"地块下载失败：\n{exc}", f"Parcel download failed:\n{exc}"))
            self.status.setText(self.tr("下载失败", "Download failed"))
            return
        finally:
            self.btn_cancel_extent.setEnabled(False)
            QApplication.restoreOverrideCursor()

        features = geojson.get("features", [])
        if not features:
            QMessageBox.information(self, PLUGIN_NAME, self.tr("服务未返回地块要素。", "The service returned no parcel features."))
            return

        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_base = re.sub(r"[^A-Za-z0-9_-]+", "_", short_name).strip("_") or "Parcels"
        base = f"{safe_base}_{stamp}"
        try:
            final_layer, saved_path = self._export_feature_collection(
                geojson, out_dir, base, safe_base, temp_layer_name=base
            )
        except Exception as exc:
            QMessageBox.critical(self, PLUGIN_NAME, self.tr(f"保存地块失败：\n{exc}", f"Could not save parcels:\n{exc}"))
            return

        if not final_layer.isValid():
            QMessageBox.critical(self, PLUGIN_NAME, self.tr(
                "文件已保存但无法载入 QGIS。",
                "Saved data could not be loaded into QGIS.",
                "Los datos guardados no se pudieron cargar en QGIS.",
                "Impossible de charger les données enregistrées dans QGIS.",
            ))
            return

        QgsProject.instance().addMapLayer(final_layer)
        apn_field = detect_apn_field(final_layer)
        if not saved_path.lower().endswith(".dxf"):
            self._apply_parcel_style(final_layer, apn_field, self.chk_online_label.isChecked())
        self.current_layer = final_layer
        self.current_apn_field = apn_field
        self.current_online_layer = final_layer
        self.iface.setActiveLayer(final_layer)

        if not work_extent.isEmpty():
            self.canvas.setExtent(work_extent)
        self.canvas.refresh()
        self._check_layer_crs_transform(final_layer, interactive=True)

        self.progress.setValue(100)
        msg = self.tr(
            f"完成：{len(features):,} 个地块 → {saved_path}",
            f"Finished: {len(features):,} parcels → {saved_path}",
        )
        self.status.setText(msg)
        self.iface.messageBar().pushMessage(PLUGIN_NAME, msg, level=Qgis.MessageLevel.Success, duration=8)

    # ---------------- Loaded Layer APN Search ----------------

    def search_loaded_apn(self):
        layer = self.current_layer
        field = self.current_apn_field
        if layer is None or not layer.isValid():
            layer = self.iface.activeLayer()
            if layer is not None and layer.isValid():
                field = detect_apn_field(layer)

        if layer is None or not layer.isValid():
            QMessageBox.information(self, PLUGIN_NAME, self.tr("请先加载或激活 Parcel 图层。", "Load or activate a Parcel layer first."))
            return
        if not field:
            QMessageBox.warning(self, PLUGIN_NAME, self.tr("未检测到 APN/Parcel ID 字段。", "No APN/Parcel ID field was detected."))
            return

        value = self.apn_search.text().strip()
        if not value:
            return
        normalized = re.sub(r"[\s\-_/]+", "", value).upper()
        norm_expr = f"upper(replace(replace(replace(replace(to_string(\"{field}\"), '-', ''), ' ', ''), '_', ''), '/', ''))"
        exact_expr = f"{norm_expr} = {QgsExpression.quotedString(normalized)}"
        ids = [f.id() for f in layer.getFeatures(QgsFeatureRequest().setFilterExpression(exact_expr))]
        if not ids:
            # Partial / contains fallback for leading zeros or partial parcel numbers
            like_expr = f"{norm_expr} LIKE {QgsExpression.quotedString('%' + normalized + '%')}"
            ids = [f.id() for f in layer.getFeatures(QgsFeatureRequest().setFilterExpression(like_expr))]
        if not ids:
            QMessageBox.information(self, PLUGIN_NAME, self.tr(f"未找到 APN：{value}", f"APN not found: {value}"))
            return
        layer.selectByIds(ids)
        self.iface.setActiveLayer(layer)
        try:
            self.canvas.zoomToSelected(layer)
        except Exception as exc:
            QgsMessageLog.logMessage(str(exc), PLUGIN_NAME, Qgis.MessageLevel.Info)
        self.status.setText(self.tr(
            f"已选择 {len(ids)} 个地块：{value}",
            f"Selected {len(ids)} parcel(s): {value}",
        ))
