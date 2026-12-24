# <img src="icon.png" width="38" height="38" align="absmiddle" alt="US Parcel / APN Data Manager Logo" /> US Parcel / APN Data Manager for QGIS (`v0.9.4`)

[![QGIS Plugin](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fplugins.qgis.org%2Fplugins%2Fparcel_apn_manager%2Fjson&query=%24.latest_version&label=QGIS%20Plugin&color=589632&logo=qgis&logoColor=white)](https://plugins.qgis.org/plugins/parcel_apn_manager/)
[![QGIS Downloads](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fplugins.qgis.org%2Fplugins%2Fparcel_apn_manager%2Fjson&query=%24.downloads&label=QGIS%20Downloads&color=589632&logo=qgis&logoColor=white)](https://plugins.qgis.org/plugins/parcel_apn_manager/)
[![CI](https://github.com/s3457173417-stack/us-parcel-apn-manager/actions/workflows/ci.yml/badge.svg)](https://github.com/s3457173417-stack/us-parcel-apn-manager/actions/workflows/ci.yml)
[![QGIS 3.22 - 4.99](https://img.shields.io/badge/QGIS-3.22%20--%204.99-589632)](https://plugins.qgis.org/plugins/parcel_apn_manager/)
[![License: GPL v2](https://img.shields.io/badge/License-GPL_v2-blue.svg)](LICENSE)
[![Ko-fi](https://img.shields.io/badge/Ko--fi-Buy%20Me%20a%20Coffee%20☕-FF5E5B?logo=ko-fi&logoColor=white)](https://ko-fi.com/susnzhe)

Nationwide US (**All 50 States**) Parcel & APN Data Manager for QGIS — featuring **37 live-verified official built-in ArcGIS services (16 statewide + 21 major counties, >50M US parcels)** plus spatially verified 50-state county discovery, custom URL bookmarks, live `QgsRubberBand` map polygon preview, continuous multi-parcel map picking, batch APN list lookup, Assessor property summary card, **one-click Official Assessor / Parcel Viewer webpage link**, CSV export, HTTP POST pagination with Esri JSON fallback & cancel, local `SHP/GPKG/GeoJSON/ZIP` scanning, `GPKG/SHP/DXF/GeoJSON` export, one-click satellite basemap, and an **11-language UI** (`English` default, `简体中文`, `繁體中文`, `Español`, `Français`, `Deutsch`, `Português`, `日本語`, `한국어`, `Italiano`, `Русский`).

> ☕ **Support / 赞赏支持**: If this plugin saved you time on your GIS, land development, or surveying projects, feel free to [Buy Me a Coffee on Ko-fi (https://ko-fi.com/susnzhe)](https://ko-fi.com/susnzhe)!
>
> 💬 **Feedback & Feature Requests / 欢迎大家反馈**: Need a specific US state/county parcel service added, found a bug, or have feature ideas? Everyone is warmly welcome to share feedback in [**GitHub Discussions**](https://github.com/s3457173417-stack/us-parcel-apn-manager/discussions) or open a [**GitHub Issue**](https://github.com/s3457173417-stack/us-parcel-apn-manager/issues) — 非常欢迎大家在讨论区留言交流、反馈使用问题或提出希望新增的州/县数据源建议！

## Installation

1. **Official QGIS Plugin Repository (Recommended)**:
   - Open QGIS → **Plugins → Manage and Install Plugins** → search **`US Parcel / APN Data Manager`** → click **Install Plugin**.
   - Official page: https://plugins.qgis.org/plugins/parcel_apn_manager/
2. **Manual Install from GitHub Releases**:
   - Download the latest plugin `.zip` from [GitHub Releases](https://github.com/s3457173417-stack/us-parcel-apn-manager/releases) (or clone this repository into your QGIS `python/plugins/parcel_apn_manager` folder).
   - In QGIS, open **Plugins → Manage and Install Plugins → Install from ZIP**, or enable **US Parcel / APN Data Manager** in the Installed tab.

---

## v0.9.4 — QGIS 4.x / PyQt6 Compatibility Fix
- **Fixed QGIS 4.x / PyQt6 Network Error Bug ([#2](https://github.com/s3457173417-stack/us-parcel-apn-manager/issues/2))**: Replaced truthiness check `if reply.error():` with explicit `reply.error() != QNetworkReply.NetworkError.NoError` (in PyQt6, strict `Enum` members like `NoError` are always truthy, which previously caused `"Network error: Unknown error"` on all online queries and batch APN lookups in QGIS 4.x).
- **Full QGIS 4.x / PyQt6 API Hardening**: Migrated `QgsWkbTypes.GeometryType.PolygonGeometry` → `Qgis.GeometryType.Polygon`, guarded `Qgis.LabelPlacement.Horizontal` lazily (without eager legacy fallback evaluation), moved `QAction` import to `QtGui`-first with `QtWidgets` fallback, added synchronous-reply guard + native transfer timeout, and surfaced clear warnings when all batch APN lookups fail.

## v0.9.3 — Real-Desktop Stress-Test Hardening
- Ensured the `Assessor ↗` button state, cached URL, property summary card, and map highlight always reset cleanly on zero-match address/batch searches and empty map clicks.
- Tightened Russian continuous-pick checkbox label so all 11 languages pass real QGIS 3.44 Desktop testing with zero clipping.

## v0.9.2 — 11-Language International UI
- Expanded UI localization to **11 languages** (`English` default, `简体中文`, `繁體中文`, `Español`, `Français`, `Deutsch`, `Português`, `日本語`, `한국어`, `Italiano`, `Русский`) via a clean dedicated `i18n.py` module, audited across all 11 languages in QGIS 3.44.10 LTR with zero text leaks or clipped controls.

## v0.9.1 — Windows Zero-Temp Export (`/vsimem/`) & UI Polish
- Fixed Windows `[WinError 32]` file-lock warnings and leftover temporary `.geojson` files when exporting parcels to GeoPackage, Shapefile, or DXF by staging intermediate GeoJSON directly in GDAL's in-memory `/vsimem/` filesystem.
- Fixed Qt `QGroupBox` single-`&` mnemonic underlines (`Output Folder & Format`), shortened Section 2 title so it never clips at 420px dock width, and cleanly formatted numeric square footage / acreage / valuation in the Property Summary card.

## v0.9.0 — Official Assessor / Viewer Web Link, QGIS 4 Metadata & Search Tags
- Added **Assessor ↗ (`Open Official Assessor / Parcel Viewer`)** button next to Copy APN using strictly validated `http`/`https` browser links (zero scraping) with 3-tier resolution:
  1. Direct official URL attribute embedded in the parcel feature (`ASSESSOR_URL`, `PARCEL_URL`, `TAX_URL`, etc.);
  2. Verified official County Assessor / Statewide GIS Parcel Viewer URL across all **37 built-in sources** (including direct APN deep-linking where supported);
  3. Clean disabled state with clear tooltip when a dynamic county layer provides no official portal URL.
- Completed 4-language (`EN` / `ZH` / `ES` / `FR`) translations for multi-select parcel actions and tooltips.
- Updated `metadata.txt` for QGIS 4 readiness (`qgisMaximumVersion=4.99`, removed deprecated `supportsQt6`) and added high-visibility QGIS Hub search tags (`us-parcels`, `parcel-data`).

## v0.8.2 — Pure-Language Localization & Toolbar Tooltip Polish
- Removed hardcoded mixed English/Chinese toolbar tooltip, local scanner status labels, and network/CRS error messages so `English`, `Español`, and `Français` modes contain zero stray Chinese text.
- Added full 4-language dynamic localization for local scanner statuses and CRS labels (including live refresh when switching languages).

## v0.8.1 — 37 Live-Verified US Sources (LA 2.43M, NC Statewide 5.94M, TX Houston/Dallas/Austin)
- Upgraded **Los Angeles County (`CA`)** to the official LA County Assessor service (**2.43M parcels** with `SitusAddress`, `SitusCity`, `SitusZIP`, `APN`, `AIN`).
- Added **North Carolina Statewide (`NC OneMap` — 5.94M parcels, all 100 counties)**.
- Replaced non-queryable Texas TNRIS MapServer with 3 live-verified queryable official Texas metro appraisal services: **Harris County / Houston (1.55M)**, **Dallas County (845K)**, and **Travis County / Austin (390K)**.
- All 37 built-in sources verified end-to-end with real PyQGIS 3.44.10 live `POST /query` checks.

## v0.8.0 — 16 Official Statewide US Sources, Map Preview, Batch APNs, DXF/SHP/CSV Export & Major Fixes
- **Expanded to 34 Verified Built-in US Sources (16 Statewide + 18 Counties)**:
  - Fixed broken **Wisconsin (`WI`)** statewide URL (`Wisconsin_Statewide_Parcels_DB`, all 72 counties) and fixed **San Diego (`CA`)** address lookup (switched from mailing `OWN_ADDR1` to situs geocoding + `SITUS_COMM`/`SITUS_ZIP`).
  - Added **12 new live-verified official statewide ArcGIS services**: **Texas (`TX`, TNRIS StratMap 254 counties)**, **Florida (`FL`, 67 counties)**, **New York (`NY`, NYS Tax Parcels)**, **Utah (`UT`, 29 counties)**, **Virginia (`VA`, VGIN)**, **Indiana (`IN`)**, **Massachusetts (`MA`, MassGIS)**, **Connecticut (`CT`)**, **Minnesota (`MN`)**, **Arkansas (`AR`)**, **Idaho (`ID`)**, and **Delaware (`DE`)**.
- **Live Map Polygon Preview (`QgsRubberBand`) Before Export**:
  - Clicking any result row highlights its parcel polygon directly on the QGIS canvas before downloading.
- **Multi-Select Export, Continuous Map Picking & Batch APN List**:
  - Ctrl/Shift multi-select to merge multiple matched parcels into one file; optional **Continuous Pick** mode (click multiple lots, right-click to finish); **Batch APNs** dialog to paste a list of APNs/Folios/PINs and fetch all at once.
- **Assessor Property Summary Card & CSV Export**:
  - Automatically displays Owner, Acreage/SqFt, Zoning/Land Use, Valuation, and Legal Description for the selected parcel, plus one-click **Export CSV**.
- **Custom ArcGIS URL Bookmarks & Multi-Format Export (`GPKG` / `SHP` / `DXF` / `GeoJSON`)**:
  - Save & reuse custom county ArcGIS URLs directly from the Source dropdown, and export parcels to **GeoPackage**, **Shapefile**, **AutoCAD DXF** (Civil 3D ready), or **GeoJSON**.
- **Reliability & Bug Fixes**:
  - Switched paged extent & APN queries to **HTTP POST** (eliminates `HTTP 414 URI Too Long` on large extents), added automatic **Esri JSON (`f=json`) fallback** for older county servers, and added a **Cancel** button.
  - Spatially verifies dynamically discovered ArcGIS Online county layers at `(lon, lat)` and reports clearly when no public county service exists (no longer silently falls back to Maricopa, AZ).
  - Expanded APN detection to 12–18 digit Folios/PINs and slashed/multi-segment parcel IDs nationwide, added `.gpkg`/`.geojson` support to the local scanner, added Enter-key + partial match fallback to bottom APN search, added right-click cancel & `unload()` map-tool/overlay cleanup, and replaced blocking success dialogs with non-blocking QGIS message bar toasts.

## v0.7.0 — Map Point Parcel Picker, Project Output Auto-Sync & Satellite Basemap
- **① Pick Parcel on Map (`btn_pick_map_parcel`)**:
  - Click directly on any building or lot on the QGIS map canvas to query and retrieve the exact parcel polygon at that point (supports all 50 US states via `auto_us`).
- **Auto-Set Output Folder to Project Folder (`chk_sync_project_output`)**:
  - When selecting a project folder via `Use Project Folder Name`, automatically syncs the Output Folder (`output_dir`) to that project folder so downloaded `.gpkg` parcels are saved directly inside the active project directory.
- **One-Click Satellite Basemap (`btn_basemap`)**:
  - Adds `Esri World Imagery (Satellite)` at the bottom of the QGIS layer tree with one click.
- **One-Click Copy APN / Address (`btn_copy_apn`) & WaitCursor Feedback**:
  - Copies `APN | Address | City | ZIP` of the selected parcel to the clipboard, and shows a busy cursor (`Qt.WaitCursor`) during online queries.

## v0.6.0 — Nationwide US (All 50 States) Coverage & 4-Language UI (English Default)
- **4-Language UI (`English` primary default, `简体中文`, `Español`, `Français`)**:
  - Replaced the 2-language toggle button with a 4-language dropdown (`lang_combo`), defaulting to **English (`en`)**.
- **Nationwide US Coverage (`auto_us` — All 50 States)**:
  - **Built-in Official Statewide & Metro Parcel Services**:
    - **Colorado (`CO`)**: Statewide Public Parcels (All 64 Counties)
    - **Washington (`WA`)**: Statewide Current Parcels (All 39 Counties)
    - **Wisconsin (`WI`)**: Statewide Parcels (All 72 Counties)
    - **New Jersey (`NJ`)**: Statewide Cadastral Parcels (All 21 Counties)
    - **California (`CA`)**: Los Angeles, San Diego, Riverside, San Bernardino Counties
    - **Utah (`UT`)**: Salt Lake County, Utah County
    - **Florida (`FL`)**: Miami-Dade County
    - **Arizona (`AZ`)**: 11 Counties (Maricopa, Pima, Pinal, Yavapai, Coconino, Yuma, Cochise, Navajo, Santa Cruz, Gila, Apache)
  - **Dynamic 50-State US County Auto-Discovery (`discover_us_parcel_service`)**:
    - For any other US county across all 50 states, automatically reverse-geocodes the map center or geocodes the target US address, queries ArcGIS Online for the county's public Polygon Parcel `FeatureServer`/`MapServer`, inspects its `EPSG`, `APN field`, and `Address field`, and connects automatically.

## v0.5.0 — Arizona 11-County Expansion & US ArcGIS Auto-Inspector
- **内置亚利桑那州 11 个主要县官方 Parcel 服务**：
  - `Maricopa County`（Phoenix / Scottsdale / Mesa / Tempe / Chandler / Gilbert / Glendale）
  - `Pinal County`（Casa Grande / Maricopa / Apache Junction / Coolidge / Florence）
  - `Pima County`（Tucson / Marana / Oro Valley / Sahuarita）
  - `Yavapai County`（Prescott / Sedona / Cottonwood / Camp Verde）
  - `Coconino County`（Flagstaff / Page / Williams）
  - `Yuma County`（Yuma / Somerton / San Luis）
  - `Cochise County`（Sierra Vista / Bisbee / Benson / Douglas）
  - `Navajo County`（Show Low / Winslow / Holbrook / Pinetop-Lakeside）
  - `Santa Cruz County`（Nogales / Rio Rico）
  - `Gila County`（Payson / Globe）
  - `Apache County`（St. Johns / Springerville / Eagar）
- **自动识别当前所在县（亚利桑那州）**：默认开启 `auto_az`，按当前地图中心或输入地址自动匹配所属县并切换对应官方 ArcGIS 服务与坐标系。
- **在线搜索框三合一（地址 / 项目文件夹名 / APN 直接查询）**：
  - 支持直接输入带横杠或纯数字 APN（如 `219-47-413`、`21947413`）在线检索并下载单个地块。
  - 当目标县图层不含地址字段或 SQL 模糊匹配未命中时，自动调用 ArcGIS World Geocoder 对美国地址进行地理编码，并通过空间点落面（`esriSpatialRelIntersects`）精准提取对应地块。
- **全美自定义 ArcGIS 图层一键探测**：新增“自动探测图层（Detect Layer）”按钮，自动读取任意美国县市 ArcGIS FeatureServer/MapServer 图层元数据（`?f=json`），自动识别 `EPSG`、`APN 字段` 与 `地址字段`。

## v0.4.2
- 修复在 QGIS 图层树手动移除地块图层后，插件仍持有已销毁 C++ 图层引用导致 `RuntimeError` 报错的问题（改为基于图层 ID 安全解析）。
- 修复在 Windows 下将临时 `.geojson` 转存为 `.gpkg` 后，因未先释放 `temp_layer` 句柄导致临时 `.geojson` 无法删除残留的问题。
- 面板增加纵向滚动条（`QScrollArea`），并将停靠面板最小宽度从 `520px` 优化为 `420px`，提升与右侧其他插件共存及小屏幕下的显示体验。
- 标签位置枚举兼容新版 QGIS `Qgis.LabelPlacement.Horizontal`。

## v0.4.1
- 默认以 QGIS 右侧 Dock Widget 停靠面板打开。
- 支持左右吸附、拖出悬浮、关闭后重新显示。
- 保留 v0.4.0 的地址→APN→单地块下载等功能。

# Parcel / APN Data Manager v0.4.0

QGIS Parcel/APN data manager with local-first loading, current-extent online download, live APN labels, CRS compatibility checks, and address-to-APN lookup.

## v0.4.0 — Address → APN → Parcel Download

- Added **Find APN / Parcel by Address** to the Online Parcel tab.
- Accepts ordinary addresses such as `42450 N 109th Pl`.
- Accepts underscore project-folder names such as `2606215_42450_N_109th_Pl`.
- Accepts a pasted folder path or lets the user choose a project folder directly.
- Automatically removes a leading long project/job number.
- Also handles descriptive project prefixes when a street number appears later, e.g. `2608265_McKeever_Residence_(4700_E_Chaparral_Rd)` → `4700 E CHAPARRAL RD`.
- Searches the official Maricopa County Assessor Parcel query layer by `PHYSICAL_ADDRESS`.
- Displays matching **APN, Property Address, City, ZIP** in a result table.
- Downloads only the selected parcel to GeoPackage and loads it into QGIS.
- Address download intentionally zooms to the matched parcel because this is an explicit target search.
- `APN_DASH` is now preferred for labels when available, so labels can display values such as `219-47-413` instead of undashed IDs.

## Existing behavior retained

- 中文 / English one-click UI switch.
- Local SHP/ZIP Parcel scanning.
- Current-map-extent online Parcel download.
- Orange semi-transparent Parcel fill with dark outlines.
- Live APN label show/hide toggle.
- Current work extent is preserved for normal extent downloads.
- CRS transformation compatibility checks and missing PROJ grid guidance.
