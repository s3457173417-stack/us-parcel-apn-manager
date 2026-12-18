from urllib.parse import quote, urlparse

PLUGIN_NAME = "US Parcel / APN Data Manager"
PLUGIN_VERSION = "0.9.0"
SETTINGS_ROOT = "ParcelAPNDataManager"

ONLINE_SOFT_LIMIT = 50000
SERVICE_PAGE_SIZE = 500
ADDRESS_RESULT_LIMIT = 30

AUTO_US_KEY = "auto_us"
# Keep AUTO_AZ_KEY alias for backward compatibility
AUTO_AZ_KEY = AUTO_US_KEY

LANGUAGES = [
    ("English", "en"),
    ("简体中文", "zh"),
    ("Español", "es"),
    ("Français", "fr"),
]

EXPORT_FORMATS = [
    ("GeoPackage (.gpkg)", "gpkg"),
    ("Shapefile (.shp)", "shp"),
    ("AutoCAD DXF (.dxf)", "dxf"),
    ("GeoJSON (.geojson)", "geojson"),
]

ONLINE_SOURCES = {
    # ---------------- Arizona (11 Counties) ----------------
    "maricopa": {
        "state": "AZ",
        "county": "maricopa",
        "label_en": "[AZ] Maricopa County (Phoenix / Scottsdale / Mesa)",
        "label_zh": "[AZ 亚利桑那] Maricopa County（马里科帕县 - Phoenix/Mesa）",
        "label_es": "[AZ] Condado de Maricopa (Phoenix / Scottsdale / Mesa)",
        "label_fr": "[AZ] Comté de Maricopa (Phoenix / Scottsdale / Mesa)",
        "short_name": "AZ_Maricopa",
        "layer_url": "https://gis.mcassessor.maricopa.gov/arcgis/rest/services/Parcels/MapServer/0",
        "wkid": 3857,
        "address_layer_url": "https://gis.mcassessor.maricopa.gov/arcgis/rest/services/MaricopaDynamicQueryService/MapServer/3",
        "address_field": "PHYSICAL_ADDRESS",
        "address_city_field": "PHYSICAL_CITY",
        "address_zip_field": "PHYSICAL_ZIP",
        "address_apn_field": "APN_DASH",
        "apn_search_fields": ["APN_DASH", "APN"],
        "bbox_wgs84": (-113.35, 32.50, -111.04, 34.05),
    },
    "pima": {
        "state": "AZ",
        "county": "pima",
        "label_en": "[AZ] Pima County (Tucson / Marana / Oro Valley)",
        "label_zh": "[AZ 亚利桑那] Pima County（皮马县 - Tucson/Marana）",
        "label_es": "[AZ] Condado de Pima (Tucson / Marana / Oro Valley)",
        "label_fr": "[AZ] Comté de Pima (Tucson / Marana / Oro Valley)",
        "short_name": "AZ_Pima",
        "layer_url": "https://gisdata.pima.gov/arcgis1/rest/services/GISOpenData/LandRecords/MapServer/12",
        "wkid": 2868,
        "address_layer_url": "https://gisdata.pima.gov/arcgis1/rest/services/GISOpenData/LandRecords/MapServer/12",
        "address_field": "ADDRESS_OL",
        "address_city_field": "JURIS_OL",
        "address_zip_field": "",
        "address_apn_field": "PARCEL",
        "apn_search_fields": ["PARCEL"],
        "bbox_wgs84": (-113.35, 31.42, -110.44, 32.52),
    },
    "pinal": {
        "state": "AZ",
        "county": "pinal",
        "label_en": "[AZ] Pinal County (Casa Grande / Maricopa / Apache Jct)",
        "label_zh": "[AZ 亚利桑那] Pinal County（皮纳尔县 - Casa Grande）",
        "label_es": "[AZ] Condado de Pinal (Casa Grande / Apache Jct)",
        "label_fr": "[AZ] Comté de Pinal (Casa Grande / Apache Jct)",
        "short_name": "AZ_Pinal",
        "layer_url": "https://services7.arcgis.com/MlfUGd2UJYefAS7v/arcgis/rest/services/County_Tax_Parcels_SmartGov/FeatureServer/0",
        "wkid": 4326,
        "address_layer_url": "https://services7.arcgis.com/MlfUGd2UJYefAS7v/arcgis/rest/services/County_Tax_Parcels_SmartGov/FeatureServer/0",
        "address_field": "site_address",
        "address_city_field": "site_city",
        "address_zip_field": "site_zip",
        "address_apn_field": "parcel_number",
        "apn_search_fields": ["parcel_number"],
        "bbox_wgs84": (-112.21, 32.50, -110.45, 33.48),
    },
    "yavapai": {
        "state": "AZ",
        "county": "yavapai",
        "label_en": "[AZ] Yavapai County (Prescott / Sedona / Cottonwood)",
        "label_zh": "[AZ 亚利桑那] Yavapai County（亚瓦派县 - Prescott/Sedona）",
        "label_es": "[AZ] Condado de Yavapai (Prescott / Sedona)",
        "label_fr": "[AZ] Comté de Yavapai (Prescott / Sedona)",
        "short_name": "AZ_Yavapai",
        "layer_url": "https://services1.arcgis.com/BajuNXbtZNiBKFkx/arcgis/rest/services/Parcels_in_Yavapai_County/FeatureServer/0",
        "wkid": 2223,
        "address_layer_url": "https://services1.arcgis.com/BajuNXbtZNiBKFkx/arcgis/rest/services/Parcels_in_Yavapai_County/FeatureServer/0",
        "address_field": "SITUS_ADD_DOR",
        "address_city_field": "",
        "address_zip_field": "",
        "address_apn_field": "PARLABEL",
        "apn_search_fields": ["PARLABEL", "PARCEL_ID"],
        "bbox_wgs84": (-113.34, 33.88, -111.45, 35.53),
    },
    "coconino": {
        "state": "AZ",
        "county": "coconino",
        "label_en": "[AZ] Coconino County (Flagstaff / Page / Williams)",
        "label_zh": "[AZ 亚利桑那] Coconino County（科科尼诺县 - Flagstaff/Page）",
        "label_es": "[AZ] Condado de Coconino (Flagstaff / Page)",
        "label_fr": "[AZ] Comté de Coconino (Flagstaff / Page)",
        "short_name": "AZ_Coconino",
        "layer_url": "https://services1.arcgis.com/Rlvx5g8pKeK13apH/arcgis/rest/services/Coconino_County_Parcels_Public_View/FeatureServer/0",
        "wkid": 2223,
        "address_layer_url": "https://services1.arcgis.com/Rlvx5g8pKeK13apH/arcgis/rest/services/Coconino_County_Parcels_Public_View/FeatureServer/0",
        "address_field": "SITUS",
        "address_city_field": "SITUS_CITY",
        "address_zip_field": "SITUS_ZIP",
        "address_apn_field": "APN",
        "apn_search_fields": ["APN"],
        "bbox_wgs84": (-113.35, 34.85, -110.75, 37.00),
    },
    "yuma": {
        "state": "AZ",
        "county": "yuma",
        "label_en": "[AZ] Yuma County (Yuma / Somerton / San Luis)",
        "label_zh": "[AZ 亚利桑那] Yuma County（尤马县 - Yuma）",
        "label_es": "[AZ] Condado de Yuma (Yuma / Somerton)",
        "label_fr": "[AZ] Comté de Yuma (Yuma / Somerton)",
        "short_name": "AZ_Yuma",
        "layer_url": "https://gis.ci.yuma.az.us/server/rest/services/pan/Parcels/MapServer/0",
        "wkid": 2224,
        "address_layer_url": "https://gis.ci.yuma.az.us/server/rest/services/pan/Parcels/MapServer/0",
        "address_field": "SITUS_ADDR",
        "address_city_field": "OWNER_CITY",
        "address_zip_field": "OWNER_ZIP",
        "address_apn_field": "PARCEL_ID",
        "apn_search_fields": ["PARCEL_ID", "PARSED_ID"],
        "bbox_wgs84": (-114.82, 32.00, -113.33, 33.48),
    },
    "cochise": {
        "state": "AZ",
        "county": "cochise",
        "label_en": "[AZ] Cochise County (Sierra Vista / Bisbee / Benson)",
        "label_zh": "[AZ 亚利桑那] Cochise County（科奇斯县 - Sierra Vista）",
        "label_es": "[AZ] Condado de Cochise (Sierra Vista / Bisbee)",
        "label_fr": "[AZ] Comté de Cochise (Sierra Vista / Bisbee)",
        "short_name": "AZ_Cochise",
        "layer_url": "https://services6.arcgis.com/Yxem0VOcqSy8T6TE/arcgis/rest/services/Cad_Parcel_TaxInfo/FeatureServer/0",
        "wkid": 4326,
        "address_layer_url": "https://services6.arcgis.com/Yxem0VOcqSy8T6TE/arcgis/rest/services/Cad_Parcel_TaxInfo/FeatureServer/0",
        "address_field": "situs_address",
        "address_city_field": "city",
        "address_zip_field": "zip_code",
        "address_apn_field": "apn",
        "apn_search_fields": ["apn"],
        "bbox_wgs84": (-110.45, 31.33, -109.04, 32.43),
    },
    "navajo": {
        "state": "AZ",
        "county": "navajo",
        "label_en": "[AZ] Navajo County (Show Low / Winslow / Holbrook)",
        "label_zh": "[AZ 亚利桑那] Navajo County（纳瓦霍县 - Show Low）",
        "label_es": "[AZ] Condado de Navajo (Show Low / Winslow)",
        "label_fr": "[AZ] Comté de Navajo (Show Low / Winslow)",
        "short_name": "AZ_Navajo",
        "layer_url": "https://services.arcgis.com/cghC2lEIpJ2TRrs5/arcgis/rest/services/Parcels/FeatureServer/0",
        "wkid": 4269,
        "address_layer_url": "https://services.arcgis.com/cghC2lEIpJ2TRrs5/arcgis/rest/services/Parcels/FeatureServer/0",
        "address_field": "SitusAddress",
        "address_city_field": "Jurisdiction",
        "address_zip_field": "",
        "address_apn_field": "APN",
        "apn_search_fields": ["APN", "AccountNumber"],
        "bbox_wgs84": (-110.75, 33.85, -109.85, 37.00),
    },
    "santa_cruz": {
        "state": "AZ",
        "county": "santa_cruz",
        "label_en": "[AZ] Santa Cruz County (Nogales / Rio Rico)",
        "label_zh": "[AZ 亚利桑那] Santa Cruz County（圣克鲁斯县 - Nogales）",
        "label_es": "[AZ] Condado de Santa Cruz (Nogales / Rio Rico)",
        "label_fr": "[AZ] Comté de Santa Cruz (Nogales / Rio Rico)",
        "short_name": "AZ_SantaCruz",
        "layer_url": "https://services.arcgis.com/C34zQ7veRS0V1t04/arcgis/rest/services/Parcels/FeatureServer/0",
        "wkid": 26912,
        "address_layer_url": "https://services.arcgis.com/C34zQ7veRS0V1t04/arcgis/rest/services/Parcels/FeatureServer/0",
        "address_field": "SITE_ADDRESS",
        "address_city_field": "SITE_CITY",
        "address_zip_field": "SITE_ZIP",
        "address_apn_field": "APN",
        "apn_search_fields": ["APN", "PARCEL"],
        "bbox_wgs84": (-111.37, 31.33, -110.45, 31.78),
    },
    "gila": {
        "state": "AZ",
        "county": "gila",
        "label_en": "[AZ] Gila County (Payson / Globe)",
        "label_zh": "[AZ 亚利桑那] Gila County（希拉县 - Payson/Globe）",
        "label_es": "[AZ] Condado de Gila (Payson / Globe)",
        "label_fr": "[AZ] Comté de Gila (Payson / Globe)",
        "short_name": "AZ_Gila",
        "layer_url": "https://services1.arcgis.com/PEZ16KoOWXoETFQ5/arcgis/rest/services/Parcels_View3/FeatureServer/0",
        "wkid": 3857,
        "address_layer_url": "https://services1.arcgis.com/PEZ16KoOWXoETFQ5/arcgis/rest/services/Parcels_View3/FeatureServer/0",
        "address_field": "",
        "address_city_field": "",
        "address_zip_field": "",
        "address_apn_field": "APN",
        "apn_search_fields": ["APN", "LAPN"],
        "bbox_wgs84": (-111.55, 33.00, -110.35, 34.45),
    },
    "apache": {
        "state": "AZ",
        "county": "apache",
        "label_en": "[AZ] Apache County (St. Johns / Springerville / Eagar)",
        "label_zh": "[AZ 亚利桑那] Apache County（阿帕奇县 - St. Johns）",
        "label_es": "[AZ] Condado de Apache (St. Johns / Springerville)",
        "label_fr": "[AZ] Comté d'Apache (St. Johns / Springerville)",
        "short_name": "AZ_Apache",
        "layer_url": "https://services8.arcgis.com/KyZIQDOsXnGaTxj2/arcgis/rest/services/Parcels/FeatureServer/0",
        "wkid": 3857,
        "address_layer_url": "https://services8.arcgis.com/KyZIQDOsXnGaTxj2/arcgis/rest/services/Parcels/FeatureServer/0",
        "address_field": "SITUS",
        "address_city_field": "",
        "address_zip_field": "",
        "address_apn_field": "PARCEL_NUM",
        "apn_search_fields": ["PARCEL_NUM", "PARCEL_NO"],
        "bbox_wgs84": (-109.85, 33.45, -109.04, 37.00),
    },

    # ---------------- California (Major Southern CA Counties) ----------------
    "ca_los_angeles": {
        "state": "CA",
        "county": "los_angeles",
        "label_en": "[CA] Los Angeles County (Official Assessor — 2.43M Parcels)",
        "label_zh": "[CA 加州] Los Angeles County（洛杉矶县官方 243 万地块）",
        "label_es": "[CA] Condado de Los Ángeles (Oficial — 2.43M parcelas)",
        "label_fr": "[CA] Comté de Los Angeles (Officiel — 2,43M parcelles)",
        "short_name": "CA_LosAngeles",
        "layer_url": "https://public.gis.lacounty.gov/public/rest/services/LACounty_Cache/LACounty_Parcel/MapServer/0",
        "wkid": 3857,
        "address_layer_url": "https://public.gis.lacounty.gov/public/rest/services/LACounty_Cache/LACounty_Parcel/MapServer/0",
        "address_field": "SitusAddress",
        "address_city_field": "SitusCity",
        "address_zip_field": "SitusZIP",
        "address_apn_field": "APN",
        "apn_search_fields": ["APN", "AIN"],
        "bbox_wgs84": (-118.95, 33.70, -117.64, 34.83),
    },
    "ca_san_diego": {
        "state": "CA",
        "county": "san_diego",
        "label_en": "[CA] San Diego County (San Diego / Oceanside / Chula Vista)",
        "label_zh": "[CA 加州] San Diego County（圣迭戈县）",
        "label_es": "[CA] Condado de San Diego",
        "label_fr": "[CA] Comté de San Diego",
        "short_name": "CA_SanDiego",
        "layer_url": "https://services7.arcgis.com/RLQtED7qlYHuT1ha/arcgis/rest/services/Parcels_Addresses/FeatureServer/0",
        "wkid": 3857,
        "address_layer_url": "https://services7.arcgis.com/RLQtED7qlYHuT1ha/arcgis/rest/services/Parcels_Addresses/FeatureServer/0",
        # San Diego splits situs address into SITUS_ADDR (number) + SITUS_STRE (name);
        # leaving address_field empty uses accurate geocoding + polygon spatial intersect instead of mailing OWN_ADDR1.
        "address_field": "",
        "address_city_field": "SITUS_COMM",
        "address_zip_field": "SITUS_ZIP",
        "address_apn_field": "APN_8",
        "apn_search_fields": ["APN_8", "APN", "PARCELID"],
        "bbox_wgs84": (-117.61, 32.53, -116.08, 33.51),
    },
    "ca_riverside": {
        "state": "CA",
        "county": "riverside",
        "label_en": "[CA] Riverside County (Riverside / Palm Springs / Corona)",
        "label_zh": "[CA 加州] Riverside County（河滨县）",
        "label_es": "[CA] Condado de Riverside",
        "label_fr": "[CA] Comté de Riverside",
        "short_name": "CA_Riverside",
        "layer_url": "https://gis.conserveriverside.com/arcgis/rest/services/PublicServices/Parcel_Info_Public/FeatureServer/0",
        "wkid": 2230,
        "address_layer_url": "https://gis.conserveriverside.com/arcgis/rest/services/PublicServices/Parcel_Info_Public/FeatureServer/0",
        "address_field": "situs_street",
        "address_city_field": "situs_city",
        "address_zip_field": "zip_code",
        "address_apn_field": "apn",
        "apn_search_fields": ["apn"],
        "bbox_wgs84": (-117.68, 33.42, -114.43, 34.08),
    },
    "ca_san_bernardino": {
        "state": "CA",
        "county": "san_bernardino",
        "label_en": "[CA] San Bernardino County (Ontario / Victorville / Barstow)",
        "label_zh": "[CA 加州] San Bernardino County（圣贝纳迪诺县）",
        "label_es": "[CA] Condado de San Bernardino",
        "label_fr": "[CA] Comté de San Bernardino",
        "short_name": "CA_SanBernardino",
        "layer_url": "https://services.arcgis.com/aA3snZwJfFkVyDuP/arcgis/rest/services/Parcels_for_San_Bernardino_County/FeatureServer/0",
        "wkid": 3857,
        "address_layer_url": "https://services.arcgis.com/aA3snZwJfFkVyDuP/arcgis/rest/services/Parcels_for_San_Bernardino_County/FeatureServer/0",
        "address_field": "",
        "address_city_field": "",
        "address_zip_field": "",
        "address_apn_field": "ParcelNumber",
        "apn_search_fields": ["ParcelNumber"],
        "bbox_wgs84": (-117.80, 33.87, -114.13, 35.81),
    },

    # ---------------- Texas Major Metros (Verified Queryable Official Appraisal Services) ----------------
    "tx_harris": {
        "state": "TX",
        "county": "harris",
        "label_en": "[TX] Harris County / Houston (HCAD — 1.55M Parcels)",
        "label_zh": "[TX 德州] Harris County（休斯顿 HCAD — 155 万地块）",
        "label_es": "[TX] Condado de Harris / Houston (HCAD — 1.55M parcelas)",
        "label_fr": "[TX] Comté de Harris / Houston (HCAD — 1,55M parcelles)",
        "short_name": "TX_Harris",
        "layer_url": "https://www.gis.hctx.net/arcgishcpid/rest/services/HCAD/Parcels/MapServer/0",
        "wkid": 2278,
        "address_layer_url": "https://www.gis.hctx.net/arcgishcpid/rest/services/HCAD/Parcels/MapServer/0",
        "address_field": "",
        "address_city_field": "mail_city",
        "address_zip_field": "mail_zip",
        "address_apn_field": "HCAD_NUM",
        "apn_search_fields": ["HCAD_NUM", "acct_num", "LOWPARCELID"],
        "bbox_wgs84": (-95.96, 29.49, -94.90, 30.17),
    },
    "tx_dallas": {
        "state": "TX",
        "county": "dallas",
        "label_en": "[TX] Dallas County / Dallas (DCAD — 845K Parcels)",
        "label_zh": "[TX 德州] Dallas County（达拉斯 DCAD — 84.5 万地块）",
        "label_es": "[TX] Condado de Dallas (DCAD — 845K parcelas)",
        "label_fr": "[TX] Comté de Dallas (DCAD — 845K parcelles)",
        "short_name": "TX_Dallas",
        "layer_url": "https://maps.dcad.org/prdwa/rest/services/Property/ParcelQuery/MapServer/4",
        "wkid": 3857,
        "address_layer_url": "https://maps.dcad.org/prdwa/rest/services/Property/ParcelQuery/MapServer/4",
        "address_field": "SITEADDRESS",
        "address_city_field": "PSTLCITY",
        "address_zip_field": "PSTLZIP5",
        "address_apn_field": "PARCELID",
        "apn_search_fields": ["PARCELID", "LOWPARCELID"],
        "bbox_wgs84": (-97.04, 32.54, -96.51, 32.99),
    },
    "tx_travis": {
        "state": "TX",
        "county": "travis",
        "label_en": "[TX] Travis County / Austin (TCAD — 390K Parcels)",
        "label_zh": "[TX 德州] Travis County（奥斯汀 TCAD — 39 万地块）",
        "label_es": "[TX] Condado de Travis / Austin (TCAD — 390K parcelas)",
        "label_fr": "[TX] Comté de Travis / Austin (TCAD — 390K parcelles)",
        "short_name": "TX_Travis",
        "layer_url": "https://gis.traviscountytx.gov/server1/rest/services/Boundaries_and_Jurisdictions/TCAD_public/MapServer/0",
        "wkid": 2277,
        "address_layer_url": "https://gis.traviscountytx.gov/server1/rest/services/Boundaries_and_Jurisdictions/TCAD_public/MapServer/0",
        "address_field": "situs_address",
        "address_city_field": "situs_city",
        "address_zip_field": "situs_zip",
        "address_apn_field": "PROP_ID",
        "apn_search_fields": ["PROP_ID", "geo_id"],
        "bbox_wgs84": (-98.18, 30.02, -97.37, 30.63),
    },

    # ---------------- Verified Statewide Official US Sources (16 States) ----------------
    "nc_statewide": {
        "state": "NC",
        "county": "*",
        "label_en": "[NC] North Carolina Statewide Parcels (NC OneMap — All 100 Counties)",
        "label_zh": "[NC 北卡] 全州官方地块（NC OneMap 覆盖 100 县 — 594 万地块）",
        "label_es": "[NC] Parcelas Estatales de Carolina del Norte (100 condados)",
        "label_fr": "[NC] Parcelles de Caroline du Nord (100 comtés)",
        "short_name": "NC_Statewide",
        "layer_url": "https://services.nconemap.gov/secure/rest/services/NC1Map_Parcels/FeatureServer/1",
        "wkid": 2264,
        "address_layer_url": "https://services.nconemap.gov/secure/rest/services/NC1Map_Parcels/FeatureServer/1",
        "address_field": "siteadd",
        "address_city_field": "scity",
        "address_zip_field": "mzip",
        "address_apn_field": "parno",
        "apn_search_fields": ["parno", "altparno"],
        "bbox_wgs84": (-84.32, 33.84, -75.46, 36.59),
    },
    "fl_statewide": {
        "state": "FL",
        "county": "*",
        "label_en": "[FL] Florida Statewide Cadastral Parcels (All 67 Counties)",
        "label_zh": "[FL 佛州] 全州官方地籍地块（覆盖全州 67 县）",
        "label_es": "[FL] Parcelas Catastrales Estatales de Florida (67 condados)",
        "label_fr": "[FL] Parcelles cadastrales de Floride (67 comtés)",
        "short_name": "FL_Statewide",
        "layer_url": "https://services9.arcgis.com/Gh9awoU677aKree0/arcgis/rest/services/Florida_Statewide_Cadastral/FeatureServer/0",
        "wkid": 6439,
        "address_layer_url": "https://services9.arcgis.com/Gh9awoU677aKree0/arcgis/rest/services/Florida_Statewide_Cadastral/FeatureServer/0",
        "address_field": "PHY_ADDR1",
        "address_city_field": "PHY_CITY",
        "address_zip_field": "PHY_ZIPCD",
        "address_apn_field": "PARCELNO",
        "apn_search_fields": ["PARCELNO", "PARCEL_ID"],
        "bbox_wgs84": (-87.63, 24.40, -80.03, 31.00),
    },
    "fl_miami_dade": {
        "state": "FL",
        "county": "miami_dade",
        "label_en": "[FL] Miami-Dade County (Miami / Hialeah / Homestead)",
        "label_zh": "[FL 佛州] Miami-Dade County（迈阿密-戴德县）",
        "label_es": "[FL] Condado de Miami-Dade (Miami)",
        "label_fr": "[FL] Comté de Miami-Dade (Miami)",
        "short_name": "FL_MiamiDade",
        "layer_url": "https://services.arcgis.com/8Pc9XBTAsYuxx9Ny/arcgis/rest/services/Parcelpoly_gdb/FeatureServer/0",
        "wkid": 3857,
        "address_layer_url": "https://services.arcgis.com/8Pc9XBTAsYuxx9Ny/arcgis/rest/services/Parcelpoly_gdb/FeatureServer/0",
        "address_field": "",
        "address_city_field": "",
        "address_zip_field": "",
        "address_apn_field": "FOLIO",
        "apn_search_fields": ["FOLIO", "PID", "PARCEL"],
        "bbox_wgs84": (-80.88, 25.13, -80.11, 25.98),
    },
    "ny_statewide": {
        "state": "NY",
        "county": "*",
        "label_en": "[NY] New York State Public Tax Parcels (NYS GIS)",
        "label_zh": "[NY 纽约州] 全州官方公共税籍地块（NYS GIS）",
        "label_es": "[NY] Parcelas Fiscales Estatales de Nueva York (NYS GIS)",
        "label_fr": "[NY] Parcelles fiscales de l'État de New York (NYS GIS)",
        "short_name": "NY_Statewide",
        "layer_url": "https://services6.arcgis.com/EbVsqZ18sv1kVJ3k/arcgis/rest/services/NYS_Tax_Parcels_Public/FeatureServer/1",
        "wkid": 3857,
        "address_layer_url": "https://services6.arcgis.com/EbVsqZ18sv1kVJ3k/arcgis/rest/services/NYS_Tax_Parcels_Public/FeatureServer/1",
        "address_field": "PARCEL_ADDR",
        "address_city_field": "MUNI_NAME",
        "address_zip_field": "LOC_ZIP",
        "address_apn_field": "PRINT_KEY",
        "apn_search_fields": ["PRINT_KEY", "SBL"],
        "bbox_wgs84": (-79.76, 40.50, -71.86, 45.02),
    },
    "co_statewide": {
        "state": "CO",
        "county": "*",
        "label_en": "[CO] Colorado Statewide Public Parcels (All 64 Counties)",
        "label_zh": "[CO 科罗拉多] 全州官方公共地块（覆盖全州 64 县）",
        "label_es": "[CO] Parcelas Públicas Estatales de Colorado (64 condados)",
        "label_fr": "[CO] Parcelles publiques de l'État du Colorado (64 comtés)",
        "short_name": "CO_Statewide",
        "layer_url": "https://gis.colorado.gov/public/rest/services/Address_and_Parcel/Colorado_Public_Parcels/FeatureServer/0",
        "wkid": 4326,
        "address_layer_url": "https://gis.colorado.gov/public/rest/services/Address_and_Parcel/Colorado_Public_Parcels/FeatureServer/0",
        "address_field": "situsAdd",
        "address_city_field": "sitAddCty",
        "address_zip_field": "sitAddZip",
        "address_apn_field": "parcel_id",
        "apn_search_fields": ["parcel_id", "account"],
        "bbox_wgs84": (-109.06, 36.99, -102.04, 41.00),
    },
    "ut_statewide": {
        "state": "UT",
        "county": "*",
        "label_en": "[UT] Utah Statewide Parcels (UGRC — All 29 Counties)",
        "label_zh": "[UT 犹他州] 全州官方地块（UGRC 覆盖全州 29 县）",
        "label_es": "[UT] Parcelas Estatales de Utah (29 condados)",
        "label_fr": "[UT] Parcelles de l'État de l'Utah (29 comtés)",
        "short_name": "UT_Statewide",
        "layer_url": "https://services1.arcgis.com/99lidPhWCzftIe9K/ArcGIS/rest/services/UtahStatewideParcels/FeatureServer/0",
        "wkid": 3857,
        "address_layer_url": "https://services1.arcgis.com/99lidPhWCzftIe9K/ArcGIS/rest/services/UtahStatewideParcels/FeatureServer/0",
        "address_field": "PARCEL_ADD",
        "address_city_field": "PARCEL_CITY",
        "address_zip_field": "PARCEL_ZIP",
        "address_apn_field": "PARCEL_ID",
        "apn_search_fields": ["PARCEL_ID"],
        "bbox_wgs84": (-114.05, 36.99, -109.04, 42.00),
    },
    "ut_salt_lake": {
        "state": "UT",
        "county": "salt_lake",
        "label_en": "[UT] Salt Lake County (Salt Lake City / West Valley / Sandy)",
        "label_zh": "[UT 犹他] Salt Lake County（盐湖城都会区）",
        "label_es": "[UT] Condado de Salt Lake (Salt Lake City)",
        "label_fr": "[UT] Comté de Salt Lake (Salt Lake City)",
        "short_name": "UT_SaltLake",
        "layer_url": "https://services1.arcgis.com/99lidPhWCzftIe9K/ArcGIS/rest/services/Parcels_SaltLake/FeatureServer/0",
        "wkid": 3857,
        "address_layer_url": "https://services1.arcgis.com/99lidPhWCzftIe9K/ArcGIS/rest/services/Parcels_SaltLake/FeatureServer/0",
        "address_field": "PARCEL_ADD",
        "address_city_field": "PARCEL_CITY",
        "address_zip_field": "PARCEL_ZIP",
        "address_apn_field": "PARCEL_ID",
        "apn_search_fields": ["PARCEL_ID"],
        "bbox_wgs84": (-112.27, 40.41, -111.55, 40.92),
    },
    "ut_utah": {
        "state": "UT",
        "county": "utah",
        "label_en": "[UT] Utah County (Provo / Orem / Lehi)",
        "label_zh": "[UT 犹他] Utah County（普罗沃/奥勒姆）",
        "label_es": "[UT] Condado de Utah (Provo / Orem)",
        "label_fr": "[UT] Comté d'Utah (Provo / Orem)",
        "short_name": "UT_UtahCounty",
        "layer_url": "https://services1.arcgis.com/99lidPhWCzftIe9K/arcgis/rest/services/Parcels_Utah/FeatureServer/0",
        "wkid": 3857,
        "address_layer_url": "https://services1.arcgis.com/99lidPhWCzftIe9K/arcgis/rest/services/Parcels_Utah/FeatureServer/0",
        "address_field": "PARCEL_ADD",
        "address_city_field": "PARCEL_CITY",
        "address_zip_field": "PARCEL_ZIP",
        "address_apn_field": "PARCEL_ID",
        "apn_search_fields": ["PARCEL_ID"],
        "bbox_wgs84": (-112.22, 39.79, -110.86, 40.49),
    },
    "wa_statewide": {
        "state": "WA",
        "county": "*",
        "label_en": "[WA] Washington Statewide Parcels (All 39 Counties)",
        "label_zh": "[WA 华盛顿州] 全州公共地块（覆盖全州 39 县）",
        "label_es": "[WA] Parcelas Estatales de Washington (39 condados)",
        "label_fr": "[WA] Parcelles de l'État de Washington (39 comtés)",
        "short_name": "WA_Statewide",
        "layer_url": "https://services.arcgis.com/jsIt88o09Q0r1j8h/arcgis/rest/services/Current_Parcels/FeatureServer/0",
        "wkid": 2927,
        "address_layer_url": "https://services.arcgis.com/jsIt88o09Q0r1j8h/arcgis/rest/services/Current_Parcels/FeatureServer/0",
        "address_field": "SITUS_ADDRESS",
        "address_city_field": "SITUS_CITY_NM",
        "address_zip_field": "SITUS_ZIP_NR",
        "address_apn_field": "PARCEL_ID_NR",
        "apn_search_fields": ["PARCEL_ID_NR", "ORIG_PARCEL_ID"],
        "bbox_wgs84": (-124.85, 45.54, -116.91, 49.00),
    },
    "wi_statewide": {
        "state": "WI",
        "county": "*",
        "label_en": "[WI] Wisconsin Statewide Parcels (WI DOA — All 72 Counties)",
        "label_zh": "[WI 威斯康星] 全州公共地块（WI DOA 覆盖全州 72 县）",
        "label_es": "[WI] Parcelas Estatales de Wisconsin (72 condados)",
        "label_fr": "[WI] Parcelles de l'État du Wisconsin (72 comtés)",
        "short_name": "WI_Statewide",
        "layer_url": "https://services3.arcgis.com/n6uYoouQZW75n5WI/arcgis/rest/services/Wisconsin_Statewide_Parcels_DB/FeatureServer/0",
        "wkid": 3857,
        "address_layer_url": "https://services3.arcgis.com/n6uYoouQZW75n5WI/arcgis/rest/services/Wisconsin_Statewide_Parcels_DB/FeatureServer/0",
        "address_field": "SITEADRESS",
        "address_city_field": "PLACENAME",
        "address_zip_field": "ZIPCODE",
        "address_apn_field": "PARCELID",
        "apn_search_fields": ["PARCELID", "STATEID", "TAXPARCELID"],
        "bbox_wgs84": (-92.89, 42.49, -86.25, 47.08),
    },
    "nj_statewide": {
        "state": "NJ",
        "county": "*",
        "label_en": "[NJ] New Jersey Statewide Cadastral Parcels (All 21 Counties)",
        "label_zh": "[NJ 新泽西] 全州官方地籍地块（覆盖全州 21 县）",
        "label_es": "[NJ] Parcelas Catastrales Estatales de Nueva Jersey",
        "label_fr": "[NJ] Parcelles cadastrales du New Jersey",
        "short_name": "NJ_Statewide",
        "layer_url": "https://maps.nj.gov/arcgis/rest/services/Framework/Cadastral/MapServer/0",
        "wkid": 3424,
        "address_layer_url": "https://maps.nj.gov/arcgis/rest/services/Framework/Cadastral/MapServer/0",
        "address_field": "PROP_LOC",
        "address_city_field": "MUN_NAME",
        "address_zip_field": "",
        "address_apn_field": "PAMS_PIN",
        "apn_search_fields": ["PAMS_PIN"],
        "bbox_wgs84": (-75.56, 38.92, -73.89, 41.36),
    },
    "va_statewide": {
        "state": "VA",
        "county": "*",
        "label_en": "[VA] Virginia Statewide Parcels (VGIN)",
        "label_zh": "[VA 弗吉尼亚] 全州官方地块（VGIN）",
        "label_es": "[VA] Parcelas Estatales de Virginia (VGIN)",
        "label_fr": "[VA] Parcelles de l'État de Virginie (VGIN)",
        "short_name": "VA_Statewide",
        "layer_url": "https://vginmaps.vdem.virginia.gov/arcgis/rest/services/VA_Base_Layers/VA_Parcels/FeatureServer/0",
        "wkid": 3857,
        "address_layer_url": "https://vginmaps.vdem.virginia.gov/arcgis/rest/services/VA_Base_Layers/VA_Parcels/FeatureServer/0",
        "address_field": "",
        "address_city_field": "LOCALITY",
        "address_zip_field": "",
        "address_apn_field": "PARCELID",
        "apn_search_fields": ["PARCELID", "VGIN_QPID"],
        "bbox_wgs84": (-83.68, 36.54, -75.24, 39.47),
    },
    "in_statewide": {
        "state": "IN",
        "county": "*",
        "label_en": "[IN] Indiana Statewide Current Parcels (IndianaMap)",
        "label_zh": "[IN 印第安纳] 全州官方实时地块（IndianaMap）",
        "label_es": "[IN] Parcelas Estatales de Indiana (IndianaMap)",
        "label_fr": "[IN] Parcelles de l'État de l'Indiana (IndianaMap)",
        "short_name": "IN_Statewide",
        "layer_url": "https://gisdata.in.gov/server/rest/services/Hosted/Parcel_Boundaries_of_Indiana_Current/FeatureServer/0",
        "wkid": 4326,
        "address_layer_url": "https://gisdata.in.gov/server/rest/services/Hosted/Parcel_Boundaries_of_Indiana_Current/FeatureServer/0",
        "address_field": "prop_add",
        "address_city_field": "prop_city",
        "address_zip_field": "prop_zip",
        "address_apn_field": "parcel_id",
        "apn_search_fields": ["parcel_id", "state_parcel_id", "local_id"],
        "bbox_wgs84": (-88.10, 37.77, -84.78, 41.76),
    },
    "ma_statewide": {
        "state": "MA",
        "county": "*",
        "label_en": "[MA] Massachusetts Statewide Tax Parcels (MassGIS)",
        "label_zh": "[MA 马萨诸塞] 全州官方税籍地块（MassGIS）",
        "label_es": "[MA] Parcelas Fiscales de Massachusetts (MassGIS)",
        "label_fr": "[MA] Parcelles fiscales du Massachusetts (MassGIS)",
        "short_name": "MA_Statewide",
        "layer_url": "https://services1.arcgis.com/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Property_Tax_Parcels/FeatureServer/0",
        "wkid": 3857,
        "address_layer_url": "https://services1.arcgis.com/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Property_Tax_Parcels/FeatureServer/0",
        "address_field": "SITE_ADDR",
        "address_city_field": "CITY",
        "address_zip_field": "ZIP",
        "address_apn_field": "LOC_ID",
        "apn_search_fields": ["LOC_ID", "PROP_ID"],
        "bbox_wgs84": (-73.51, 41.24, -69.93, 42.89),
    },
    "ct_statewide": {
        "state": "CT",
        "county": "*",
        "label_en": "[CT] Connecticut Statewide CAMA & Parcels",
        "label_zh": "[CT 康涅狄格] 全州官方 CAMA 地块",
        "label_es": "[CT] Parcelas Estatales de Connecticut",
        "label_fr": "[CT] Parcelles de l'État du Connecticut",
        "short_name": "CT_Statewide",
        "layer_url": "https://services3.arcgis.com/3FL1kr7L4LvwA2Kb/arcgis/rest/services/Connecticut_CAMA_and_Parcel_Layer/FeatureServer/0",
        "wkid": 6434,
        "address_layer_url": "https://services3.arcgis.com/3FL1kr7L4LvwA2Kb/arcgis/rest/services/Connecticut_CAMA_and_Parcel_Layer/FeatureServer/0",
        "address_field": "Location",
        "address_city_field": "Property_City",
        "address_zip_field": "ZIP_CODE",
        "address_apn_field": "Parcel_ID",
        "apn_search_fields": ["Parcel_ID"],
        "bbox_wgs84": (-73.73, 40.98, -71.78, 42.05),
    },
    "mn_statewide": {
        "state": "MN",
        "county": "*",
        "label_en": "[MN] Minnesota Statewide Open Parcels (MnGeo)",
        "label_zh": "[MN 明尼苏达] 全州开放地块（MnGeo）",
        "label_es": "[MN] Parcelas Abiertas de Minnesota (MnGeo)",
        "label_fr": "[MN] Parcelles ouvertes du Minnesota (MnGeo)",
        "short_name": "MN_Statewide",
        "layer_url": "https://enterprise.gisdata.mn.gov/aghost/rest/services/us_mn_state_mngeo/plan_parcels_open/FeatureServer/0",
        "wkid": 26915,
        "address_layer_url": "https://enterprise.gisdata.mn.gov/aghost/rest/services/us_mn_state_mngeo/plan_parcels_open/FeatureServer/0",
        "address_field": "",
        "address_city_field": "ctu_name",
        "address_zip_field": "zip",
        "address_apn_field": "county_pin",
        "apn_search_fields": ["county_pin", "state_pin"],
        "bbox_wgs84": (-97.24, 43.50, -89.49, 49.38),
    },
    "ar_statewide": {
        "state": "AR",
        "county": "*",
        "label_en": "[AR] Arkansas Statewide Parcels (Arkansas GIS)",
        "label_zh": "[AR 阿肯色] 全州官方地块（Arkansas GIS）",
        "label_es": "[AR] Parcelas Estatales de Arkansas",
        "label_fr": "[AR] Parcelles de l'État de l'Arkansas",
        "short_name": "AR_Statewide",
        "layer_url": "https://gis.arkansas.gov/arcgis/rest/services/FEATURESERVICES/Planning_Cadastre/FeatureServer/6",
        "wkid": 26915,
        "address_layer_url": "https://gis.arkansas.gov/arcgis/rest/services/FEATURESERVICES/Planning_Cadastre/FeatureServer/6",
        "address_field": "adrlabel",
        "address_city_field": "adrcity",
        "address_zip_field": "adrzip5",
        "address_apn_field": "parcelid",
        "apn_search_fields": ["parcelid", "countyid"],
        "bbox_wgs84": (-94.62, 33.00, -89.64, 36.50),
    },
    "id_statewide": {
        "state": "ID",
        "county": "*",
        "label_en": "[ID] Idaho Statewide Public Parcels",
        "label_zh": "[ID 爱达荷] 全州官方公共地块",
        "label_es": "[ID] Parcelas Públicas Estatales de Idaho",
        "label_fr": "[ID] Parcelles publiques de l'Idaho",
        "short_name": "ID_Statewide",
        "layer_url": "https://services1.arcgis.com/CNPdEkvnGl65jCX8/arcgis/rest/services/Public_Idaho_Parcels_/FeatureServer/7",
        "wkid": 8826,
        "address_layer_url": "https://services1.arcgis.com/CNPdEkvnGl65jCX8/arcgis/rest/services/Public_Idaho_Parcels_/FeatureServer/7",
        "address_field": "SITE_ADD",
        "address_city_field": "SITE_CITY",
        "address_zip_field": "SITE_ZIP",
        "address_apn_field": "PARCEL_ID",
        "apn_search_fields": ["PARCEL_ID"],
        "bbox_wgs84": (-117.24, 41.99, -111.04, 49.00),
    },
    "de_statewide": {
        "state": "DE",
        "county": "*",
        "label_en": "[DE] Delaware Statewide Parcels (FirstMap)",
        "label_zh": "[DE 特拉华] 全州官方地块（FirstMap）",
        "label_es": "[DE] Parcelas Estatales de Delaware (FirstMap)",
        "label_fr": "[DE] Parcelles de l'État du Delaware (FirstMap)",
        "short_name": "DE_Statewide",
        "layer_url": "https://enterprise.firstmap.delaware.gov/arcgis/rest/services/PlanningCadastre/DE_StateParcels/FeatureServer/0",
        "wkid": 3857,
        "address_layer_url": "https://enterprise.firstmap.delaware.gov/arcgis/rest/services/PlanningCadastre/DE_StateParcels/FeatureServer/0",
        "address_field": "",
        "address_city_field": "COUNTY",
        "address_zip_field": "",
        "address_apn_field": "PIN",
        "apn_search_fields": ["PIN"],
        "bbox_wgs84": (-75.79, 38.45, -75.05, 39.84),
    },
}

# Prefer human-readable dashed parcel numbers when the source provides them.
APN_FIELD_CANDIDATES = [
    "APN_DASH", "PARLABEL", "APN", "APN_8", "APN_NO", "APN_NUM", "APN_NUMBER",
    "PARCEL_NUMBER", "parcel_number", "ParcelNumber", "PARCEL_NUM", "PARCELNUM",
    "PARCEL", "PARCELNO", "PARCEL_NO", "PARCEL_ID", "parcel_id", "Parcel_ID",
    "PARCEL_ID_NR", "PARCELID", "parcelid", "LOWPARCELID", "PARSED_ID", "PAMS_PIN",
    "PRINT_KEY", "SBL", "LOC_ID", "PROP_ID", "prop_id", "geo_id", "HCAD_NUM",
    "acct_num", "parno", "altparno", "county_pin", "state_pin",
    "STATEID", "state_parcel_id", "TAXPARCELID", "FOLIO", "LAPN", "PIN",
    "AIN", "ain", "ACCOUNT", "account", "ACCOUNT_NO", "ACCOUNTNO",
    "AccountNumber", "ASSESSOR_NO", "TAXPARCEL", "TAX_PARCEL", "PROPERTY_ID", "PROPERTYID",
]

ADDRESS_FIELD_CANDIDATES = [
    "PHYSICAL_ADDRESS", "PHY_ADDR1", "site_address", "SITE_ADDRESS", "SITE_ADDR",
    "SITEADDRESS", "SITE_ADD", "siteadd", "SITEADRESS", "ADDRESS_OL", "SITUS_ADD_DOR",
    "SitusFullAddress", "SitusAddress", "SITUS_ADDR", "situs_addr", "situs_address",
    "SITUS_ADDRESS", "situs_street", "situsAdd", "PARCEL_ADD", "PARCEL_ADDR",
    "PROP_LOC", "prop_add", "Location", "Location_1", "adrlabel", "PSTLADRESS",
    "SITUS", "PROP_ADDR", "PROPERTY_ADDRESS", "ADDRESS",
]

OWNER_FIELD_CANDIDATES = [
    "OWNER_NAME", "owner_name", "owner_name_1", "OWNER", "Owner", "OWN_NAME",
    "OWN_NAME1", "ownname", "OWNER1", "OWNERNAME", "ownername", "OWNERNME1",
    "TAX_NAME", "tax_name", "GRANTEE", "DEED_OWNER", "MAIL_NAME",
]

ACRES_FIELD_CANDIDATES = [
    "ACRES", "ACREAGE", "Acreage", "GISACRES", "gisacres", "GIS_ACRES",
    "LAND_ACRES", "Land_Acres", "ASSDACRES", "DEEDACRES", "ASR_ACRES",
    "tcad_acres", "acres_poly", "acres_deed", "POLYACRES", "CALC_ACRES",
    "ACRE", "gis_area", "legal_area",
]

SQFT_FIELD_CANDIDATES = [
    "SQ_FT", "SQFT", "LOT_SQFT", "LAND_SQFT", "AREA_SQFT", "USABLE_SQ_",
    "TOTAL_LVG_", "BLDG_SQFT", "STATEDAREA", "StatedArea", "SHAPE_AREA",
]

VALUE_FIELD_CANDIDATES = [
    "FULL_MARKET_VAL", "mkt_value", "ESTFMKVALUE", "TOTAL_VAL", "VAL_TOTAL",
    "ASR_TOTAL", "CNTASSDVALUE", "totalvalue", "assessvalue", "TOTAL_AV",
    "parval", "sale_value", "JV_HIST_CO", "LAND_VAL", "LND_VAL", "LNDVALUE",
    "landval", "land_value",
]

ZONING_FIELD_CANDIDATES = [
    "ZONING", "Zone", "ZONE", "ASR_ZONE", "NUCLEUS_ZO", "ZONE_CODE",
    "USE_DESC", "UseDescription", "USEDSCRP", "parusedesc", "State_Use_Description",
    "PROP_CLASS", "PROPCLASS", "ASR_LANDUS", "LAND_USE", "LANDUSE",
    "parceltype", "dlgf_prop_class_code",
]

LEGAL_FIELD_CANDIDATES = [
    "LEGLDESC", "legal_desc", "legdecfull", "LGL_DESCR", "parcellgl",
    "PRPRTYDSCRP", "LEGAL", "LEGAL_DESC", "SUBNAME", "SUBDIVISION",
    "subdivision", "plat_name",
]

URL_FIELD_CANDIDATES = [
    "ASSESSOR_URL", "assessor_url", "PARCEL_URL", "parcel_url",
    "PROPERTY_URL", "property_url", "TAX_URL", "tax_url",
    "REPORT_URL", "report_url", "PRC_URL", "prc_url",
    "ASSESSOR_LINK", "assessor_link", "PARCEL_LINK", "parcel_link",
    "DETAIL_URL", "detail_url", "WEB_URL", "web_url", "WEBPAGE",
    "WEBSITE", "website", "HYPERLINK", "hyperlink", "LINK", "link",
    "URL", "url", "MAP_URL", "map_url", "GIS_URL", "gis_url",
    "CARD_URL", "card_url", "INFO_URL", "info_url",
]

_IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".tif", ".tiff")

# Verified official County Assessor / Statewide GIS Parcel Viewer portals for built-in sources.
ASSESSOR_PORTALS = {
    "maricopa": {
        "url": "https://mcassessor.maricopa.gov/",
        "apn_url": "https://mcassessor.maricopa.gov/mcs/?q={apn}",
    },
    "pima": {"url": "https://www.asr.pima.gov/"},
    "pinal": {"url": "https://www.pinal.gov/458/Assessor"},
    "yavapai": {"url": "https://gis.yavapaiaz.gov/v4/"},
    "coconino": {"url": "https://www.coconino.az.gov/117/Assessor"},
    "yuma": {"url": "https://www.yumacountyaz.gov/government/assessor"},
    "cochise": {"url": "https://www.cochise.az.gov/"},
    "navajo": {"url": "https://www.navajocountyaz.gov/Departments/Assessor"},
    "santa_cruz": {"url": "https://www.santacruzcountyaz.gov/145/Assessor"},
    "gila": {"url": "https://www.gilacountyaz.gov/government/assessor/index.php"},
    "apache": {"url": "https://www.apachecountyaz.gov/Assessor"},
    "ca_los_angeles": {"url": "https://portal.assessor.lacounty.gov/"},
    "ca_san_diego": {"url": "https://www.sdarcc.gov/"},
    "ca_riverside": {"url": "https://www.rivcoacr.org/"},
    "ca_san_bernardino": {"url": "https://arc.sbcounty.gov/"},
    "tx_harris": {"url": "https://hcad.org/"},
    "tx_dallas": {"url": "https://www.dallascad.org/"},
    "tx_travis": {"url": "https://traviscad.org/"},
    "nc_statewide": {"url": "https://www.nconemap.gov/"},
    "fl_statewide": {"url": "https://www.floridagio.gov/"},
    "fl_miami_dade": {"url": "https://www.miamidade.gov/Apps/PA/propertysearch/"},
    "ny_statewide": {"url": "https://gis.ny.gov/parcels"},
    "co_statewide": {"url": "https://gis.colorado.gov/Viewer/"},
    "ut_statewide": {"url": "https://gis.utah.gov/products/sgid/cadastre/parcels/"},
    "ut_salt_lake": {"url": "https://www.saltlakecounty.gov/assessor/"},
    "ut_utah": {"url": "https://www.utahcounty.gov/LandRecords/Index.asp"},
    "wa_statewide": {"url": "https://geo.wa.gov/"},
    "wi_statewide": {"url": "https://www.sco.wisc.edu/parcels/data/"},
    "nj_statewide": {"url": "https://njgin.nj.gov/"},
    "va_statewide": {"url": "https://vgin.vdem.virginia.gov/"},
    "in_statewide": {"url": "https://www.indianamap.org/"},
    "ma_statewide": {"url": "https://www.mass.gov/info-details/massgis-data-property-tax-parcels"},
    "ct_statewide": {"url": "https://geodata.ct.gov/"},
    "mn_statewide": {"url": "https://gis.data.mn.gov/"},
    "ar_statewide": {"url": "https://geodata.gis.arkansas.gov/"},
    "id_statewide": {"url": "https://gis.idaho.gov/"},
    "de_statewide": {"url": "https://firstmap.delaware.gov/"},
}

for _src_key, _portal in ASSESSOR_PORTALS.items():
    if _src_key in ONLINE_SOURCES:
        ONLINE_SOURCES[_src_key]["assessor_url"] = _portal.get("url", "")
        if _portal.get("apn_url"):
            ONLINE_SOURCES[_src_key]["assessor_apn_url"] = _portal["apn_url"]


def sanitize_http_url(raw_url):
    """Validate and return a safe http/https URL string, or empty string if invalid/unsafe."""
    text = str(raw_url or "").strip()
    if not text or any(ch.isspace() for ch in text):
        return ""
    parsed = urlparse(text)
    if parsed.scheme.lower() not in ("http", "https"):
        return ""
    if not parsed.netloc or "." not in parsed.netloc:
        return ""
    return text


def _match_builtin_portal(source_cfg):
    if not isinstance(source_cfg, dict):
        return {}
    if source_cfg.get("assessor_apn_url") or source_cfg.get("assessor_url"):
        return {
            "url": source_cfg.get("assessor_url", ""),
            "apn_url": source_cfg.get("assessor_apn_url", ""),
        }
    short_name = str(source_cfg.get("short_name") or "").strip().lower()
    layer_url = str(source_cfg.get("layer_url") or "").strip().rstrip("/").lower()
    for key, src in ONLINE_SOURCES.items():
        if short_name and str(src.get("short_name") or "").strip().lower() == short_name:
            return ASSESSOR_PORTALS.get(key, {})
        if layer_url and str(src.get("layer_url") or "").strip().rstrip("/").lower() == layer_url:
            return ASSESSOR_PORTALS.get(key, {})
    return {}


def resolve_official_parcel_url(feature, source_cfg=None, apn_hint=""):
    """Resolve an official Assessor/Parcel Viewer URL with strict 3-tier fallback.

    Tier 1: Valid http/https URL stored directly in the parcel feature's official attributes.
    Tier 2: Verified built-in County Assessor direct APN URL template or official GIS/Assessor portal.
    Tier 3: Empty string when no verified official URL is available.

    Returns (url, kind) where kind is 'attribute', 'assessor_direct', 'portal', or ''.
    """
    props = (feature or {}).get("properties") or {}
    lower_map = {str(k).lower(): v for k, v in props.items()}

    # Tier 1a: Explicit known URL fields
    for field in URL_FIELD_CANDIDATES:
        val = props.get(field)
        if val is None:
            val = lower_map.get(field.lower())
        safe = sanitize_http_url(val)
        if safe and not safe.lower().split("?", 1)[0].endswith(_IMAGE_EXTS):
            return safe, "attribute"

    # Tier 1b: Any attribute mentioning url/link/web containing an http(s) non-image link
    for k, v in props.items():
        kl = str(k).lower()
        if any(tok in kl for tok in ("url", "link", "web", "assessor", "tax", "parcel")):
            safe = sanitize_http_url(v)
            if safe and not safe.lower().split("?", 1)[0].endswith(_IMAGE_EXTS):
                return safe, "attribute"

    # Tier 2: Built-in official Assessor direct APN link or official county/state portal
    portal = _match_builtin_portal(source_cfg)
    if portal:
        apn_val = str(apn_hint or "").strip()
        if not apn_val:
            apn_fields = []
            if isinstance(source_cfg, dict) and source_cfg.get("address_apn_field"):
                apn_fields.append(source_cfg["address_apn_field"])
            apn_fields.extend(APN_FIELD_CANDIDATES)
            for af in apn_fields:
                v = props.get(af)
                if v is None:
                    v = lower_map.get(str(af).lower())
                if v is not None and str(v).strip():
                    apn_val = str(v).strip()
                    break

        apn_tpl = portal.get("apn_url", "")
        if apn_tpl and apn_val:
            candidate = apn_tpl.format(apn=quote(apn_val, safe="-"))
            safe = sanitize_http_url(candidate)
            if safe:
                return safe, "assessor_direct"

        safe = sanitize_http_url(portal.get("url", ""))
        if safe:
            return safe, "portal"

    # Tier 3: No verified official URL available
    return "", ""
