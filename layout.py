import streamlit as st
import base64

# -------------------------------------------------
# LOGO
# -------------------------------------------------
def get_logo_base64():
    logo_path = "logo/crime-logo.svg"
    with open(logo_path, "rb") as f:
        return base64.b64encode(f.read()).decode()

# -------------------------------------------------
# THEME PALETTES
# -------------------------------------------------

# ── These never change regardless of light/dark theme ────────────────
FIXED = {
    "header_bg":      "#0f172a",
    "header_shadow":  "0 4px 20px rgba(59,130,246,0.25)",
    "sidebar_bg":     "#0f172a",
    "sidebar_border": "rgba(255,255,255,0.06)",
    "menu_item_color":"#cbd5e1",
    "active_nav_bg":  "linear-gradient(90deg,#2563eb,#1e40af)",
    "accent_cyan":    "#06b6d4",
    "accent_blue":    "#3b82f6",
    "accent_purple":  "#9333ea",
    "pill_bg":        "rgba(255,255,255,0.07)",
    "pill_border":    "rgba(99,102,241,0.45)",
    "pill_color":     "#94a3b8",
}

THEMES = {
    "dark": {
        # ── Content area only ────────────────────────────────────────
        "bg_page":          "#020617",
        "bg_radio":         "#020617",
        "bg_radio_label":   "#0f172a",
        "text_primary":     "#e2e8f0",
        "text_muted":       "#94a3b8",
        "text_metric_grad": "linear-gradient(90deg,#60a5fa,#a78bfa,#22d3ee)",
        "border_radio":     "rgba(255,255,255,0.05)",
        "border_radio_lbl": "rgba(255,255,255,0.08)",
        "plot_bg":          "#020617",
        "plot_paper":       "#020617",
        "plot_font":        "white",
        "plot_grid":        "#1e293b",
        "overlay_color":    "#020617",
        "page_bg_radial":   "radial-gradient(circle at top right, rgba(59,130,246,0.08), transparent 40%), radial-gradient(circle at bottom left, rgba(147,51,234,0.08), transparent 40%)",
        "main_bg_radial":   "radial-gradient(circle at top right, rgba(59,130,246,0.1), transparent 40%), radial-gradient(circle at bottom left, rgba(147,51,234,0.1), transparent 40%)",
        "metric_card_bg":   "linear-gradient(145deg,#020617,#0f172a)",
        "toggle_icon":      "☀️",
        "toggle_text":      "Light Mode",
    },
    "light": {
        # ── Content area only ────────────────────────────────────────
        "bg_page":          "#f1f5f9",          # softer clean light base
        "bg_radio":         "#e8edf2",          # radio container
        "bg_radio_label":   "#ffffff",
        "text_primary":     "#1e293b",          # slightly softer than pure black
        "text_muted":       "#64748b",          # neutral grey
        "text_metric_grad": "linear-gradient(90deg,#2563eb,#0ea5e9)",  # blue only, no purple
        "border_radio":     "rgba(15,23,42,0.08)",
        "border_radio_lbl": "rgba(15,23,42,0.13)",
        "plot_bg":          "#ffffff",
        "plot_paper":       "#ffffff",          # clean white chart bg
        "plot_font":        "#334155",          # readable dark grey
        "plot_grid":        "#e2e8f0",          # very light grid
        "overlay_color":    "#f1f5f9",
        "page_bg_radial":   "radial-gradient(circle at top right, rgba(37,99,235,0.04), transparent 40%), radial-gradient(circle at bottom left, rgba(14,165,233,0.04), transparent 40%)",
        "main_bg_radial":   "radial-gradient(circle at top right, rgba(37,99,235,0.05), transparent 40%), radial-gradient(circle at bottom left, rgba(14,165,233,0.05), transparent 40%)",
        "metric_card_bg":   "#ffffff",          # pure white cards — max contrast vs bg
        "toggle_icon":      "🌙",
        "toggle_text":      "Dark Mode",
    },
}

# -------------------------------------------------
# INIT LAYOUT
# active_page: "overview" | "insights" | "prediction" | "classifier" | "viz"
# -------------------------------------------------
def init_layout(active_page: str = "overview"):

    # ── Theme state ───────────────────────────────────────────────────
    # ── Theme: query param > session_state > default "dark" ─────────────
    if "_theme" not in st.session_state:
        st.session_state["_theme"] = "light"

    # 1. Theme carried via nav URL e.g. /insights?theme=light
    if "theme" in st.query_params:
        st.session_state["_theme"] = st.query_params["theme"]

    # 2. Toggle button clicked
    if st.query_params.get("toggle") == "1":
        st.session_state["_theme"] = "light" if st.session_state["_theme"] == "dark" else "dark"
        st.query_params.clear()
        st.rerun()

    logo_base64 = get_logo_base64()
    theme = st.session_state["_theme"]
    t = {**FIXED, **THEMES[theme]}  # FIXED values always override for header/sidebar keys

    # ── Hide default Streamlit UI ─────────────────────────────────────
    st.markdown("""
    <style>
    #MainMenu {visibility:hidden;}
    footer    {visibility:hidden;}
    header    {visibility:hidden;}
    [data-testid="stSidebar"] {display:none;}
    </style>
    """, unsafe_allow_html=True)

    # ── localStorage JS — persists theme across all page navigations ──
    # Reads stored theme and redirects with ?theme= if not already set
    st.markdown("""
    <script>
    (function() {
        var stored = localStorage.getItem('caps_theme') || 'dark';
        var params = new URLSearchParams(window.location.search);
        if (params.get('toggle') === '1') {
            // toggle action: flip and store
            var cur = params.get('theme') || stored;
            var next = cur === 'dark' ? 'light' : 'dark';
            localStorage.setItem('caps_theme', next);
        } else if (params.has('theme')) {
            // theme passed via nav link: store it
            localStorage.setItem('caps_theme', params.get('theme'));
        } else if (stored && stored !== 'dark') {
            // no theme param but localStorage has non-default: inject it
            params.set('theme', stored);
            var newUrl = window.location.pathname + '?' + params.toString();
            window.location.replace(newUrl);
        }
    })();
    </script>
    """, unsafe_allow_html=True)

    # ── Full CSS ──────────────────────────────────────────────────────
    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');

    [data-testid="stAppViewContainer"] {{
        margin-left: 260px !important;
        background: {t["page_bg_radial"]}, {t["bg_page"]} !important;
        font-family: 'Outfit', sans-serif !important;
    }}
    [data-testid="stAppViewContainer"] .main .block-container {{
        padding-top: 88px !important;
        padding-left: 30px !important;
        padding-right: 30px !important;
        background: transparent !important;
    }}
    * {{ transition: background 0.3s ease, color 0.3s ease, border-color 0.3s ease; }}
    .main {{
        background: {t["main_bg_radial"]}, {t["bg_page"]};
    }}
    /* force every page background to theme */
    html, body,
    [data-testid="stAppViewContainer"],
    [data-testid="stAppViewContainer"] > .main,
    .stApp {{
        background: {t["bg_page"]} !important;
    }}

    /* ── FORCE ALL CONTENT TEXT to theme color ──────────────────────────
       This overrides any hardcoded color:white in page HTML/markdown
    ────────────────────────────────────────────────────────────────── */
    [data-testid="stAppViewContainer"] .main *:not(
        .header):not(.header *):not(
        .sidebar):not(.sidebar *):not(
        .metric-number):not(.metric-number *):not(
        [data-testid="stPlotlyChart"] *) {{
        color: {t["text_primary"]};
        -webkit-text-fill-color: {t["text_primary"]};
    }}
    /* Re-apply muted for known muted elements */
    [data-testid="stAppViewContainer"] .main .metric-title,
    [data-testid="stAppViewContainer"] .main .metric-title *,
    [data-testid="stAppViewContainer"] .main [data-testid="stWidgetLabel"] p,
    [data-testid="stAppViewContainer"] .main [data-testid="stCaptionContainer"] p {{
        color: {t["text_muted"]} !important;
        -webkit-text-fill-color: {t["text_muted"]} !important;
    }}
    /* metric-number keeps gradient */
    [data-testid="stAppViewContainer"] .main .metric-number,
    [data-testid="stAppViewContainer"] .main .metric-number * {{
        background: {t["text_metric_grad"]} !important;
        -webkit-background-clip: text !important;
        -webkit-text-fill-color: transparent !important;
        color: transparent !important;
    }}
    /* active nav / buttons stay white */
    .menu-item.active, .menu-item.active *,
    .menu-item:hover, .menu-item:hover *,
    div[role="radiogroup"] label:has(input:checked) *,
    .theme-toggle-link:hover, .theme-toggle-link:hover * {{
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }}

    /* ── HEADER — always dark, never changes ── */
    .header {{
        position: fixed; top: 0; left: 260px; right: 0;
        height: 80px; display: flex; align-items: center;
        padding-left: 20px; gap: 15px;
        background: {t["header_bg"]};
        color: #e2e8f0;
        font-family: 'Outfit', sans-serif;
        font-size: 26px; font-weight: 600; letter-spacing: 0.3px;
        z-index: 1000; box-shadow: {t["header_shadow"]};
    }}
    .header::after {{
        content: ""; position: absolute; bottom: 0; left: 0;
        width: 100%; height: 2px;
        background: linear-gradient(90deg,{t["accent_blue"]},{t["accent_purple"]},{t["accent_cyan"]});
    }}
    .header img {{ height: 50px; background: transparent; display: block; }}

    /* ── SIDEBAR — always dark, never changes ── */
    .sidebar {{
        position: fixed; top: 0; left: 0; bottom: 0; width: 260px;
        background: {t["sidebar_bg"]};
        padding-top: 90px; z-index: 999;
        border-right: 1px solid {t["sidebar_border"]};
        font-family: 'Outfit', sans-serif;
    }}
    .menu-item {{
        display: flex; align-items: center; gap: 12px;
        padding: 12px 20px; color: {t["menu_item_color"]};
        font-family: 'Outfit', sans-serif; font-size: 15px;
        font-weight: 500; text-decoration: none !important;
        border-radius: 10px; margin: 4px 10px;
        transition: all 0.25s cubic-bezier(.34,1.56,.64,1);
        letter-spacing: 0.2px; position: relative; overflow: hidden;
    }}
    .menu-item::before {{
        content: ""; position: absolute; left: 0; top: 20%;
        height: 60%; width: 3px; border-radius: 0 3px 3px 0;
        background: linear-gradient(180deg,{t["accent_blue"]},{t["accent_cyan"]});
        opacity: 0; transition: opacity 0.25s ease;
    }}
    .menu-item:hover::before {{ opacity: 1; }}
    .menu-item .nav-icon {{
        font-size: 17px; width: 22px; text-align: center;
        flex-shrink: 0; transition: transform 0.25s ease;
    }}
    .menu-item:hover {{
        background: linear-gradient(90deg,rgba(59,130,246,0.15),rgba(6,182,212,0.05));
        color: #ffffff !important; transform: translateX(6px);
        box-shadow: inset 0 0 20px rgba(59,130,246,0.05);
    }}
    .menu-item:hover .nav-icon {{ transform: scale(1.2); }}
    .menu-item.active {{
        background: {t["active_nav_bg"]} !important;
        color: #ffffff !important; font-weight: 600 !important;
        box-shadow: 0 0 20px rgba(37,99,235,0.4),
                    inset 0 1px 0 rgba(255,255,255,0.1) !important;
    }}
    .menu-item.active::before {{ opacity: 0 !important; }}
    .sidebar a {{ color: {t["menu_item_color"]} !important; text-decoration: none !important; }}

    /* ── THEME TOGGLE PILL — always dark styled ── */
    .theme-toggle-link {{
        display: flex !important; align-items: center !important;
        gap: 8px !important; position: absolute !important;
        bottom: 16px !important; left: 10px !important; right: 10px !important;
        padding: 9px 16px !important; border-radius: 10px !important;
        background: {t["pill_bg"]} !important;
        border: 1px solid {t["pill_border"]} !important;
        color: {t["pill_color"]} !important;
        font-family: 'Outfit', sans-serif !important;
        font-size: 13px !important; font-weight: 600 !important;
        text-decoration: none !important; cursor: pointer !important;
        transition: all 0.2s ease !important; letter-spacing: 0.2px !important;
    }}
    .theme-toggle-link:hover {{
        background: {t["active_nav_bg"]} !important;
        color: #ffffff !important; border-color: transparent !important;
        transform: translateX(3px) !important;
    }}
    .theme-toggle-link span:first-child {{ font-size: 14px !important; }}

    /* ── METRIC CARDS ── */
    [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {{ padding: 0 6px !important; }}
    .metric-card {{
        flex: 1 1 220px; padding: 14px 18px 12px 18px;
        background: {t["metric_card_bg"]} !important;
        border-radius: 15px; color: {t["text_primary"]} !important;
        position: relative; overflow: hidden;
        box-shadow: 0 0 20px rgba(0,0,0,0.15); transition: 0.4s ease;
        height: 120px;
        display: flex; flex-direction: column; justify-content: flex-start;
        box-sizing: border-box; overflow: hidden;
    }}
    .metric-card::before {{
        content: ""; position: absolute; inset: 0;
        border-radius: 15px; padding: 2px;
        background: linear-gradient(120deg,{t["accent_blue"]},{t["accent_purple"]},{t["accent_cyan"]});
        -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
        -webkit-mask-composite: xor; mask-composite: exclude;
    }}
    .metric-card:hover {{ transform: translateY(-8px) scale(1.02); box-shadow: 0 0 30px rgba(59,130,246,0.4); }}

    /* metric-card inner text — force theme colors regardless of hardcoded inline styles */
    .metric-card .metric-title,
    .metric-card .metric-title *  {{
        font-size: 16px !important; opacity: 0.9 !important;
        color: {t["text_muted"]} !important;
        -webkit-text-fill-color: {t["text_muted"]} !important;
    }}
    .metric-card .metric-number,
    .metric-card .metric-number * {{
        font-size: 30px !important; font-weight: 700 !important; margin-top: 3px !important; margin-bottom: 0px !important;
        background: {t["text_metric_grad"]} !important;
        -webkit-background-clip: text !important; -webkit-text-fill-color: transparent !important;
    }}
    /* any other text directly inside metric-card */
    .metric-card p, .metric-card span, .metric-card div:not(.metric-number):not(.metric-title) {{
        color: {t["text_primary"]} !important;
        -webkit-text-fill-color: {t["text_primary"]} !important;
    }}

    /* ── CHARTS ── */
    [data-testid="stPlotlyChart"] {{
        background: transparent !important; border: none !important;
        box-shadow: none !important; padding: 0 !important;
        margin-top: 16px !important; overflow: visible !important;
    }}
    [data-testid="stPlotlyChart"] > div {{
        border: none !important; box-shadow: none !important;
        background: transparent !important; overflow: visible !important;
    }}
    .js-plotly-plot, .plotly, .plot-container {{
        border: none !important; box-shadow: none !important;
        background: transparent !important;
    }}

    /* ── RADIO ── */
    div[data-testid="stRadio"] > label {{
        color: {t["text_muted"]} !important; font-size: 13px !important;
        font-weight: 600 !important; letter-spacing: 1px !important;
        text-transform: uppercase !important; margin-bottom: 10px !important;
    }}
    div[role="radiogroup"] {{
        display: inline-flex !important; gap: 6px !important;
        background: {t["bg_radio"]} !important; padding: 6px !important;
        border-radius: 14px !important;
        border: 1px solid {t["border_radio"]} !important;
        box-shadow: inset 0 2px 8px rgba(0,0,0,0.25) !important;
    }}
    div[role="radiogroup"] label {{
        display: flex !important; align-items: center !important;
        justify-content: center !important; background: transparent !important;
        padding: 9px 28px !important; border-radius: 10px !important;
        cursor: pointer !important; color: {t["text_muted"]} !important;
        font-weight: 600 !important; font-size: 14px !important;
        transition: all 0.25s cubic-bezier(.34,1.56,.64,1) !important;
        border: 1px solid transparent !important; min-width: 80px !important;
    }}
    div[role="radiogroup"] label input[type="radio"] {{
        position: absolute !important; opacity: 0 !important;
        width: 0 !important; height: 0 !important; pointer-events: none !important;
    }}
    div[role="radiogroup"] label > div:first-child {{ display: none !important; }}
    div[role="radiogroup"] label > div:last-child {{
        display: flex !important; align-items: center !important;
        color: {t["text_muted"]} !important; font-size: 14px !important;
        font-weight: 600 !important;
    }}
    div[role="radiogroup"] label > div:last-child p,
    div[role="radiogroup"] label > div:last-child span {{
        color: {t["text_muted"]} !important; font-size: 14px !important;
        font-weight: 600 !important; -webkit-text-fill-color: {t["text_muted"]} !important;
    }}
    div[role="radiogroup"] label:has(input:checked) {{
        background: {t["active_nav_bg"]} !important;
        box-shadow: 0 0 18px rgba(59,130,246,0.50), 0 4px 12px rgba(0,0,0,0.30) !important;
    }}
    div[role="radiogroup"] label:has(input:checked) > div:last-child,
    div[role="radiogroup"] label:has(input:checked) > div:last-child p,
    div[role="radiogroup"] label:has(input:checked) > div:last-child span {{
        color: #ffffff !important; -webkit-text-fill-color: #ffffff !important;
    }}
    div[role="radiogroup"] label:not(:has(input:checked)):hover {{
        background: {t["bg_radio_label"]} !important;
        border-color: {t["border_radio_lbl"]} !important;
        transform: scale(1.04) !important;
    }}

    /* ── PAGE TRANSITION ── */
    .main .block-container {{
        animation: pageFadeIn 0.3s ease-out forwards;
    }}
    @keyframes pageFadeIn {{
        from {{ opacity: 0; transform: translateY(8px); }}
        to   {{ opacity: 1; transform: translateY(0); }}
    }}
    #page-overlay {{
        position: fixed; inset: 0;
        background: {t["overlay_color"]};
        opacity: 0; pointer-events: none;
        z-index: 99998; transition: opacity 0.2s ease;
    }}
    #page-overlay.active {{ opacity: 1; pointer-events: all; }}


    /* ═══════════════════════════════════════════════════════════════
       GLOBAL STREAMLIT WIDGET THEME OVERRIDES
       Covers: titles, text, markdown, selectbox, input, multiselect,
               dataframe, expander, tabs, slider, checkbox, table
    ═══════════════════════════════════════════════════════════════ */

    /* ── Base text & headings ── */
    .main p, .main span, .main div,
    .block-container p, .block-container span,
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] span,
    [data-testid="stMarkdownContainer"] li,
    [data-testid="stMarkdownContainer"] ul,
    [data-testid="stMarkdownContainer"] ol {{
        color: {t["text_primary"]} !important;
        -webkit-text-fill-color: {t["text_primary"]} !important;
    }}
    /* ── Active tab must override global text color ── */
    [data-testid="stTabs"] [role="tab"][aria-selected="true"],
    [data-testid="stTabs"] [role="tab"][aria-selected="true"] p,
    [data-testid="stTabs"] [role="tab"][aria-selected="true"] span,
    [data-testid="stTabs"] [role="tab"][aria-selected="true"] div,
    button[aria-selected="true"],
    button[aria-selected="true"] p,
    button[aria-selected="true"] span {{
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }}

    /* ── st.title / st.header / st.subheader ── */
    .main h1, .main h2, .main h3,
    .main h4, .main h5, .main h6,
    [data-testid="stMarkdownContainer"] h1,
    [data-testid="stMarkdownContainer"] h2,
    [data-testid="stMarkdownContainer"] h3,
    [data-testid="stMarkdownContainer"] h4 {{
        color: {t["text_primary"]} !important;
        -webkit-text-fill-color: {t["text_primary"]} !important;
    }}

    /* ── st.caption / st.text ── */
    [data-testid="stCaptionContainer"] p,
    [data-testid="stText"] {{
        color: {t["text_muted"]} !important;
        -webkit-text-fill-color: {t["text_muted"]} !important;
    }}

    /* ── Widget labels (selectbox, input, slider etc.) ── */
    [data-testid="stWidgetLabel"] p,
    [data-testid="stWidgetLabel"] span,
    label[data-testid="stWidgetLabel"],
    .stSelectbox label, .stTextInput label,
    .stMultiSelect label, .stSlider label,
    .stCheckbox label, .stDateInput label,
    .stNumberInput label, .stTextArea label,
    .stFileUploader label {{
        color: {t["text_muted"]} !important;
        -webkit-text-fill-color: {t["text_muted"]} !important;
        font-weight: 600 !important;
    }}

    /* ── st.selectbox ── */
    [data-testid="stSelectbox"] > div > div {{
        background: {t["metric_card_bg"]} !important;
        border: 1px solid {t["border_radio"]} !important;
        color: {t["text_primary"]} !important;
        border-radius: 10px !important;
    }}
    [data-testid="stSelectbox"] svg {{ fill: {t["text_muted"]} !important; }}
    [data-testid="stSelectbox"] span {{
        color: {t["text_primary"]} !important;
        -webkit-text-fill-color: {t["text_primary"]} !important;
    }}

    /* ── Selectbox dropdown options ── */
    [data-testid="stSelectbox"] ul,
    [data-baseweb="popover"] ul,
    [data-baseweb="menu"] {{
        background: {t["metric_card_bg"]} !important;
        border: 1px solid {t["border_radio"]} !important;
    }}
    [data-baseweb="menu"] li,
    [data-baseweb="option"] {{
        color: {t["text_primary"]} !important;
        background: transparent !important;
    }}
    [data-baseweb="option"]:hover {{
        background: {t["active_nav_bg"]} !important;
        color: #ffffff !important;
    }}

    /* ── st.text_input / st.number_input / st.text_area ── */
    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input,
    [data-testid="stTextArea"] textarea {{
        background: {t["metric_card_bg"]} !important;
        border: 1px solid {t["border_radio"]} !important;
        color: {t["text_primary"]} !important;
        border-radius: 10px !important;
    }}
    [data-testid="stTextInput"] input:focus,
    [data-testid="stNumberInput"] input:focus,
    [data-testid="stTextArea"] textarea:focus {{
        border-color: {t["accent_blue"]} !important;
        box-shadow: 0 0 0 2px rgba(59,130,246,0.25) !important;
    }}

    /* ── st.multiselect ── */
    [data-testid="stMultiSelect"] > div {{
        background: {t["metric_card_bg"]} !important;
        border: 1px solid {t["border_radio"]} !important;
        border-radius: 10px !important;
    }}
    [data-testid="stMultiSelect"] span {{
        color: {t["text_primary"]} !important;
        -webkit-text-fill-color: {t["text_primary"]} !important;
    }}
    [data-baseweb="tag"] {{
        background: {t["active_nav_bg"]} !important;
    }}
    [data-baseweb="tag"] span {{
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }}

    /* ── st.dataframe / st.table ── */
    [data-testid="stDataFrame"] {{
        background: {t["metric_card_bg"]} !important;
        border-radius: 12px !important;
        overflow: hidden !important;
    }}
    [data-testid="stDataFrame"] th {{
        background: {t["bg_radio"]} !important;
        color: {t["text_muted"]} !important;
        font-weight: 700 !important;
        border-bottom: 2px solid {t["border_radio"]} !important;
    }}
    [data-testid="stDataFrame"] td {{
        color: {t["text_primary"]} !important;
        border-bottom: 1px solid {t["border_radio"]} !important;
    }}
    [data-testid="stDataFrame"] tr:hover td {{
        background: {t["bg_radio"]} !important;
    }}
    iframe[title="st_aggrid"] {{
        filter: {{"invert(0)" if theme == "dark" else "invert(1) hue-rotate(180deg)"}};
    }}

    /* ── st.expander ── */
    [data-testid="stExpander"] {{
        background: {t["metric_card_bg"]} !important;
        border: 1px solid {t["border_radio"]} !important;
        border-radius: 12px !important;
    }}
    [data-testid="stExpander"] summary {{
        color: {t["text_primary"]} !important;
    }}
    [data-testid="stExpander"] summary:hover {{
        background: {t["bg_radio"]} !important;
    }}
    [data-testid="stExpander"] svg {{
        fill: {t["text_muted"]} !important;
    }}

    /* ── st.tabs ── */
    [data-testid="stTabs"] [role="tablist"] {{
        background: {t["bg_radio"]} !important;
        border-radius: 12px !important;
        padding: 4px !important;
        border: 1px solid {t["border_radio"]} !important;
    }}
    /* inactive tabs */
    [data-testid="stTabs"] [role="tab"] {{
        color: {t["text_muted"]} !important;
        -webkit-text-fill-color: {t["text_muted"]} !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        background: transparent !important;
    }}
    /* active tab — must come AFTER inactive, highest specificity */
    [data-testid="stTabs"] [data-baseweb="tab"][aria-selected="true"],
    [data-testid="stTabs"] [role="tab"][aria-selected="true"] {{
        background: {t["active_nav_bg"]} !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        border-radius: 8px !important;
    }}
    [data-testid="stTabs"] [data-baseweb="tab"][aria-selected="true"] *,
    [data-testid="stTabs"] [role="tab"][aria-selected="true"] *,
    [data-testid="stTabs"] [role="tab"][aria-selected="true"] p,
    [data-testid="stTabs"] [role="tab"][aria-selected="true"] span,
    [data-testid="stTabs"] [role="tab"][aria-selected="true"] div,
    button[role="tab"][aria-selected="true"],
    button[role="tab"][aria-selected="true"] p,
    button[role="tab"][aria-selected="true"] span {{
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }}
    [data-testid="stTabs"] [role="tabpanel"] {{
        background: transparent !important;
        color: {t["text_primary"]} !important;
    }}

    /* ── st.slider ── */
    [data-testid="stSlider"] [data-baseweb="slider"] div[role="slider"] {{
        background: {t["accent_blue"]} !important;
        border-color: {t["accent_blue"]} !important;
    }}
    [data-testid="stSlider"] span {{
        color: {t["text_muted"]} !important;
        -webkit-text-fill-color: {t["text_muted"]} !important;
    }}

    /* ── st.checkbox ── */
    [data-testid="stCheckbox"] span {{
        color: {t["text_primary"]} !important;
        -webkit-text-fill-color: {t["text_primary"]} !important;
    }}
    [data-testid="stCheckbox"] input:checked + div {{
        background: {t["accent_blue"]} !important;
        border-color: {t["accent_blue"]} !important;
    }}

    /* ── st.metric ── */
    [data-testid="stMetric"] label {{
        color: {t["text_muted"]} !important;
        -webkit-text-fill-color: {t["text_muted"]} !important;
    }}
    [data-testid="stMetric"] [data-testid="stMetricValue"] {{
        color: {t["text_primary"]} !important;
        -webkit-text-fill-color: {t["text_primary"]} !important;
    }}

    /* ── st.info / st.warning / st.error / st.success ── */
    [data-testid="stAlert"] {{
        background: {t["metric_card_bg"]} !important;
        border-radius: 10px !important;
        color: {t["text_primary"]} !important;
    }}
    [data-testid="stAlert"] p {{
        color: {t["text_primary"]} !important;
        -webkit-text-fill-color: {t["text_primary"]} !important;
    }}

    /* ── st.divider ── */
    hr {{
        border-color: {t["border_radio"]} !important;
    }}

    /* ── Sidebar & Header — always dark text colors, immune to content theme ── */
    .sidebar .menu-item,
    .sidebar .menu-item span,
    .sidebar .nav-icon,
    .sidebar a,
    .sidebar a span,
    .sidebar a p {{
        color: #cbd5e1 !important;
        -webkit-text-fill-color: #cbd5e1 !important;
    }}
    .menu-item.active,
    .menu-item.active span,
    .menu-item.active .nav-icon,
    .menu-item:hover,
    .menu-item:hover span,
    .menu-item:hover .nav-icon {{
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }}
    .theme-toggle-link,
    .theme-toggle-link span {{
        color: #94a3b8 !important;
        -webkit-text-fill-color: #94a3b8 !important;
    }}
    .theme-toggle-link:hover,
    .theme-toggle-link:hover span {{
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }}
    .header,
    .header span,
    .header p {{
        color: #e2e8f0 !important;
        -webkit-text-fill-color: #e2e8f0 !important;
    }}

    /* ── Scrollbars ── */
    ::-webkit-scrollbar {{ width: 6px; height: 6px; }}
    ::-webkit-scrollbar-track {{ background: {t["bg_page"]}; }}
    ::-webkit-scrollbar-thumb {{
        background: {t["border_radio_lbl"]};
        border-radius: 3px;
    }}
    ::-webkit-scrollbar-thumb:hover {{
        background: {t["accent_blue"]};
    }}

    /* ══ FINAL OVERRIDES — must be last to win ══ */
    /* active tab white text — beats global color override */
    [data-testid="stTabs"] button[aria-selected="true"],
    [data-testid="stTabs"] button[aria-selected="true"] *,
    [data-testid="stTabs"] [role="tab"][aria-selected="true"],
    [data-testid="stTabs"] [role="tab"][aria-selected="true"] * {{
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }}

    </style>
    """, unsafe_allow_html=True)

    # ── Build sidebar menu HTML ───────────────────────────────────────
    nav_items = [
        ("overview",   "⊞",  "Overview",        "nav_overview"),
        ("insights",   "📍", "Insights",         "nav_insights"),
        ("prediction", "🧠", "Prediction",       "nav_prediction"),
        ("classifier", "↗",  "Crime Classifier", "nav_classifier"),
        ("viz",        "📋", "Visualization",    "nav_viz"),
    ]
    page_urls = {
        "overview":   "/",
        "insights":   "/insights",
        "prediction": "/prediction",
        "classifier": "/crime_classifier",
        "viz":        "/visualization",
    }
    menu_html = ""
    for page_key, icon, label, _ in nav_items:
        active_class = "active" if active_page == page_key else ""
        url = page_urls[page_key]
        # Pass current theme so session_state survives navigation
        nav_url = f"{url}?theme={theme}"
        menu_html += f"""<a href="{nav_url}" target="_self" class="menu-item {active_class}">
            <span class="nav-icon">{icon}</span>
            <span>{label}</span>
        </a>"""

    toggle_icon = t["toggle_icon"]
    toggle_text = t["toggle_text"]

    # ── Render Header + Sidebar ───────────────────────────────────────
    st.markdown(f"""
    <div id="page-overlay"></div>
    <div class="header">
        <img src="data:image/svg+xml;base64,{logo_base64}" />
        Crime Analysis and Prediction System
    </div>
    <div class="sidebar">
        {menu_html}
        <a href="?toggle=1&theme={theme}" target="_self" class="theme-toggle-link" onclick="this.style.opacity='0.5'">
            <span>{toggle_icon}</span>
            <span>{toggle_text}</span>
        </a>
    </div>
    """, unsafe_allow_html=True)

    return t