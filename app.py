import streamlit as st
st.set_page_config(
    page_title="Crime Analysis Dashboard",
    layout="wide")

import pandas as pd
import plotly.express as px
from layout import init_layout

# ── Init layout (header + sidebar + css + theme) ──────────────────────
t = init_layout(active_page="overview")


# -------------------------------------------------
# CHART STYLE HELPERS
# -------------------------------------------------
CHART_BG = t["plot_paper"]
PLOT_BG  = t["plot_bg"]

def add_border(fig):
    for width, color in [
        (20, "rgba(59,130,246,0.10)"),
        (8,  "rgba(99,102,241,0.25)"),
        (2,  "#3b82f6"),
    ]:
        fig.add_shape(
            type="rect", xref="paper", yref="paper",
            x0=0, y0=0, x1=1, y1=1,
            line=dict(color=color, width=width),
            fillcolor="rgba(0,0,0,0)", layer="below"
        )
    return fig

def style_line(fig, h=420):
    fig.update_layout(
        plot_bgcolor  = PLOT_BG,
        paper_bgcolor = CHART_BG,
        font_color    = t["plot_font"],
        title_font    = dict(size=17, color=t["plot_font"]),
        title_x       = 0.03,
        height        = h,
        margin        = dict(l=70, r=30, t=55, b=55),
        hovermode     = "x unified",
        hoverlabel    = dict(
            bgcolor    = "#0f2847",
            font_size  = 13,
            font_color = "#e2e8f0",
            bordercolor= "#3b82f6",
            namelength = -1,
        ),
        xaxis=dict(showspikes=False, 
                   tickfont=dict(color=t["plot_font"]),        # ← இதை add பண்ணு
                   title_font=dict(color=t["plot_font"]),  ),
        yaxis=dict(showspikes=False,
                   tickfont=dict(color=t["plot_font"]),         # ← இதை add பண்ணு
                   title_font=dict(color=t["plot_font"]), ),
    )
    return add_border(fig)

def style_bar(fig, h=400):
    fig.update_layout(
        plot_bgcolor  = PLOT_BG,
        paper_bgcolor = CHART_BG,
        font_color    = t["plot_font"],
        title_font    = dict(size=16, color=t["plot_font"]),
        title_x       = 0.03,
        height        = h,
        margin        = dict(l=20, r=20, t=55, b=55),
        hovermode     = "y unified",
        hoverlabel    = dict(
            bgcolor    = "#0f2847",
            font_size  = 13,
            font_color = "#e2e8f0",
            bordercolor= "#3b82f6",
            namelength = -1,
        ),
        yaxis=dict(
            title      = "",
            tickfont   = dict(size=12, color=t["plot_font"]),
            automargin = True,
            showspikes = False,
        ),
        xaxis=dict(title="cases", showspikes=False, 
                    tickfont=dict(color=t["plot_font"]),         # ← இதை add பண்ணு
                    title_font=dict(color=t["plot_font"]), ),
    )
    fig.update_traces(
        hovertemplate="<b>%{y}</b>  —  Cases: <b>%{x:,.0f}</b><extra></extra>"
    )
    return add_border(fig)

def spacer():
    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)

# -------------------------------------------------
# DATA
# -------------------------------------------------
@st.cache_data
def load_data():
    return pd.read_csv("datas/crime_fact.csv")

df = load_data()  # fast reload!
total_records = len(df)
crime_types   = df["crime_head"].nunique()
regions       = df["region_name"].nunique()
years         = df["year"].nunique()
year_min      = int(df["year"].min())
year_max      = int(df["year"].max())

# -------------------------------------------------
# METRICS
# -------------------------------------------------
c1, c2, c3, c4 = st.columns(4)

cards = [
    (c1, "🗂️", "Total Records",  f"{total_records:,}", None),
    (c2, "⚠️",  "Crime Types",    str(crime_types),     None),
    (c3, "📍",  "Regions",        str(regions),         None),
    (c4, "📅",  "Years Covered",  str(years),           f"{year_min} – {year_max} &nbsp;"),
]

for col, icon, title, value, subtitle in cards:
    with col:
        if subtitle:
            st.markdown(
                f"""<div class="metric-card">
                    <div style="display:flex;align-items:center;gap:6px;margin-bottom:4px;">
                        <span style="font-size:15px;line-height:1;">{icon}</span>
                        <span class="metric-title" style="font-size:13px;opacity:0.75;letter-spacing:0.4px;">{title}</span>
                    </div>
                    <div class="metric-number" style="margin-bottom:0px;">{value}</div>
                    <div style="font-size:10px;color:{t['text_muted']};letter-spacing:0.3px;margin-top:1px;">{subtitle}</div>
                </div>""",
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                f"""<div class="metric-card">
                    <div style="display:flex;align-items:center;gap:6px;margin-bottom:4px;">
                        <span style="font-size:15px;line-height:1;">{icon}</span>
                        <span class="metric-title" style="font-size:13px;opacity:0.75;letter-spacing:0.4px;">{title}</span>
                    </div>
                    <div class="metric-number">{value}</div>
                </div>""",
                unsafe_allow_html=True
            )

st.markdown("<div style='height:30px'></div>", unsafe_allow_html=True)

df["region_type"] = df["region_type"].str.lower()
df["region_name"] = df["region_name"].str.strip()
df["crime_head"]  = df["crime_head"].str.strip()

# -------------------------------------------------
# FILTERS
# -------------------------------------------------
col1, col2 = st.columns([1, 1])
with col1:
    region_type = st.radio("Region Type", ["state", "city"], horizontal=True)

df_filtered = df[df["region_type"] == region_type]

# -------------------------------------------------
# EMPTY CHECK
# -------------------------------------------------
if df_filtered.empty:
    st.markdown(f"""
    <div style="padding:20px;background:{t['metric_card_bg']};border-radius:10px;
    color:{t['text_muted']};text-align:center;">
    No data available for selected filters
    </div>
    """, unsafe_allow_html=True)

else:
    # ── TREND ─────────────────────────────────────────────────────────
    yearly = df_filtered.groupby("year")["cases"].sum().reset_index()
    fig = px.line(yearly, x="year", y="cases", markers=True,
                  title=f"{region_type.title()} Crime Trend")
    line_color = "#1d4ed8" if st.session_state.get("_theme","light") == "light" else "#3b82f6"
    fig.update_traces(marker=dict(size=7, color=line_color),
                      line=dict(color=line_color, width=3))
    fig = style_line(fig, h=420)
    fig.update_layout(transition=dict(duration=1000, easing="cubic-in-out"), datarevision=0)
    st.plotly_chart(fig, use_container_width=True, key="trend_chart",
                    config={"displayModeBar": False})
    spacer()

    # ── TOP REGIONS + CRIMES ──────────────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        top_regions = (df_filtered.groupby("region_name")["cases"]
                       .sum().reset_index()
                       .sort_values(by="cases", ascending=False).head(5))
        fig = px.bar(top_regions, x="cases", y="region_name",
                     orientation="h", title=f"Top {region_type.title()}s")
        fig.update_traces(marker=dict(color="#3b82f6",
                          line=dict(color="#60a5fa", width=0.5)))
        fig.update_yaxes(autorange="reversed")
        fig = style_bar(fig, h=400)
        fig.update_layout(transition=dict(duration=1000, easing="cubic-in-out"))
        st.plotly_chart(fig, use_container_width=True, key="top_regions_chart",
                        config={"displayModeBar": False})

    with col2:
        top_crimes = (df_filtered.groupby("crime_head")["cases"]
                      .sum().reset_index()
                      .sort_values(by="cases", ascending=False).head(5))
        fig = px.bar(top_crimes, x="cases", y="crime_head",
                     orientation="h", title="Top Crimes")
        fig.update_traces(marker=dict(color="#3b82f6",
                          line=dict(color="#60a5fa", width=0.5)))
        fig.update_yaxes(autorange="reversed")
        fig = style_bar(fig, h=400)
        fig.update_layout(transition=dict(duration=1000, easing="cubic-in-out"))
        st.plotly_chart(fig, use_container_width=True, key="top_crimes_chart",
                        config={"displayModeBar": False})

    # ── INSIGHT CARDS ─────────────────────────────────────────────────
    spacer()
    top_region = df_filtered.groupby("region_name")["cases"].sum().idxmax()
    top_crime  = df_filtered.groupby("crime_head")["cases"].sum().idxmax()
    rec_count  = len(df_filtered)

    c1, c2, c3 = st.columns(3)

    with c1:
        _inner_bg = 'linear-gradient(135deg,#0f1a2e,#180f20)' if st.session_state.get('_theme','dark')=='dark' else t['metric_card_bg']
        _lbl_color = '#94a3b8' if st.session_state.get('_theme','dark')=='dark' else t['text_muted']
        st.markdown(
            f'<div style="padding:2px;background:linear-gradient(135deg,#ef4444,#f97316);border-radius:12px;">'
            f'<div style="background:{_inner_bg};border-radius:10px;padding:18px 20px;">'
            f'<div style="font-size:11px;color:{_lbl_color};letter-spacing:1.2px;text-transform:uppercase;margin-bottom:10px;">'
            '🚨 Highest Crime ' + region_type.title() +
            '</div><div style="font-size:22px;font-weight:800;background:linear-gradient(90deg,#f87171,#fb923c);'
            '-webkit-background-clip:text;-webkit-text-fill-color:transparent;">'
            + str(top_region) + '</div></div></div>',
            unsafe_allow_html=True
        )

    with c2:
        st.markdown(
            f'<div style="padding:2px;background:linear-gradient(135deg,#8b5cf6,#6366f1);border-radius:12px;">'
            f'<div style="background:{_inner_bg};border-radius:10px;padding:18px 20px;">'
            f'<div style="font-size:11px;color:{_lbl_color};letter-spacing:1.2px;text-transform:uppercase;margin-bottom:10px;">'
            '🔴 Most Common Crime'
            '</div><div style="font-size:22px;font-weight:800;background:linear-gradient(90deg,#a78bfa,#818cf8);'
            '-webkit-background-clip:text;-webkit-text-fill-color:transparent;">'
            + str(top_crime) + '</div></div></div>',
            unsafe_allow_html=True
        )

    with c3:
        st.markdown(
            f'<div style="padding:2px;background:linear-gradient(135deg,#06b6d4,#3b82f6);border-radius:12px;">'
            f'<div style="background:{_inner_bg};border-radius:10px;padding:18px 20px;">'
            f'<div style="font-size:11px;color:{_lbl_color};letter-spacing:1.2px;text-transform:uppercase;margin-bottom:10px;">'
            '📊 Records Analyzed'
            '</div><div style="font-size:22px;font-weight:800;background:linear-gradient(90deg,#22d3ee,#60a5fa);'
            '-webkit-background-clip:text;-webkit-text-fill-color:transparent;">'
            + f"{rec_count:,}" + '</div></div></div>',
            unsafe_allow_html=True
        )

    # ── HEATMAP ───────────────────────────────────────────────────────
    spacer()
    top_regions_idx = df_filtered.groupby("region_name")["cases"].sum().nlargest(10).index
    top_crimes_idx  = df_filtered.groupby("crime_head")["cases"].sum().nlargest(10).index

    heatmap_data = df_filtered[
        df_filtered["region_name"].isin(top_regions_idx) &
        df_filtered["crime_head"].isin(top_crimes_idx)
    ]
    heatmap_data = heatmap_data.pivot_table(
        index="region_name", columns="crime_head",
        values="cases", aggfunc="sum"
    ).fillna(0)

    spacer()
    fig = px.imshow(heatmap_data, aspect="auto",
                    title="Crime Heatmap Preview", text_auto=False,color_continuous_scale="Blues")
    fig.update_traces(hovertemplate=(
        "Region: <b>%{y}</b><br>Crime: <b>%{x}</b><br>"
        "Cases: <b>%{z:,.0f}</b><extra></extra>"
    ))
    fig = style_line(fig, h=520)
    st.plotly_chart(fig, use_container_width=True, key="heatmap_chart",
                    config={"displayModeBar": False})