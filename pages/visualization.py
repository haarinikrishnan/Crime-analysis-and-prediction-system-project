import streamlit as st
st.set_page_config(
    page_title="Crime Analysis Dashboard",
    layout="wide")
from layout import init_layout

t = init_layout(active_page="viz")
import os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import streamlit.components.v1 as components

# ─────────────────────────────────────────────────────────────
# PATH FIX — pages/ folder-லிருந்து web_app/ root கண்டுபிடிக்கும்
# ─────────────────────────────────────────────────────────────
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_DIR = os.path.join(BASE_DIR, "datas")

# ─────────────────────────────────────────────────────────────
# CSS — theme-aware (only color values changed from original)
# ─────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
/* Base */
html, body, [data-testid="stAppViewContainer"], section.main {{
    background: {t["bg_page"]} !important;
    color: {t["text_primary"]} !important;
    font-family: 'Segoe UI', sans-serif;
}}
[data-testid="stHeader"]  {{ background: transparent !important; }}
[data-testid="stSidebar"] {{
    background: {t["sidebar_bg"]} !important;
    border-right: 1px solid rgba(100,100,255,0.2);
}}
.main .block-container {{ padding: 0.3rem 2rem 2rem; }}

/* Page title */
.page-title {{
    font-size:2rem; font-weight:800;
    color:{t["text_primary"]} !important;
    -webkit-text-fill-color:{t["text_primary"]} !important;
    background:none !important;
    margin-bottom:0.25rem;
}}
.page-subtitle {{ color:{t["text_muted"]} !important; font-size:0.9rem; margin-bottom:1.5rem; }}
.neon-divider  {{ height:1px; background:linear-gradient(90deg,transparent,#7c3aed,#2563eb,transparent); margin:1.2rem 0; border:none; }}

/* Widget labels */
label[data-testid="stWidgetLabel"] p,
label[data-testid="stWidgetLabel"] span,
label[data-testid="stWidgetLabel"] {{ color:{t["text_primary"]} !important; font-size:0.85rem !important; font-weight:600 !important; }}

/* Remove radio outer container box */
.stRadio {{ background: transparent !important; border: none !important; padding: 0 !important; }}
[data-testid="stWidgetLabel"] + div {{ background: transparent !important; border: none !important; padding: 0 !important; }}

/* Radio — overview pill style (blue active) */
div[role="radiogroup"] {{
    display: inline-flex !important;
    flex-direction: row !important;
    gap: 6px !important;
    background: {t["bg_radio"]} !important;
    padding: 6px !important;
    border-radius: 14px !important;
    border: 1px solid {t["border_radio"]} !important;
    box-shadow: inset 0 2px 8px rgba(0,0,0,0.15) !important;
}}
div[role="radiogroup"] > label {{
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    background: transparent !important;
    padding: 9px 28px !important;
    border-radius: 10px !important;
    cursor: pointer !important;
    color: {t["text_muted"]} !important;
    -webkit-text-fill-color: {t["text_muted"]} !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    transition: all 0.25s cubic-bezier(.34,1.56,.64,1) !important;
    border: 1px solid transparent !important;
    min-width: 70px !important;
}}
div[role="radiogroup"] > label:has(input:checked) {{
    background: linear-gradient(90deg,#2563eb,#1e40af) !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    box-shadow: 0 0 18px rgba(37,99,235,0.5), 0 4px 12px rgba(0,0,0,0.2) !important;
}}
div[role="radiogroup"] > label:not(:has(input:checked)):hover {{
    background: {t["bg_radio_label"]} !important;
    border-color: {t["border_radio_lbl"]} !important;
}}
.stRadio p {{ color:{t["text_primary"]} !important; }}
.stRadio input[type="radio"] {{ display:none !important; }}
div[role="radiogroup"] > label > div:first-child {{ display:none !important; }}
div[role="radiogroup"] input[type="radio"] {{ display:none !important; }}
div[role="radiogroup"] > label > div:last-child p,
div[role="radiogroup"] > label > div:last-child span {{
    color: {t["text_muted"]} !important;
    -webkit-text-fill-color: {t["text_muted"]} !important;
    font-weight: 600 !important;
}}
div[role="radiogroup"] > label:has(input:checked) > div:last-child p,
div[role="radiogroup"] > label:has(input:checked) > div:last-child span {{
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}}
/* ALL STATE row1, CITY row2 — grid 2 cols */
[data-testid="stRadio"] > div {{
    display: grid !important;
    grid-template-columns: 1fr 1fr !important;
    gap: 6px !important;
}}
[data-testid="stRadio"] > div > label {{
    width: 100% !important;
    justify-content: center !important;
    min-width: unset !important;
    flex-shrink: unset !important;
}}

/* Selectbox — blue scheme */
div[data-baseweb="select"] > div {{
    background: {t["metric_card_bg"]} !important;
    border: 1.5px solid {t["border_radio"]} !important;
    border-radius: 10px !important;
    box-shadow: 0 0 8px rgba(37,99,235,0.15) !important;
    transition: all 0.25s !important;
}}
div[data-baseweb="select"] > div:hover {{
    border-color: rgba(59,130,246,0.7) !important;
    box-shadow: 0 0 0 2px rgba(37,99,235,0.25), 0 0 18px rgba(37,99,235,0.35) !important;
}}
div[data-baseweb="select"] > div:focus-within {{
    border-color: #3b82f6 !important;
    box-shadow: 0 0 0 3px rgba(59,130,246,0.3), 0 0 24px rgba(37,99,235,0.4) !important;
}}
div[data-baseweb="select"] * {{ color:{t["text_primary"]} !important; }}
div[data-baseweb="select"] input {{ color:{t["text_primary"]} !important; caret-color:#a78bfa !important; background:transparent !important; }}
[data-baseweb="popover"], [role="listbox"], ul[data-baseweb="menu"] {{
    background:{t["metric_card_bg"]} !important;
    border:1px solid {t["border_radio"]} !important;
    border-radius:10px !important;
}}
[role="option"], li[data-baseweb="menu-item"] {{ background:{t["metric_card_bg"]} !important; color:{t["text_primary"]} !important; }}
[role="option"]:hover, li[data-baseweb="menu-item"]:hover {{ background:rgba(124,58,237,0.35) !important; color:#fff !important; }}
[aria-selected="true"] {{ background:rgba(124,58,237,0.4) !important; color:#FFFFFF !important; }}

/* Chart cards */
.chart-card {{
    background:{t["metric_card_bg"]};
    border:1px solid {t["border_radio"]};
    border-radius:16px; padding:1.2rem 1.4rem 1rem; margin-bottom:0.8rem;
    box-shadow:0 0 20px rgba(124,58,237,0.08),0 4px 24px rgba(0,0,0,0.15);
    transition:box-shadow 0.3s ease;
    animation:fadeSlideIn 0.55s ease both;
}}
.chart-card:hover {{ box-shadow:0 0 35px rgba(124,58,237,0.20),0 6px 32px rgba(0,0,0,0.2); border-color:rgba(124,58,237,0.55); }}
@keyframes fadeSlideIn {{ from{{opacity:0;transform:translateY(18px);}}to{{opacity:1;transform:translateY(0);}} }}
.chart-title {{ font-size:1.05rem; font-weight:700; color:{t["text_primary"]} !important; -webkit-text-fill-color:{t["text_primary"]} !important; margin-bottom:0.15rem; }}
.chart-desc  {{ font-size:0.78rem; color:{t["text_muted"]} !important; margin-bottom:0.4rem; }}
.empty-state {{ text-align:center; padding:3rem; color:{t["text_muted"]} !important; font-size:1rem; }}

/* Hide Deploy button */
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
#MainMenu,
header[data-testid="stHeader"] button,
.stDeployButton,
[data-testid="stToolbarActions"] {{ display:none !important; visibility:hidden !important; }}

/* Fetch button — more blue, light purple end, blue glow */
div[data-testid="stButton"] > button[kind="primary"] {{
    background: linear-gradient(135deg, #2563eb 60%, rgba(124,58,237,0.6)) !important;
    border: 1.5px solid rgba(59,130,246,0.6) !important;
    border-radius: 10px !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    font-size: 0.88rem !important;
    padding: 0.45rem 0.8rem !important;
    box-shadow: 0 0 14px rgba(37,99,235,0.45) !important;
    transition: all 0.25s ease !important;
}}
div[data-testid="stButton"] > button[kind="primary"]:hover {{
    background: linear-gradient(135deg, #1d4ed8 60%, rgba(124,58,237,0.5)) !important;
    box-shadow: 0 0 20px rgba(59,130,246,0.6), 0 0 40px rgba(59,130,246,0.3) !important;
    border-color: rgba(59,130,246,0.8) !important;
    transform: translateY(-1px) !important;
}}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# DATA LOADING — path fix பண்ணினோம்
# ─────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    fact_path   = os.path.join(DATA_DIR, "crime_fact.csv")
    coords_path = os.path.join(DATA_DIR, "region_coordinates.csv")

    fact   = pd.read_csv(fact_path)
    coords = pd.read_csv(coords_path)

    fact["year"]          = fact["year"].astype(str)
    fact["region_type"]   = fact["region_type"].str.upper().str.strip()
    fact["region_name"]   = fact["region_name"].str.strip()
    coords["region_type"] = coords["region_type"].str.upper().str.strip()
    coords["region_name"] = coords["region_name"].str.strip()

    return fact.merge(coords, on=["region_type", "region_name"], how="left")


df = load_data()

# ─────────────────────────────────────────────────────────────
# PAGE HEADER
# ─────────────────────────────────────────────────────────────
st.markdown('<div class="page-title">🗺️ Spatial Crime Analysis</div>', unsafe_allow_html=True)
st.markdown('<hr class="neon-divider">', unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# FILTERS + FETCH BUTTON
# ─────────────────────────────────────────────────────────────
col1, col2, col3, col4 = st.columns([1.8, 2, 1.5, 0.9])
with col1:
    region_type_sel = st.radio("Region Type", ["ALL", "STATE", "CITY"], horizontal=True)
with col2:
    crime_types = ["All Crimes"] + sorted(df["crime_head"].dropna().unique().tolist())
    crime_sel = st.selectbox("Crime Type", options=crime_types)
with col3:
    years = ["All Years"] + sorted(df["year"].dropna().unique().tolist())
    year_sel = st.selectbox("Year", options=years)
with col4:
    st.markdown("<div style='height:1.85rem'></div>", unsafe_allow_html=True)
    fetch_clicked = st.button("🔍 Fetch", use_container_width=True, type="primary")

st.markdown('<hr class="neon-divider">', unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# SESSION STATE — only update when Fetch is clicked
# ─────────────────────────────────────────────────────────────
if "geo_df" not in st.session_state:
    st.session_state["geo_df"] = None

if fetch_clicked or st.session_state["geo_df"] is None:
    filtered = df.copy()
    if region_type_sel != "ALL":
        filtered = filtered[filtered["region_type"] == region_type_sel]
    if crime_sel != "All Crimes":
        filtered = filtered[filtered["crime_head"] == crime_sel]
    if year_sel != "All Years":
        filtered = filtered[filtered["year"] == year_sel]

    st.session_state["geo_df"] = (
        filtered.dropna(subset=["latitude", "longitude"])
        .groupby(["region_name", "region_type", "latitude", "longitude"], as_index=False)
        .agg(cases=("cases", "sum"))
    )

geo_df = st.session_state["geo_df"]


def empty_state(msg="No data available for the selected filters."):
    st.markdown(f'<div class="empty-state">⚠️ {msg}</div>', unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# SECTION 1 — HOTSPOT HEATMAP
# ─────────────────────────────────────────────────────────────
st.markdown("""
<div class="chart-card">
  <div class="chart-title">🔥 Crime Hotspot Heatmap</div>
  <div class="chart-desc" style="display:flex;align-items:center;gap:0.6rem;flex-wrap:wrap;">
    <span>Density heatmap &nbsp;·&nbsp; Brighter = more crime</span>
    <span style="font-size:0.72rem;color:rgba(200,200,255,0.5);">Low</span>
    <div style="width:130px;height:10px;border-radius:99px;
      background:linear-gradient(90deg,
        rgb(88,28,135),
        rgb(124,58,237),
        rgb(245,158,11),
        rgb(255,255,255));
      border:1px solid rgba(255,255,255,0.15);vertical-align:middle;display:inline-block;"></div>
    <span style="font-size:0.72rem;color:rgba(200,200,255,0.5);">High</span>
  </div>
</div>
""", unsafe_allow_html=True)

if geo_df is None or geo_df.empty:
    empty_state()
else:
    try:
        import pydeck as pdk

        df2 = geo_df.copy()
        df2["lon"]    = df2["longitude"].astype(float)
        df2["lat"]    = df2["latitude"].astype(float)
        df2["weight"] = (
            (df2["cases"] - df2["cases"].min()) /
            (df2["cases"].max() - df2["cases"].min() + 1e-9)
        ).astype(float)

        layer2 = pdk.Layer(
            "HeatmapLayer",
            data=df2[["lon", "lat", "weight"]],
            get_position=["lon", "lat"],
            get_weight="weight",
            radiusPixels=55,
            intensity=1.2,
            threshold=0.05,
            color_range=[
                [10,  0,   30,  0],
                [88,  28,  135, 140],
                [124, 58,  237, 190],
                [245, 158, 11,  220],
                [239, 68,  68,  240],
                [255, 255, 255, 255],
            ],
            pickable=False,
        )

        view2 = pdk.ViewState(
            longitude=82.0, latitude=22.5,
            zoom=4.5, min_zoom=4.0, max_zoom=9.0,
            pitch=0, bearing=0,
        )

        r2 = pdk.Deck(
            layers=[layer2],
            initial_view_state=view2,
            map_provider="carto",
            map_style=pdk.map_styles.DARK,
        )
        st.pydeck_chart(r2, use_container_width=True)

    except ImportError:
        st.warning("⚠️ pydeck not installed. Run: `pip install pydeck`")

st.markdown('<hr class="neon-divider">', unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# SECTION 2 — 3D CRIME INTENSITY BARS
# ─────────────────────────────────────────────────────────────
st.markdown("""
<div class="chart-card">
  <div class="chart-title">🚀 3D Crime Intensity — Bars Rising from Map</div>
  <div class="chart-desc">Bar height = crime cases &nbsp;·&nbsp;
    <span style="display:inline-block;width:12px;height:12px;border-radius:3px;background:#7c3aed;vertical-align:middle;margin-right:4px;"></span> Low &nbsp;
    <span style="display:inline-block;width:12px;height:12px;border-radius:3px;background:#f59e0b;vertical-align:middle;margin-right:4px;"></span> Medium &nbsp;
    <span style="display:inline-block;width:12px;height:12px;border-radius:3px;background:#ef4444;vertical-align:middle;margin-right:4px;"></span> High &nbsp;·&nbsp;
    Drag to rotate · Scroll to zoom</div>
</div>
""", unsafe_allow_html=True)

if geo_df is None or geo_df.empty:
    empty_state()
else:
    try:
        import pydeck as pdk

        vmax = float(geo_df["cases"].max())
        vmin = float(geo_df["cases"].min())

        def get_color(cases):
            t = (cases - vmin) / (vmax - vmin + 1e-9)
            if t < 0.35:
                return [124, 58,  237, 220]
            elif t < 0.65:
                return [245, 158, 11,  230]
            else:
                return [239, 68,  68,  240]

        map_data = geo_df.copy()
        map_data["lon"]       = geo_df["longitude"].astype(float)
        map_data["lat"]       = geo_df["latitude"].astype(float)
        map_data["elevation"] = (
            (geo_df["cases"] - vmin) / (vmax - vmin + 1e-9) * 500000
        ).astype(float)
        map_data["color"]     = geo_df["cases"].apply(get_color)
        map_data["name"]      = geo_df["region_name"].astype(str)
        map_data["rtype"]     = geo_df["region_type"].astype(str)
        map_data["cases_int"] = geo_df["cases"].astype(int)

        layer = pdk.Layer(
            "ColumnLayer",
            data=map_data[["lon", "lat", "elevation", "color", "name", "rtype", "cases_int"]],
            get_position=["lon", "lat"],
            get_elevation="elevation",
            get_fill_color="color",
            radius=28000,
            elevation_scale=1,
            extruded=True,
            pickable=True,
            auto_highlight=True,
            highlight_color=[255, 255, 255, 80],
            coverage=1,
        )

        view = pdk.ViewState(
            longitude=82.0, latitude=22.5,
            zoom=4.5, min_zoom=4.0, max_zoom=9.0,
            pitch=50, bearing=0,
        )

        r = pdk.Deck(
            layers=[layer],
            initial_view_state=view,
            map_provider="carto",
            map_style=pdk.map_styles.DARK,
            tooltip={"text": "{name}\nCases: {cases_int}\nType: {rtype}"},
        )

        st.pydeck_chart(r, use_container_width=True)

        st.markdown("""
        <div style="display:flex;gap:2rem;padding:0.5rem 0.2rem 0.2rem;flex-wrap:wrap;">
          <span style="display:inline-block;width:14px;height:14px;border-radius:3px;background:#7c3aed;vertical-align:middle;margin-right:6px;"></span><span style="color:#7c3aed;font-weight:700;font-size:0.85rem;">Low Crime</span>
          <span style="display:inline-block;width:14px;height:14px;border-radius:3px;background:#f59e0b;vertical-align:middle;margin-right:6px;"></span><span style="color:#f59e0b;font-weight:700;font-size:0.85rem;">Medium Crime</span>
          <span style="display:inline-block;width:14px;height:14px;border-radius:3px;background:#ef4444;vertical-align:middle;margin-right:6px;"></span><span style="color:#ef4444;font-weight:700;font-size:0.85rem;">High Crime</span>
        </div>
        """, unsafe_allow_html=True)

    except ImportError:
        st.warning("⚠️ pydeck not installed. Run: `pip install pydeck`")

# ─────────────────────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────────────────────
st.markdown('<hr class="neon-divider">', unsafe_allow_html=True)
st.markdown("""
<div style="text-align:center; color:rgba(200,200,255,0.3); font-size:0.78rem; padding-bottom:1rem;">
  🔮 Crime Spatial Intelligence Dashboard &nbsp;|&nbsp; NCRB Data &nbsp;|&nbsp; India 2015–2023
</div>
""", unsafe_allow_html=True)