import streamlit as st
st.set_page_config(
    page_title="Crime Analysis Dashboard",
    layout="wide", initial_sidebar_state="collapsed")
from layout import init_layout

t = init_layout(active_page="prediction")

import plotly.graph_objects as go
import pandas as pd
import numpy as np
import joblib
import os
import warnings

warnings.filterwarnings("ignore")

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# -------------------- STYLES --------------------
st.markdown(f"""
<style>
.stApp {{ background-color: {t['bg_page']}; color: {t['text_primary']}; }}
h1, h2, h3, h4 {{ color: {t['text_primary']} !important; -webkit-text-fill-color: {t['text_primary']} !important; }}
h1 a, h2 a, h3 a, h4 a {{ display: none !important; }}
label {{ color: {t['text_muted']} !important; font-weight: 500; }}
div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div {{
    background-color: {t['metric_card_bg']} !important;
    border-radius: 8px;
    border: 1px solid {t['border_radio']};
}}
input, textarea {{
    color: {t['text_primary']} !important;
    background: transparent !important;
    border: none !important;
}}
input::placeholder {{ color: {t['text_muted']} !important; opacity: 0.6; }}
div[data-baseweb="select"] * {{ color: {t['text_primary']} !important; }}
div[data-baseweb="input"] > div:focus-within,
div[data-baseweb="select"] > div:focus-within {{
    border: 1px solid #3B82F6 !important;
    box-shadow: 0 0 8px #3B82F6 !important;
}}
.stButton > button {{
    background-color: #2563EB; color: white;
    border-radius: 8px; border: none; transition: all 0.3s ease;
}}
.stButton > button:hover, .stButton > button:focus {{
    background-color: #1D4ED8;
    box-shadow: 0 0 12px #3B82F6, 0 0 24px #60A5FA;
}}
.stError {{ background-color: #7F1D1D !important; color: #FCA5A5 !important; }}
header[data-testid="stHeader"] {{ display: none !important; }}
#MainMenu {{ display: none !important; }}
footer {{ display: none !important; }}
.stDeployButton {{ display: none !important; }}
[data-testid="stToolbar"] {{ display: none !important; }}
.block-container {{ padding-top: 2rem !important; }}
[data-baseweb="popover"], [role="listbox"] {{
    background: {t['metric_card_bg']} !important;
    border: 1px solid {t['border_radio']} !important;
}}
[role="option"] {{ color: {t['text_primary']} !important; background: {t['metric_card_bg']} !important; }}
[role="option"]:hover {{ background: #2563eb !important; color: white !important; }}
</style>
""", unsafe_allow_html=True)


# -------------------- LOAD DATA --------------------
@st.cache_data
def load_data():
    df = pd.read_csv(os.path.join(BASE_DIR, "datas", "crime_fact.csv"))
    df["region_type"] = df["region_type"].str.strip().str.upper()
    df["region_name"] = df["region_name"].str.strip().str.title()
    df["crime_head"]  = df["crime_head"].str.strip().str.title()
    df["year"]        = pd.to_numeric(df["year"], errors="coerce")
    df["cases"]       = pd.to_numeric(df["cases"], errors="coerce").fillna(0)
    df["_key"] = df["region_name"].str.replace(" ", "", regex=False).str.lower()
    key_map = (
        df[["_key", "region_name"]].drop_duplicates()
        .sort_values("region_name", key=lambda s: s.str.len(), ascending=False)
        .drop_duplicates(subset="_key")
        .set_index("_key")["region_name"]
    )
    df["region_name"] = df["_key"].map(key_map)
    df.drop(columns=["_key"], inplace=True)
    return df


# -------------------- LOAD MODEL --------------------
@st.cache_resource
def load_model():
    MODEL_NAME = "crime_rf_model.pkl"
    for path in [
        os.path.join(BASE_DIR, "model", MODEL_NAME),
        os.path.join(BASE_DIR, MODEL_NAME),
        os.path.join(BASE_DIR, "datas", MODEL_NAME),
        os.path.join(os.path.dirname(__file__), MODEL_NAME),
    ]:
        if os.path.exists(path):
            try:
                return joblib.load(path)
            except Exception as e:
                st.warning(f"Model load failed: {e}. Using ARIMA fallback.")
                return None
    return None


# -------------------- ARIMA --------------------
def run_arima(series, steps):
    vals = series.values.astype(float)

    def _linear(vals, steps):
        x = np.arange(len(vals))
        m, b = (np.polyfit(x, vals, 1) if len(x) >= 2 else (0, float(vals[-1])))
        fx = np.arange(len(vals), len(vals) + steps)
        fc = m * fx + b
        return np.maximum(fc, 0), np.maximum(fc * 0.85, 0), np.maximum(fc * 1.15, 0)

    try:
        from statsmodels.tsa.arima.model import ARIMA
        best_aic, best_result = np.inf, None
        for order in [(1,1,1),(0,1,1),(1,1,0),(2,1,1),(1,2,1),(0,2,1)]:
            try:
                fit = ARIMA(vals, order=order).fit()
                if fit.aic < best_aic:
                    best_aic    = fit.aic
                    fc_obj      = fit.get_forecast(steps=steps)
                    fc_mean     = np.array(fc_obj.predicted_mean)
                    ci          = fc_obj.conf_int(alpha=0.2)
                    best_result = (fc_mean,
                                   np.array(ci.iloc[:, 0].values),
                                   np.array(ci.iloc[:, 1].values))
            except Exception:
                continue
        if best_result is not None:
            return best_result
    except ImportError:
        pass

    try:
        from statsmodels.tsa.holtwinters import ExponentialSmoothing
        fit = ExponentialSmoothing(vals, trend="add").fit()
        fc  = np.array(fit.forecast(steps))
        return fc, fc * 0.85, fc * 1.15
    except Exception:
        pass

    return _linear(vals, steps)


# -------------------- FORECAST from hist_df only --------------------
def forecast_from_hist(hist_df, prediction, yr, steps=5):
    """
    Uses ONLY same region + same crime (hist_df).
    3+ years  → ARIMA
    2 years   → linear trend from those 2 points
    1 year    → flat (single value, no direction assumption)
    0 years   → flat prediction value
    """
    n = len(hist_df)

    if n >= 3:
        fc_vals, _, _ = run_arima(hist_df, steps)
        return np.maximum(fc_vals, 0), "ARIMA Forecast", True

    if n == 2:
        y  = hist_df.values.astype(float)
        m  = y[1] - y[0]
        fc_vals = np.array([max(y[-1] + m * (i + 1), 0) for i in range(steps)])
        return fc_vals, "Linear Forecast (2-yr trend)", False

    if n == 1:
        base    = float(hist_df.iloc[0]) if float(hist_df.iloc[0]) > 0 else float(prediction)
        fc_vals = np.full(steps, base)
        return fc_vals, "Flat Forecast (1-yr data)", False

    # n == 0
    base    = float(prediction) if prediction > 0 else 1.0
    fc_vals = np.full(steps, base)
    return fc_vals, "Flat Forecast (prediction value)", False


# ==================== APP ====================
df    = load_data()
model = load_model()

st.markdown(
    f"<div style='text-align:center;margin-bottom:6px;font-size:1.8rem;font-weight:800;"
    f"color:{t['text_primary']};-webkit-text-fill-color:{t['text_primary']};'>🔮 Crime Prediction</div>"
    f"<p style='text-align:center;color:{t['text_muted']};margin-bottom:28px;font-size:14px;'>"
    "Enter details below to predict crime count and forecast future trends</p>",
    unsafe_allow_html=True
)

_, card_col, _ = st.columns([1, 2, 1])

with card_col:
    year = st.text_input("Enter Year", placeholder="e.g. 2025")

    region_type_list = ["Select"] + sorted(df["region_type"].drop_duplicates())
    region_type = st.selectbox("Region Type", region_type_list)

    if region_type != "Select":
        filtered_regions = (
            df[df["region_type"] == region_type]["region_name"]
            .drop_duplicates().sort_values()
        )
        region_name_list = ["Select"] + list(filtered_regions)
    else:
        region_name_list = ["Select"]

    region_name = st.selectbox("Region Name", region_name_list)

    crime_head_list = ["Select"] + sorted(df["crime_head"].drop_duplicates())
    crime_head = st.selectbox("Crime Head", crime_head_list)

    predict_clicked = st.button("Predict Crime", use_container_width=True)


# -------------------- PREDICT --------------------
if predict_clicked:

    if (year.isdigit()
            and region_type != "Select"
            and region_name != "Select"
            and crime_head != "Select"):

        yr = int(year)

        # Same region + same crime historical data
        hist_df = (
            df[
                (df["region_type"] == region_type) &
                (df["region_name"] == region_name) &
                (df["crime_head"]  == crime_head)
            ]
            .groupby("year")["cases"].sum().sort_index()
        )

        # ── MODEL PREDICTION ──
        input_data = pd.DataFrame([{
            "year":        yr,
            "region_type": region_type,
            "region_name": region_name,
            "crime_head":  crime_head
        }])

        if model is not None:
            prediction = int(model.predict(input_data)[0])
        else:
            if len(hist_df) >= 2:
                steps_needed = max(1, yr - int(hist_df.index.max()))
                fc, _, _ = run_arima(hist_df, steps_needed)
                prediction = max(0, int(fc[-1]))
            else:
                prediction = int(hist_df.sum()) if not hist_df.empty else 0

        # ── RESULT CARD ──
        st.markdown(f"""
        <div style='background:{t['metric_card_bg']};border-radius:12px;
            padding:18px;margin-top:15px;border:1px solid {t['border_radio']};color:{t['text_primary']};'>
            ✅ <b>Prediction Result</b><br><br>
            Predicted Crime Count in <b>{region_name}</b> for <b>{year}</b> is:
            <span style='font-size:26px;color:#60A5FA;font-weight:700;'>{prediction:,}</span>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("### 📈 Time Series Forecast — Next 5 Years")

        # ── FORECAST ──
        steps        = 5
        last_data_yr = int(hist_df.index.max()) if not hist_df.empty else yr
        future_years = list(range(last_data_yr + 1, last_data_yr + 1 + steps))

        fc_vals, forecast_label, used_arima = forecast_from_hist(
            hist_df, prediction, yr, steps
        )
        fc_vals = np.maximum(fc_vals, 0)

        # ── CHART ──
        fig = go.Figure()

        if not hist_df.empty:
            fig.add_trace(go.Scatter(
                x=hist_df.index.tolist(),
                y=hist_df.values.tolist(),
                mode="lines+markers",
                name="Actual",
                line=dict(color="#60A5FA", width=2.5),
                marker=dict(size=6)
            ))
            fig.add_trace(go.Scatter(
                x=[last_data_yr, future_years[0]],
                y=[float(hist_df.iloc[-1]), float(fc_vals[0])],
                mode="lines",
                line=dict(color="#F59E0B", width=1.5, dash="dot"),
                showlegend=False
            ))
        else:
            # No history → prediction year as anchor
            fig.add_trace(go.Scatter(
                x=[yr], y=[float(prediction)],
                mode="markers", name="Predicted (Base)",
                marker=dict(size=10, color="#60A5FA", symbol="circle")
            ))
            fig.add_trace(go.Scatter(
                x=[yr, future_years[0]],
                y=[float(prediction), float(fc_vals[0])],
                mode="lines",
                line=dict(color="#F59E0B", width=1.5, dash="dot"),
                showlegend=False
            ))

        fig.add_trace(go.Scatter(
            x=future_years,
            y=[int(v) for v in fc_vals],
            mode="lines+markers",
            name=forecast_label,
            line=dict(color="#F59E0B", width=2.5, dash="dash"),
            marker=dict(size=7, symbol="diamond")
        ))

        fig.add_vline(
            x=last_data_yr + 0.5,
            line_dash="dot",
            line_color="rgba(255,255,255,0.3)",
            annotation_text="Forecast →",
            annotation_font_color="rgba(255,255,255,0.5)"
        )

        if not used_arima:
            note = (
                "⚠️ Limited historical data — using available trend for forecast"
                if len(hist_df) > 0
                else "⚠️ No historical data — forecast based on predicted value"
            )
            fig.add_annotation(
                text=note, xref="paper", yref="paper",
                x=0.5, y=1.09, showarrow=False,
                font=dict(size=12, color="#F59E0B"), align="center"
            )

        fig.update_layout(
            paper_bgcolor=t["plot_paper"], plot_bgcolor=t["plot_bg"],
            font=dict(color=t["plot_font"]),
            xaxis=dict(gridcolor=t["plot_grid"], title="Year", tickmode="linear", dtick=1,
                      tickfont=dict(color=t["plot_font"]),
                      title_font=dict(color=t["plot_font"]),  ),
            yaxis=dict(gridcolor=t["plot_grid"], title="Cases",
                   tickfont=dict(color=t["plot_font"]),
                   title_font=dict(color=t["plot_font"]), ),
            legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=t["plot_font"])),
            margin=dict(l=10, r=10, t=45, b=10)
        )
        st.plotly_chart(fig, use_container_width=True)

        # ── FUTURE TABLE ──
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("### 🚨 Future Occurrence Forecast")

        rows = [{"Year": int(y), "Predicted Cases": int(v)}
                for y, v in zip(future_years, fc_vals)]

        preds      = [r["Predicted Cases"] for r in rows]
        p33        = float(np.percentile(preds, 33))
        p66        = float(np.percentile(preds, 66))
        peak_row   = max(rows, key=lambda r: r["Predicted Cases"])
        trend_diff = float(fc_vals[-1]) - float(fc_vals[0])

        if trend_diff > float(fc_vals[0]) * 0.05:
            trend_txt, trend_color = "📈 Increasing", "#EF4444"
        elif trend_diff < -float(fc_vals[0]) * 0.05:
            trend_txt, trend_color = "📉 Decreasing", "#22C55E"
        else:
            trend_txt, trend_color = "➡️ Stable", "#F59E0B"

        table_rows = ""
        for r in rows:
            val = r["Predicted Cases"]
            if val >= p66:
                badge = "<span style='color:#EF4444;font-weight:700;'>🔴 High</span>"
            elif val >= p33:
                badge = "<span style='color:#F59E0B;font-weight:700;'>🟡 Moderate</span>"
            else:
                badge = "<span style='color:#22C55E;font-weight:700;'>🟢 Low</span>"
            table_rows += (
                f"<tr style='border-bottom:1px solid {t['border_radio']};'>"
                f"<td style='padding:9px 14px;font-weight:600;color:{t['text_primary']};'>{r['Year']}</td>"
                f"<td style='padding:9px 14px;text-align:right;color:#60A5FA;font-weight:700;font-size:15px;'>{r['Predicted Cases']:,}</td>"
                f"<td style='padding:9px 14px;text-align:center;'>{badge}</td></tr>"
            )

        st.markdown(
            f'<div style="background:{t["metric_card_bg"]};border-radius:14px;padding:26px 30px;'
            f'border:1px solid {t["border_radio"]};color:{t["text_primary"]};">'
            f'<div style="margin-bottom:16px;">'
            f'<span style="font-size:12px;color:#93C5FD;text-transform:uppercase;letter-spacing:0.07em;">Region &amp; Crime</span><br>'
            f'<span style="font-size:19px;font-weight:700;color:{t["text_primary"]};">'
            f'{region_name} &nbsp;&middot;&nbsp; {crime_head}</span></div>'
            f'<div style="display:flex;gap:48px;flex-wrap:wrap;padding-bottom:16px;margin-bottom:16px;'
            f'border-bottom:1px solid {t["border_radio"]};">'
            f'<div><div style="font-size:11px;color:#93C5FD;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:4px;">Overall Trend</div>'
            f'<div style="font-size:15px;font-weight:600;color:{trend_color};">{trend_txt}</div></div>'
            f'<div><div style="font-size:11px;color:#93C5FD;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:4px;">Peak Year</div>'
            f'<div style="font-size:15px;font-weight:600;color:#F59E0B;">{peak_row["Year"]} — {peak_row["Predicted Cases"]:,} cases</div></div>'
            f'<div><div style="font-size:11px;color:#93C5FD;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:4px;">Forecast Period</div>'
            f'<div style="font-size:15px;font-weight:600;color:{t["text_primary"]};">{future_years[0]} – {future_years[-1]}</div></div></div>'
            f"<table style='width:100%;border-collapse:collapse;font-size:14px;'>"
            f"<thead><tr style='color:#93C5FD;border-bottom:1px solid {t['border_radio']};"
            f"font-size:12px;text-transform:uppercase;letter-spacing:0.05em;'>"
            "<th style='text-align:left;padding:8px 14px;'>Year</th>"
            "<th style='text-align:right;padding:8px 14px;'>Predicted Cases</th>"
            "<th style='text-align:center;padding:8px 14px;'>Risk Level</th>"
            f"</tr></thead><tbody>{table_rows}</tbody></table></div>",
            unsafe_allow_html=True
        )

    else:
        st.error("Please select all fields")