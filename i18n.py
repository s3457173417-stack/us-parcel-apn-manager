# -*- coding: utf-8 -*-
"""11-language localization tables for US Parcel / APN Data Manager (LTR languages, English default)."""

LANGUAGES = [
    ("English", "en"),
    ("简体中文", "zh"),
    ("繁體中文", "zh_TW"),
    ("Español", "es"),
    ("Français", "fr"),
    ("Deutsch", "de"),
    ("Português", "pt"),
    ("日本語", "ja"),
    ("한국어", "ko"),
    ("Italiano", "it"),
    ("Русский", "ru"),
]

SUPPORTED_LANG_CODES = [code for _, code in LANGUAGES]
SUPPORTED_LANG_SET = set(SUPPORTED_LANG_CODES)

# Map canonical English UI string -> per-language translations (zh_TW, es, fr, de, pt, ja, ko, it, ru).
TRANSLATIONS = {
    "Nationwide US Parcel/APN Manager (16 official statewide + 21 major county services + 50-state discovery). Live map preview, continuous pick, batch APNs & GPKG/SHP/DXF export.": {
        "zh_TW": "全美通用 Parcel/APN 地塊管理器（內建 16 個全州官方源 + 21 個核心縣源，覆蓋全美 50 州）。支援點擊高亮預覽、連續取地塊、批次 APN 匯出及 GPKG/SHP/DXF。",
        "es": "Gestor Nacional de Parcelas/APN de EE. UU. (16 fuentes estatales + 21 condales + 50 estados). Vista previa en mapa, selección continua, lotes APN y exportación GPKG/SHP/DXF.",
        "fr": "Gestionnaire national de parcelles/APN US (16 sources d'État + 21 comtés + 50 États). Aperçu carte, clic continu, lot APN et export GPKG/SHP/DXF.",
        "de": "US-weiter Flurstück-/APN-Manager (16 Bundesstaaten + 21 Bezirke + 50-Staaten-Suche). Live-Kartenvorschau, Mehrfachauswahl, Stapel-APN & GPKG/SHP/DXF-Export.",
        "pt": "Gerenciador Nacional de Lotes/APN dos EUA (16 fontes estaduais + 21 condados + 50 estados). Prévia no mapa, seleção contínua, lote APN e exportação GPKG/SHP/DXF.",
        "ja": "全米対応 Parcel/APN 管理ツール（16 州公式 + 21 主要郡 + 全 50 州自動探索）。地図プレビュー、連続選択、APN 一括検索、GPKG/SHP/DXF 出力対応。",
        "ko": "미국 전역 필지/APN 관리자(16개 주 공식 + 21개 주요 카운티 + 50개 주 자동 탐색). 실시간 지도 미리보기, 연속 선택, 일괄 APN 조회 및 GPKG/SHP/DXF 내보내기.",
        "it": "Gestore Nazionale Particelle/APN USA (16 fonti statali + 21 contee + 50 stati). Anteprima mappa, selezione continua, lotti APN ed export GPKG/SHP/DXF.",
        "ru": "Менеджер участков/APN США (16 штатов + 21 округ + поиск по 50 штатам). Превью на карте, серийный выбор, пакетный APN и экспорт GPKG/SHP/DXF.",
    },
    "Satellite Basemap": {
        "zh_TW": "衛星底圖", "es": "Mapa Base", "fr": "Fond Carte", "de": "Satellit",
        "pt": "Satélite", "ja": "衛星地図", "ko": "위성지도", "it": "Satellite", "ru": "Спутник",
    },
    "Add Esri World Imagery satellite basemap at the bottom of the layer tree": {
        "zh_TW": "一鍵載入 Esri 全球高清衛星影像底圖（置於圖層樹最底層）",
        "es": "Añadir mapa base satelital Esri World Imagery al fondo del árbol de capas",
        "fr": "Ajouter le fond satellite Esri World Imagery tout en bas de l'arbre des couches",
        "de": "Esri World Imagery Satelliten-Basiskarte ganz unten im Ebenenbaum hinzufügen",
        "pt": "Adicionar mapa base de satélite Esri World Imagery na base da árvore de camadas",
        "ja": "Esri World Imagery 衛星背景地図をレイヤツリーの最下層に追加",
        "ko": "레이어 트리 맨 아래에 Esri World Imagery 위성 배경지도 추가",
        "it": "Aggiungi mappa satellitare Esri World Imagery in fondo all'albero dei livelli",
        "ru": "Добавить спутниковую подложку Esri World Imagery в низ списка слоёв",
    },
    "☕ Support": {
        "zh_TW": "☕ 贊助", "es": "☕ Apoyar", "fr": "☕ Soutenir", "de": "☕ Support",
        "pt": "☕ Apoiar", "ja": "☕ 支援", "ko": "☕ 후원", "it": "☕ Supporta", "ru": "☕ Помочь",
    },
    "Support open-source development on Ko-fi: https://ko-fi.com/susnzhe": {
        "zh_TW": "如果本外掛對您的專案有幫助，歡迎在 Ko-fi 請作者喝杯咖啡：https://ko-fi.com/susnzhe",
        "es": "Apoyar el desarrollo en Ko-fi: https://ko-fi.com/susnzhe",
        "fr": "Soutenir le développement sur Ko-fi : https://ko-fi.com/susnzhe",
        "de": "Open-Source-Entwicklung auf Ko-fi unterstützen: https://ko-fi.com/susnzhe",
        "pt": "Apoie o desenvolvimento no Ko-fi: https://ko-fi.com/susnzhe",
        "ja": "Ko-fi でオープンソース開発を支援: https://ko-fi.com/susnzhe",
        "ko": "Ko-fi에서 오픈소스 개발 후원: https://ko-fi.com/susnzhe",
        "it": "Supporta lo sviluppo su Ko-fi: https://ko-fi.com/susnzhe",
        "ru": "Поддержать разработку на Ko-fi: https://ko-fi.com/susnzhe",
    },
    "Local Parcel": {
        "zh_TW": "本機地塊", "es": "Parcela Local", "fr": "Parcelle Locale", "de": "Lokal",
        "pt": "Lote Local", "ja": "ローカル", "ko": "로컬 필지", "it": "Locale", "ru": "Локальные",
    },
    "Online Parcel": {
        "zh_TW": "線上地塊", "es": "Parcela en Línea", "fr": "Parcelle en Ligne", "de": "Online",
        "pt": "Lote Online", "ja": "オンライン", "ko": "온라인 필지", "it": "Online", "ru": "Онлайн",
    },
    "Search APN in Loaded Layer": {
        "zh_TW": "已載入圖層 APN 定位", "es": "Buscar APN en Capa Cargada", "fr": "Rechercher APN dans la Couche",
        "de": "APN im geladenen Layer suchen", "pt": "Buscar APN na Camada Carregada",
        "ja": "読込済レイヤの APN 検索", "ko": "불러온 레이어에서 APN 검색",
        "it": "Cerca APN nel Livello Caricato", "ru": "Поиск APN в загруженном слое",
    },
    "e.g. 219-47-413 or 3040120010010 (press Enter)": {
        "zh_TW": "例如：219-47-413、3040120010010（按 Enter 定位）",
        "es": "Ej.: 219-47-413 o 3040120010010 (Enter)",
        "fr": "Ex. : 219-47-413 ou 3040120010010 (Entrée)",
        "de": "z.B. 219-47-413 oder 3040120010010 (Enter)",
        "pt": "ex. 219-47-413 ou 3040120010010 (Enter)",
        "ja": "例: 219-47-413 または 3040120010010 (Enter)",
        "ko": "예: 219-47-413 또는 3040120010010 (Enter)",
        "it": "es. 219-47-413 o 3040120010010 (Invio)",
        "ru": "напр. 219-47-413 или 3040120010010 (Enter)",
    },
    "Select + Zoom": {
        "zh_TW": "選取並縮放", "es": "Seleccionar + Zoom", "fr": "Sélectionner + Zoom", "de": "Auswahl + Zoom",
        "pt": "Selecionar + Zoom", "ja": "選択 + ズーム", "ko": "선택 + 줌", "it": "Seleziona + Zoom", "ru": "Выбрать + Зум",
    },
    "Ready": {
        "zh_TW": "就緒", "es": "Listo", "fr": "Prêt", "de": "Bereit",
        "pt": "Pronto", "ja": "準備完了", "ko": "준비됨", "it": "Pronto", "ru": "Готово",
    },
    "Close": {
        "zh_TW": "關閉", "es": "Cerrar", "fr": "Fermer", "de": "Schließen",
        "pt": "Fechar", "ja": "閉じる", "ko": "닫기", "it": "Chiudi", "ru": "Закрыть",
    },
    "1. Scan Local Parcel Data (SHP / GPKG / GeoJSON / ZIP)": {
        "zh_TW": "1. 掃描本機 Parcel 資料 (SHP / GPKG / GeoJSON / ZIP)",
        "es": "1. Escanear Datos Locales (SHP / GPKG / GeoJSON / ZIP)",
        "fr": "1. Analyser Données Locales (SHP / GPKG / GeoJSON / ZIP)",
        "de": "1. Lokale Flurstücke scannen (SHP / GPKG / GeoJSON / ZIP)",
        "pt": "1. Verificar Dados Locais (SHP / GPKG / GeoJSON / ZIP)",
        "ja": "1. ローカル地番データをスキャン (SHP / GPKG / GeoJSON / ZIP)",
        "ko": "1. 로컬 필지 데이터 스캔 (SHP / GPKG / GeoJSON / ZIP)",
        "it": "1. Scansiona Dati Locali (SHP / GPKG / GeoJSON / ZIP)",
        "ru": "1. Сканировать локальные данные (SHP / GPKG / GeoJSON / ZIP)",
    },
    "Choose a SHP, GPKG, GeoJSON, ZIP, or GIS folder": {
        "zh_TW": "選擇 SHP、GPKG、GeoJSON、ZIP 或 GIS 資料夾",
        "es": "Elija un SHP, GPKG, GeoJSON, ZIP o carpeta GIS",
        "fr": "Choisir un SHP, GPKG, GeoJSON, ZIP ou dossier SIG",
        "de": "SHP, GPKG, GeoJSON, ZIP oder GIS-Ordner wählen",
        "pt": "Escolha SHP, GPKG, GeoJSON, ZIP ou pasta GIS",
        "ja": "SHP / GPKG / GeoJSON / ZIP またはフォルダを選択",
        "ko": "SHP, GPKG, GeoJSON, ZIP 또는 GIS 폴더 선택",
        "it": "Scegli SHP, GPKG, GeoJSON, ZIP o cartella GIS",
        "ru": "Выберите SHP, GPKG, GeoJSON, ZIP или папку GIS",
    },
    "Choose File": {
        "zh_TW": "選擇檔案", "es": "Archivo", "fr": "Fichier", "de": "Datei",
        "pt": "Arquivo", "ja": "ファイル", "ko": "파일 선택", "it": "File", "ru": "Файл",
    },
    "Choose Folder": {
        "zh_TW": "選擇資料夾", "es": "Carpeta", "fr": "Dossier", "de": "Ordner",
        "pt": "Pasta", "ja": "フォルダ", "ko": "폴더 선택", "it": "Cartella", "ru": "Папка",
    },
    "Scan": {
        "zh_TW": "掃描", "es": "Escanear", "fr": "Analyser", "de": "Scannen",
        "pt": "Buscar", "ja": "スキャン", "ko": "스캔", "it": "Scansiona", "ru": "Сканир.",
    },
    "Dataset": {
        "zh_TW": "資料集", "es": "Conjunto", "fr": "Jeu de données", "de": "Datensatz",
        "pt": "Conjunto", "ja": "データセット", "ko": "데이터셋", "it": "Dataset", "ru": "Набор",
    },
    "Type": {
        "zh_TW": "類型", "es": "Tipo", "fr": "Type", "de": "Typ",
        "pt": "Tipo", "ja": "形式", "ko": "유형", "it": "Tipo", "ru": "Тип",
    },
    "Status": {
        "zh_TW": "狀態", "es": "Estado", "fr": "État", "de": "Status",
        "pt": "Status", "ja": "状態", "ko": "상태", "it": "Stato", "ru": "Статус",
    },
    "APN Field": {
        "zh_TW": "APN 欄位", "es": "Campo APN", "fr": "Champ APN", "de": "APN-Feld",
        "pt": "Campo APN", "ja": "APN項目", "ko": "APN 필드", "it": "Campo APN", "ru": "Поле APN",
    },
    "Features": {
        "zh_TW": "地塊數", "es": "Objetos", "fr": "Entités", "de": "Objekte",
        "pt": "Feições", "ja": "地物数", "ko": "피처 수", "it": "Elementi", "ru": "Объекты",
    },
    "CRS": {
        "zh_TW": "坐標系", "es": "SRC", "fr": "SCR", "de": "KBS",
        "pt": "SRC", "ja": "CRS", "ko": "좌표계", "it": "SR", "ru": "СК",
    },
    "Source": {
        "zh_TW": "來源", "es": "Origen", "fr": "Source", "de": "Quelle",
        "pt": "Origem", "ja": "参照元", "ko": "출처", "it": "Origine", "ru": "Источник",
    },
    "Unknown": {
        "zh_TW": "未知", "es": "Desconocido", "fr": "Inconnu", "de": "Unbekannt",
        "pt": "Desconhecido", "ja": "不明", "ko": "알 수 없음", "it": "Sconosciuto", "ru": "Неизвестно",
    },
    "Invalid": {
        "zh_TW": "無效", "es": "Inválido", "fr": "Invalide", "de": "Ungültig",
        "pt": "Inválido", "ja": "無効", "ko": "유효하지 않음", "it": "Non valido", "ru": "Недействит.",
    },
    "Not Polygon": {
        "zh_TW": "非面圖層", "es": "No es polígono", "fr": "Non polygone", "de": "Kein Polygon",
        "pt": "Não é polígono", "ja": "ポリゴン以外", "ko": "폴리곤 아님", "it": "Non poligono", "ru": "Не полигон",
    },
    "APN not detected": {
        "zh_TW": "未偵測到 APN 欄位", "es": "APN no detectado", "fr": "APN non détecté", "de": "Kein APN-Feld",
        "pt": "APN não detectado", "ja": "APN 未検出", "ko": "APN 필드 미감지", "it": "APN non rilevato", "ru": "APN не найден",
    },
    "SHP incomplete": {
        "zh_TW": "SHP 配套檔案不完整", "es": "SHP incompleto", "fr": "SHP incomplet", "de": "SHP unvollständig",
        "pt": "SHP incompleto", "ja": "SHP 構成ファイル不足", "ko": "SHP 파일 불완전", "it": "SHP incompleto", "ru": "SHP неполный",
    },
    "Show APN labels (live toggle)": {
        "zh_TW": "顯示 APN 編號（即時開關）", "es": "Mostrar etiquetas APN (en vivo)", "fr": "Afficher étiquettes APN (en direct)",
        "de": "APN-Beschriftung anzeigen (live)", "pt": "Mostrar rótulos APN (ao vivo)",
        "ja": "APN ラベル表示 (即時切替)", "ko": "APN 라벨 표시 (실시간 전환)",
        "it": "Mostra etichette APN (live)", "ru": "Показать подписи APN (сразу)",
    },
    "Load Selected Parcel": {
        "zh_TW": "載入選取地塊", "es": "Cargar Parcela Seleccionada", "fr": "Charger la Parcelle Sélectionnée",
        "de": "Ausgewähltes Flurstück laden", "pt": "Carregar Lote Selecionado",
        "ja": "選択した地番を読込", "ko": "선택 필지 불러오기",
        "it": "Carica Particella Selezionata", "ru": "Загрузить выбранный участок",
    },
    "1. Nationwide US Data Source (37 Verified Sources + 50-State Discovery)": {
        "zh_TW": "1. 全美線上資料源（37 個內建官方源 + 50 州自動探索）",
        "es": "1. Fuente de EE. UU. (37 fuentes verificadas + 50 estados)",
        "fr": "1. Source US (37 sources vérifiées + 50 États)",
        "de": "1. US-Datenquelle (37 geprüfte Quellen + 50 Staaten)",
        "pt": "1. Fonte de Dados EUA (37 fontes oficiais + 50 estados)",
        "ja": "1. 全米オンラインデータ源 (検証済 37 + 全 50 州探索)",
        "ko": "1. 미국 전역 데이터 소스 (검증된 37개 + 50개 주 탐색)",
        "it": "1. Fonte Dati USA (37 fonti verificate + 50 stati)",
        "ru": "1. Источник данных США (37 проверенных + 50 штатов)",
    },
    "Source:": {
        "zh_TW": "資料源：", "es": "Fuente:", "fr": "Source :", "de": "Quelle:",
        "pt": "Fonte:", "ja": "データ源:", "ko": "소스:", "it": "Fonte:", "ru": "Источник:",
    },
    "Layer URL:": {
        "zh_TW": "圖層 URL：", "es": "URL de capa:", "fr": "URL couche :", "de": "Layer-URL:",
        "pt": "URL camada:", "ja": "レイヤ URL:", "ko": "레이어 URL:", "it": "URL livello:", "ru": "URL слоя:",
    },
    "Service EPSG:": {
        "zh_TW": "服務 EPSG：", "es": "EPSG:", "fr": "EPSG :", "de": "EPSG:",
        "pt": "EPSG:", "ja": "EPSG:", "ko": "서비스 EPSG:", "it": "EPSG:", "ru": "EPSG:",
    },
    "Detect": {
        "zh_TW": "偵測", "es": "Detectar", "fr": "Détecter", "de": "Prüfen",
        "pt": "Detectar", "ja": "検出", "ko": "감지", "it": "Rileva", "ru": "Опред.",
    },
    "☆ Save": {
        "zh_TW": "☆ 收藏", "es": "☆ Guardar", "fr": "☆ Favori", "de": "☆ Merken",
        "pt": "☆ Salvar", "ja": "☆ 保存", "ko": "☆ 저장", "it": "☆ Salva", "ru": "☆ Сохр.",
    },
    "Bookmark this custom ArcGIS URL for quick reuse": {
        "zh_TW": "收藏目前自訂 ArcGIS 圖層至常用下拉清單",
        "es": "Guardar esta URL de ArcGIS personalizada como marcador",
        "fr": "Enregistrer cette URL ArcGIS personnalisée en favori",
        "de": "Diese benutzerdefinierte ArcGIS-URL als Lesezeichen speichern",
        "pt": "Salvar esta URL ArcGIS personalizada nos favoritos",
        "ja": "このカスタム ArcGIS URL をブックマーク保存",
        "ko": "이 사용자 지정 ArcGIS URL을 즐겨찾기에 저장",
        "it": "Salva questo URL ArcGIS personalizzato nei preferiti",
        "ru": "Сохранить этот пользовательский URL ArcGIS в закладки",
    },
    "✕ Del": {
        "zh_TW": "✕ 刪", "es": "✕ Elim.", "fr": "✕ Suppr.", "de": "✕ Entf.",
        "pt": "✕ Excl.", "ja": "✕ 削除", "ko": "✕ 삭제", "it": "✕ Elim.", "ru": "✕ Удал.",
    },
    "ArcGIS layer URL, e.g. https://.../FeatureServer/0": {
        "zh_TW": "ArcGIS 圖層 URL，例如 https://.../FeatureServer/0",
        "es": "URL de capa ArcGIS, ej. https://.../FeatureServer/0",
        "fr": "URL de couche ArcGIS, ex. https://.../FeatureServer/0",
        "de": "ArcGIS-Layer-URL, z.B. https://.../FeatureServer/0",
        "pt": "URL da camada ArcGIS, ex. https://.../FeatureServer/0",
        "ja": "ArcGIS レイヤ URL（例: https://.../FeatureServer/0）",
        "ko": "ArcGIS 레이어 URL (예: https://.../FeatureServer/0)",
        "it": "URL livello ArcGIS, es. https://.../FeatureServer/0",
        "ru": "URL слоя ArcGIS, напр. https://.../FeatureServer/0",
    },
    "Built-in statewide sources for NC, FL, NY, CO, WA, WI, NJ, UT, VA, IN, MA, CT, MN, AR, ID, DE + TX/CA/AZ major counties; spatially verified county discovery & custom bookmarks.": {
        "zh_TW": "內建 16 個全州官方源與 TX/CA/AZ 核心縣源；其餘州自動空間驗證匹配縣級公開源，亦支援收藏自訂 URL。",
        "es": "Fuentes estatales integradas para 16 estados + condados TX/CA/AZ; descubrimiento verificado para otros estados y marcadores personalizados.",
        "fr": "Sources d'État intégrées pour 16 États + comtés TX/CA/AZ ; découverte vérifiée pour les autres États et favoris personnalisés.",
        "de": "Integrierte Quellen für 16 US-Bundesstaaten + große Bezirke in TX/CA/AZ; räumlich geprüfte Suche für weitere Staaten & eigene Lesezeichen.",
        "pt": "Fontes estaduais integradas para 16 estados + condados TX/CA/AZ; descoberta verificada para demais estados e favoritos.",
        "ja": "16 州公式＋TX/CA/AZ 主要郡サービス内蔵。他州は空間検証付き自動探索およびカスタム URL ブックマークに対応。",
        "ko": "16개 주 공식 소스 + TX/CA/AZ 주요 카운티 내장; 기타 주는 공간 검증 자동 탐색 및 사용자 URL 즐겨찾기 지원.",
        "it": "Fonti statali integrate per 16 stati + contee TX/CA/AZ; ricerca spaziale verificata per altri stati e preferiti personalizzati.",
        "ru": "Встроенные источники для 16 штатов + округов TX/CA/AZ; пространственно проверенный поиск по остальным штатам и закладки.",
    },
    "2. Find Parcels (Address / Folder / APN / Map)": {
        "zh_TW": "2. 依地址 / 資料夾 / APN / 批次 / 地圖點選查詢",
        "es": "2. Buscar Parcelas (Dirección / Carpeta / APN / Mapa)",
        "fr": "2. Chercher Parcelles (Adresse / Dossier / APN / Carte)",
        "de": "2. Flurstücke suchen (Adresse / Ordner / APN / Karte)",
        "pt": "2. Buscar Lotes (Endereço / Pasta / APN / Mapa)",
        "ja": "2. 地番検索 (住所 / フォルダ / APN / 地図)",
        "ko": "2. 필지 찾기 (주소 / 폴더 / APN / 지도)",
        "it": "2. Cerca Particelle (Indirizzo / Cartella / APN / Mappa)",
        "ru": "2. Поиск участков (Адрес / Папка / APN / Карта)",
    },
    "Addr/APN:": {
        "zh_TW": "地址/APN：", "es": "Dir./APN:", "fr": "Adr./APN :", "de": "Adr./APN:",
        "pt": "End./APN:", "ja": "住所/APN:", "ko": "주소/APN:", "it": "Ind./APN:", "ru": "Адр./APN:",
    },
    "US street address, project folder name, or any APN/Folio/PIN": {
        "zh_TW": "美國地址、專案資料夾名稱或任意 APN/Folio/PIN（如 219-47-413）",
        "es": "Dirección de EE. UU., carpeta de proyecto o APN/Folio/PIN",
        "fr": "Adresse US, nom de dossier projet ou APN/Folio/PIN",
        "de": "US-Adresse, Projektordnername oder APN/Folio/PIN",
        "pt": "Endereço EUA, pasta do projeto ou APN/Folio/PIN",
        "ja": "米国住所、プロジェクトフォルダ名、または APN/Folio/PIN",
        "ko": "미국 주소, 프로젝트 폴더명 또는 APN/Folio/PIN",
        "it": "Indirizzo USA, cartella progetto o APN/Folio/PIN",
        "ru": "Адрес США, имя папки проекта или APN/Folio/PIN",
    },
    "Search": {
        "zh_TW": "搜尋", "es": "Buscar", "fr": "Chercher", "de": "Suchen",
        "pt": "Buscar", "ja": "検索", "ko": "검색", "it": "Cerca", "ru": "Поиск",
    },
    "① Pick on Map": {
        "zh_TW": "① 地圖點選", "es": "① Clic Mapa", "fr": "① Clic Carte", "de": "① Karte",
        "pt": "① No Mapa", "ja": "① 地図クリック", "ko": "① 지도 클릭", "it": "① Su Mappa", "ru": "① На карте",
    },
    "Left-click map to pick parcel; right-click anytime to exit pick mode": {
        "zh_TW": "左鍵點擊地圖拾取地塊，右鍵隨時結束拾取模式",
        "es": "Clic izquierdo para elegir parcela; clic derecho para salir",
        "fr": "Clic gauche pour choisir une parcelle ; clic droit pour quitter",
        "de": "Linksklick wählt Flurstück; Rechtsklick beendet Auswahlmodus",
        "pt": "Clique esquerdo seleciona o lote; clique direito sai do modo",
        "ja": "左クリックで地番選択、右クリックでいつでも選択モード終了",
        "ko": "좌클릭으로 필지 선택, 우클릭으로 언제든 선택 모드 종료",
        "it": "Clic sinistro per scegliere particella; clic destro per uscire",
        "ru": "ЛКМ — выбрать участок на карте; ПКМ — выйти из режима",
    },
    "Project Folder": {
        "zh_TW": "專案資料夾", "es": "Carpeta Proy.", "fr": "Dossier Projet", "de": "Projektordner",
        "pt": "Pasta Projeto", "ja": "フォルダ読込", "ko": "프로젝트 폴더", "it": "Cartella Prog.", "ru": "Папка проекта",
    },
    "Batch APNs": {
        "zh_TW": "批次 APN", "es": "Lote APNs", "fr": "Lot APNs", "de": "Stapel-APNs",
        "pt": "Lote APNs", "ja": "一括 APN", "ko": "일괄 APN", "it": "Lotto APN", "ru": "Пакет APN",
    },
    "Paste a multi-line or comma-separated list of APNs to query & export together": {
        "zh_TW": "貼上多行或逗號分隔的 APN 清單，批次檢索並合併匯出",
        "es": "Pegue una lista de APNs separados por líneas o comas para consultar y exportar",
        "fr": "Collez une liste d'APN (lignes ou virgules) pour interroger et exporter ensemble",
        "de": "Mehrzeilige oder kommagetrennte APN-Liste einfügen und gemeinsam exportieren",
        "pt": "Cole uma lista de APNs (linhas ou vírgulas) para consultar e exportar juntos",
        "ja": "複数行またはカンマ区切りの APN 一覧を貼り付けて一括検索・出力",
        "ko": "줄바꿈 또는 쉼표로 구분된 APN 목록을 붙여넣어 일괄 조회 및 내보내기",
        "it": "Incolla un elenco di APN (righe o virgole) per cercare ed esportare insieme",
        "ru": "Вставьте список APN (построчно или через запятую) для пакетного поиска",
    },
    "Continuous pick (right-click stops)": {
        "zh_TW": "連續點選多地塊（右鍵結束）", "es": "Selección continua", "fr": "Clic continu",
        "de": "Fortlaufend wählen", "pt": "Seleção contínua", "ja": "連続選択 (右クリック終了)",
        "ko": "연속 선택 (우클릭 종료)", "it": "Selezione continua", "ru": "Серийный выбор (ПКМ стоп)",
    },
    "Sync output to project folder": {
        "zh_TW": "讀取資料夾同步輸出目錄", "es": "Sincronizar salida", "fr": "Sync dossier sortie",
        "de": "Ausgabeordner synchronisieren", "pt": "Sincronizar saída", "ja": "出力先をフォルダに同期",
        "ko": "출력 폴더 자동 동기화", "it": "Sincronizza cartella", "ru": "Синхр. папку вывода",
    },
    "Property Address": {
        "zh_TW": "產權地址", "es": "Dirección", "fr": "Adresse", "de": "Adresse",
        "pt": "Endereço", "ja": "所在地住所", "ko": "필지 주소", "it": "Indirizzo", "ru": "Адрес",
    },
    "City": {
        "zh_TW": "城市", "es": "Ciudad", "fr": "Ville", "de": "Stadt",
        "pt": "Cidade", "ja": "都市", "ko": "도시", "it": "Città", "ru": "Город",
    },
    "ZIP": {
        "zh_TW": "郵遞區號", "es": "CP", "fr": "Code postal", "de": "PLZ",
        "pt": "CEP", "ja": "郵便番号", "ko": "우편번호", "it": "CAP", "ru": "Индекс",
    },
    "Tip: Click any row to preview its polygon outline on the map; Ctrl/Shift-click to export multiple parcels together.": {
        "zh_TW": "提示：點擊結果列可先於地圖高亮預覽輪廓，按 Ctrl/Shift 可多選合併匯出。",
        "es": "Consejo: clic en una fila para previsualizar en el mapa; Ctrl/Shift para exportar varias juntas.",
        "fr": "Astuce : cliquez une ligne pour l'aperçu carte ; Ctrl/Maj pour exporter plusieurs parcelles.",
        "de": "Tipp: Klick zeigt Umriss auf der Karte; Strg/Umschalt für Mehrfach-Export.",
        "pt": "Dica: clique em uma linha para ver no mapa; Ctrl/Shift para exportar vários lotes juntos.",
        "ja": "ヒント: 行をクリックで地図プレビュー。Ctrl/Shift 複数選択でまとめて出力可能。",
        "ko": "팁: 행 클릭 시 지도 윤곽 미리보기, Ctrl/Shift 다중 선택으로 일괄 병합 내보내기.",
        "it": "Suggerimento: clic su una riga per anteprima mappa; Ctrl/Shift per esportare più particelle.",
        "ru": "Совет: клик по строке — превью на карте; Ctrl/Shift — экспорт нескольких участков вместе.",
    },
    "Copy APN": {
        "zh_TW": "複製 APN", "es": "Copiar APN", "fr": "Copier APN", "de": "Kopieren",
        "pt": "Copiar", "ja": "APN コピー", "ko": "APN 복사", "it": "Copia APN", "ru": "Копир.",
    },
    "Assessor ↗": {
        "zh_TW": "官方網頁 ↗", "es": "Catastro ↗", "fr": "Cadastre ↗", "de": "Kataster ↗",
        "pt": "Portal ↗", "ja": "公式台帳 ↗", "ko": "공식 웹 ↗", "it": "Catasto ↗", "ru": "Портал ↗",
    },
    "CSV": {
        "zh_TW": "匯出 CSV", "es": "CSV", "fr": "CSV", "de": "CSV",
        "pt": "CSV", "ja": "CSV", "ko": "CSV", "it": "CSV", "ru": "CSV",
    },
    "Export search results table to CSV": {
        "zh_TW": "將搜尋結果表匯出為 CSV 屬性表",
        "es": "Exportar tabla de resultados a CSV",
        "fr": "Exporter le tableau des résultats en CSV",
        "de": "Ergebnistabelle als CSV exportieren",
        "pt": "Exportar tabela de resultados para CSV",
        "ja": "検索結果テーブルを CSV に出力",
        "ko": "검색 결과 표를 CSV로 내보내기",
        "it": "Esporta tabella risultati in CSV",
        "ru": "Экспортировать таблицу результатов в CSV",
    },
    "Clear": {
        "zh_TW": "清空", "es": "Limpiar", "fr": "Effacer", "de": "Leeren",
        "pt": "Limpar", "ja": "クリア", "ko": "지우기", "it": "Pulisci", "ru": "Очист.",
    },
    "Export Selected": {
        "zh_TW": "匯出選取地塊", "es": "Exportar Sel.", "fr": "Exporter Sél.", "de": "Exportieren",
        "pt": "Exportar Sel.", "ja": "選択を出力", "ko": "선택 내보내기", "it": "Esporta Sel.", "ru": "Экспорт",
    },
    "3. Current Map Work Extent (POST Pagination)": {
        "zh_TW": "3. 目前地圖工作範圍（POST 分頁防逾時）",
        "es": "3. Extensión Actual del Mapa",
        "fr": "3. Emprise Actuelle de la Carte",
        "de": "3. Aktueller Kartenausschnitt (POST-Seitenabruf)",
        "pt": "3. Extensão Atual do Mapa (Paginação POST)",
        "ja": "3. 現在の地図表示範囲 (POST ページング)",
        "ko": "3. 현재 지도 작업 범위 (POST 페이징)",
        "it": "3. Estensione Mappa Corrente (Paginazione POST)",
        "ru": "3. Текущий охват карты (POST-постранично)",
    },
    "Click 'Check Extent' to query the parcel count.": {
        "zh_TW": "點擊「檢查範圍」查詢地塊數量。",
        "es": "Haga clic en 'Verificar Extensión' para contar parcelas.",
        "fr": "Cliquez sur 'Vérifier l'emprise' pour compter les parcelles.",
        "de": "Klicken Sie auf 'Ausschnitt prüfen', um Flurstücke zu zählen.",
        "pt": "Clique em 'Verificar Extensão' para contar os lotes.",
        "ja": "「範囲確認」をクリックして地番数を照会します。",
        "ko": "'범위 확인'을 클릭해 필지 개수를 조회하세요.",
        "it": "Clicca 'Verifica Estensione' per contare le particelle.",
        "ru": "Нажмите «Проверить охват», чтобы узнать число участков.",
    },
    "Status:": {
        "zh_TW": "狀態：", "es": "Estado:", "fr": "État :", "de": "Status:",
        "pt": "Status:", "ja": "状態:", "ko": "상태:", "it": "Stato:", "ru": "Статус:",
    },
    "Check Extent": {
        "zh_TW": "檢查範圍", "es": "Verificar Extensión", "fr": "Vérifier l'emprise", "de": "Ausschnitt prüfen",
        "pt": "Verificar Extensão", "ja": "範囲確認", "ko": "범위 확인", "it": "Verifica Estensione", "ru": "Проверить охват",
    },
    "4. Output Folder && Format": {
        "zh_TW": "4. 輸出目錄與格式", "es": "4. Carpeta y Formato de Salida", "fr": "4. Dossier et Format de Sortie",
        "de": "4. Ausgabeordner && Format", "pt": "4. Pasta e Formato de Saída",
        "ja": "4. 出力フォルダと形式", "ko": "4. 출력 폴더 및 형식",
        "it": "4. Cartella e Formato di Output", "ru": "4. Папка и формат вывода",
    },
    "Folder:": {
        "zh_TW": "目錄：", "es": "Carpeta:", "fr": "Dossier :", "de": "Ordner:",
        "pt": "Pasta:", "ja": "フォルダ:", "ko": "폴더:", "it": "Cartella:", "ru": "Папка:",
    },
    "Format:": {
        "zh_TW": "格式：", "es": "Formato:", "fr": "Format :", "de": "Format:",
        "pt": "Formato:", "ja": "形式:", "ko": "형식:", "it": "Formato:", "ru": "Формат:",
    },
    "Show APN labels": {
        "zh_TW": "顯示 APN 編號", "es": "Etiquetas APN", "fr": "Étiquettes APN", "de": "APN-Beschriftung",
        "pt": "Rótulos APN", "ja": "APN ラベル表示", "ko": "APN 라벨 표시", "it": "Etichette APN", "ru": "Подписи APN",
    },
    "Cancel": {
        "zh_TW": "取消", "es": "Cancelar", "fr": "Annuler", "de": "Abbrechen",
        "pt": "Cancelar", "ja": "中止", "ko": "취소", "it": "Annulla", "ru": "Отмена",
    },
    "Download Work Extent": {
        "zh_TW": "下載目前範圍", "es": "Descargar Extensión", "fr": "Télécharger Emprise", "de": "Ausschnitt laden",
        "pt": "Baixar Extensão", "ja": "表示範囲を取得", "ko": "작업 범위 다운로드", "it": "Scarica Estensione", "ru": "Скачать охват",
    },
    "Auto-Detect US State / County (All 50 States)": {
        "zh_TW": "全美自動辨識州/縣（覆蓋美國 50 州）",
        "es": "Detección automática de Estado/Condado (50 estados)",
        "fr": "Détection auto État/Comté US (50 États)",
        "de": "US-Bundesstaat / Bezirk automatisch erkennen (50 Staaten)",
        "pt": "Detectar Estado / Condado EUA automaticamente (50 estados)",
        "ja": "米国の州/郡を自動判定 (全 50 州対応)",
        "ko": "미국 주/카운티 자동 감지 (전 50개 주)",
        "it": "Rileva automaticamente Stato / Contea USA (50 stati)",
        "ru": "Автоопределение штата / округа США (все 50 штатов)",
    },
    "Custom US ArcGIS Layer": {
        "zh_TW": "自訂美國 ArcGIS 圖層", "es": "Capa ArcGIS Personalizada", "fr": "Couche ArcGIS Personnalisée",
        "de": "Benutzerdefinierter US-ArcGIS-Layer", "pt": "Camada ArcGIS Personalizada",
        "ja": "カスタム米国 ArcGIS レイヤ", "ko": "사용자 지정 미국 ArcGIS 레이어",
        "it": "Livello ArcGIS USA Personalizzato", "ru": "Пользовательский слой ArcGIS США",
    },
    "Owner": {
        "zh_TW": "所有權人", "es": "Propietario", "fr": "Propriétaire", "de": "Eigentümer",
        "pt": "Proprietário", "ja": "所有者", "ko": "소유자", "it": "Proprietario", "ru": "Владелец",
    },
    "Area": {
        "zh_TW": "面積", "es": "Área", "fr": "Surface", "de": "Fläche",
        "pt": "Área", "ja": "面積", "ko": "면적", "it": "Area", "ru": "Площадь",
    },
    "Zoning/Use": {
        "zh_TW": "分區/用途", "es": "Zonificación", "fr": "Zonage", "de": "Nutzung",
        "pt": "Zoneamento", "ja": "用途地域", "ko": "용도지역", "it": "Zonizzazione", "ru": "Зонирование",
    },
    "Value": {
        "zh_TW": "估值", "es": "Valor", "fr": "Valeur", "de": "Wert",
        "pt": "Valor", "ja": "評価額", "ko": "평가액", "it": "Valore", "ru": "Оценка",
    },
    "Legal": {
        "zh_TW": "地籍描述", "es": "Legal", "fr": "Description", "de": "Kataster",
        "pt": "Legal", "ja": "法的記述", "ko": "법적 기술", "it": "Catasto", "ru": "Описание",
    },
    "Select a parcel to open its official County Assessor / Parcel Viewer webpage": {
        "zh_TW": "選取地塊後可一鍵開啟官方 Assessor / 地籍網頁（查看契據、稅單或地塊詳情）",
        "es": "Seleccione una parcela para abrir la web oficial del Catastro / Assessor",
        "fr": "Sélectionnez une parcelle pour ouvrir la page officielle du Cadastre / Assessor",
        "de": "Flurstück wählen, um die offizielle Kataster-/Assessor-Webseite zu öffnen",
        "pt": "Selecione um lote para abrir a página oficial do cadastro / Assessor",
        "ja": "地番を選択して公式 Assessor / 地籍ビューアを開きます",
        "ko": "필지를 선택해 공식 카운티 Assessor / 지적 뷰어 웹페이지를 엽니다",
        "it": "Seleziona una particella per aprire la pagina ufficiale del Catasto / Assessor",
        "ru": "Выберите участок, чтобы открыть официальный портал кадастра / Assessor",
    },
    "Will auto-resolve a US state/county service on search or map click": {
        "zh_TW": "搜尋或點擊地圖時將自動匹配美國州/縣官方服務",
        "es": "Se resolverá automáticamente un servicio estatal/condal al buscar o hacer clic",
        "fr": "Résolution automatique du service État/Comté US lors de la recherche ou du clic",
        "de": "Ermittelt US-Staats-/Bezirksdienst automatisch bei Suche oder Kartenklick",
        "pt": "Resolverá automaticamente o serviço estadual/condal ao buscar ou clicar",
        "ja": "検索または地図クリック時に米国の州/郡サービスを自動判定します",
        "ko": "검색 또는 지도 클릭 시 미국 주/카운티 서비스를 자동 연결합니다",
        "it": "Rileva automaticamente il servizio statale/contea alla ricerca o al clic",
        "ru": "Автоматически подберёт сервис штата/округа США при поиске или клике",
    },
    "No verified official Assessor/Viewer URL available for this county layer": {
        "zh_TW": "目前動態圖層未提供官方 Assessor 網址（僅在屬性含官方連結或使用內建官方源時可用）",
        "es": "No hay una URL oficial del Catastro verificada para esta capa",
        "fr": "Aucune URL officielle de cadastre vérifiée pour cette couche",
        "de": "Keine geprüfte offizielle Kataster-URL für diesen Layer verfügbar",
        "pt": "Nenhuma URL oficial de cadastro verificada para esta camada",
        "ja": "このレイヤには検証済みの公式 Assessor URL がありません",
        "ko": "이 레이어에 확인된 공식 Assessor URL이 없습니다",
        "it": "Nessun URL ufficiale catastale verificato per questo livello",
        "ru": "Для этого слоя нет проверенного официального URL кадастра",
    },
}

READY_TEXTS = {"", "就绪", "Ready"} | set(TRANSLATIONS["Ready"].values())
EXTENT_PROMPT_TEXTS = {
    "",
    "点击“检查范围”查询地块数量。",
    "Click 'Check Extent' to query the parcel count.",
} | set(TRANSLATIONS["Click 'Check Extent' to query the parcel count."].values())

TEMPLATES = {
    "export_n": {
        "en": "Export {n} Selected", "zh": "合并下载 {n} 块", "zh_TW": "合併匯出 {n} 筆",
        "es": "Exportar {n} Sel.", "fr": "Exporter {n} Sél.", "de": "{n} exportieren",
        "pt": "Exportar {n} Sel.", "ja": "{n} 件を出力", "ko": "{n}개 내보내기",
        "it": "Esporta {n} Sel.", "ru": "Экспорт ({n})",
    },
    "multi_summary": {
        "en": "<b>{n}</b> parcels selected (highlighted on map; click Export to save as one merged file).",
        "zh": "已选中 <b>{n}</b> 个地块（地图已同步高亮预览，点击右侧按钮可一次性合并导出）。",
        "zh_TW": "已選取 <b>{n}</b> 筆地塊（地圖已同步高亮預覽，點擊右側按鈕可一次合併匯出）。",
        "es": "<b>{n}</b> parcelas seleccionadas (resaltadas en el mapa; haga clic en Exportar para combinarlas).",
        "fr": "<b>{n}</b> parcelles sélectionnées (surlignées sur la carte ; cliquez sur Exporter pour fusionner).",
        "de": "<b>{n}</b> Flurstücke ausgewählt (auf Karte markiert; Export speichert sie gemeinsam).",
        "pt": "<b>{n}</b> lotes selecionados (destacados no mapa; clique em Exportar para mesclar).",
        "ja": "<b>{n}</b> 件の地番を選択中（地図上でハイライト済。出力ボタンで一括保存）。",
        "ko": "<b>{n}</b>개 필지 선택됨 (지도에 강조 표시됨; 내보내기로 단일 파일 병합 저장).",
        "it": "<b>{n}</b> particelle selezionate (evidenziate su mappa; clicca Esporta per unirle).",
        "ru": "Выбрано участков: <b>{n}</b> (выделены на карте; нажмите Экспорт для объединения).",
    },
    "assessor_tip_direct": {
        "en": "Open official parcel Assessor page:\n{url}",
        "zh": "打开该地块官方 Assessor 详情页：\n{url}",
        "zh_TW": "開啟該地塊官方 Assessor 詳情頁：\n{url}",
        "es": "Abrir página oficial del Catastro para esta parcela:\n{url}",
        "fr": "Ouvrir la page officielle de cette parcelle :\n{url}",
        "de": "Offizielle Flurstücksseite öffnen:\n{url}",
        "pt": "Abrir página oficial deste lote:\n{url}",
        "ja": "この地番の公式 Assessor ページを開く:\n{url}",
        "ko": "이 필지의 공식 Assessor 페이지 열기:\n{url}",
        "it": "Apri pagina catastale ufficiale della particella:\n{url}",
        "ru": "Открыть официальную страницу участка:\n{url}",
    },
    "assessor_tip_portal": {
        "en": "Open official County Assessor / GIS Parcel Portal:\n{url}",
        "zh": "打开该县/州官方 Assessor / 地籍查询门户：\n{url}",
        "zh_TW": "開啟該縣/州官方 Assessor / 地籍查詢入口：\n{url}",
        "es": "Abrir portal oficial del Catastro / SIG:\n{url}",
        "fr": "Ouvrir le portail officiel du Cadastre / SIG :\n{url}",
        "de": "Offizielles Kataster- / GIS-Portal öffnen:\n{url}",
        "pt": "Abrir portal oficial de cadastro / SIG:\n{url}",
        "ja": "公式 Assessor / GIS ポータルを開く:\n{url}",
        "ko": "공식 카운티 Assessor / GIS 포털 열기:\n{url}",
        "it": "Apri portale catastale / GIS ufficiale:\n{url}",
        "ru": "Открыть официальный портал кадастра / ГИС:\n{url}",
    },
    "assessor_opened": {
        "en": "Opened official Assessor / Viewer page: {url}",
        "zh": "已在浏览器打开官方地籍页面：{url}",
        "zh_TW": "已在瀏覽器開啟官方地籍頁面：{url}",
        "es": "Página oficial del Catastro abierta: {url}",
        "fr": "Page officielle du Cadastre ouverte : {url}",
        "de": "Offizielle Katasterseite geöffnet: {url}",
        "pt": "Página oficial aberta: {url}",
        "ja": "公式地籍ページを開きました: {url}",
        "ko": "공식 지적 페이지를 열었습니다: {url}",
        "it": "Pagina ufficiale aperta: {url}",
        "ru": "Открыта официальная страница: {url}",
    },
    "parsed_query": {
        "en": "Parsed query: {q}",
        "zh": "识别查询：{q}",
        "zh_TW": "辨識查詢：{q}",
        "es": "Consulta detectada: {q}",
        "fr": "Requête détectée : {q}",
        "de": "Erkannte Abfrage: {q}",
        "pt": "Consulta identificada: {q}",
        "ja": "認識クエリ: {q}",
        "ko": "인식된 검색어: {q}",
        "it": "Query rilevata: {q}",
        "ru": "Распознанный запрос: {q}",
    },
}


def translate(lang, zh, en, es="", fr=""):
    """11-language selector with safe English fallback (never leaks Chinese into non-Chinese locales)."""
    if lang == "zh":
        return zh
    if lang == "en":
        return en
    entry = TRANSLATIONS.get(en)
    if entry and lang in entry:
        return entry[lang]
    if lang == "es":
        return es or en
    if lang == "fr":
        return fr or en
    return en


def format_msg(lang, key, **kwargs):
    pack = TEMPLATES.get(key, {})
    tpl = pack.get(lang) or pack.get("en") or ""
    return tpl.format(**kwargs)
