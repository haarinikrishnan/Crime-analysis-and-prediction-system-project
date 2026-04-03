import streamlit as st
st.set_page_config(
  page_title="Crime Analysis Dashboard",
  layout="wide")
from layout import init_layout
import joblib
import re
import os
import pandas as pd

t = init_layout(active_page="classifier")

# -------------------------------------------------
# CSS — theme-aware (only color values changed)
# -------------------------------------------------
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}

html, body, [data-testid="stAppViewContainer"] {{
  font-family: 'Inter', sans-serif;
  background: {t["bg_page"]};
  color: {t["text_primary"]};
}}

[data-testid="stAppViewContainer"] {{
  background:
    radial-gradient(circle at top right, rgba(59,130,246,0.10), transparent 40%),
    radial-gradient(circle at bottom left, rgba(147,51,234,0.10), transparent 40%),
    {t["bg_page"]};
}}

.block-container {{
  padding: 40px 40px 60px 40px !important;
  max-width: 100% !important;
}}

.nlp-card {{
  background: {t["metric_card_bg"]};
  padding: 28px 30px 24px;
  border-radius: 18px;
  border: 1px solid {t["border_radio"]};
  box-shadow: 0 0 30px rgba(0,0,0,0.3);
  margin-bottom: 0;
}}
.nlp-card-title {{
  font-size: 22px;
  font-weight: 700;
  color: {t["text_primary"]};
  display: flex;
  align-items: center;
  gap: 10px;
}}

.stTextArea textarea {{
  background: {t["bg_page"]} !important;
  border: 1px solid {t["border_radio"]} !important;
  border-radius: 10px !important;
  color: {t["text_primary"]} !important;
  font-family: 'Inter', sans-serif !important;
  font-size: 14px !important;
  padding: 14px !important;
  line-height: 1.6 !important;
  transition: border-color .2s, box-shadow .2s !important;
}}
.stTextArea textarea::placeholder {{ color: {t["text_muted"]} !important; opacity: 0.6; }}
.stTextArea textarea:focus {{
  border-color: rgba(59,130,246,0.55) !important;
  box-shadow: 0 0 0 3px rgba(59,130,246,0.08) !important;
  outline: none !important;
}}

.stButton > button,
.stButton > button:focus,
.stButton > button:hover,
.stButton > button:active {{
  background: linear-gradient(135deg, #2563eb 60%, rgba(124,58,237,0.6)) !important;
  color: white !important;
  border: none !important;
  border-radius: 10px !important;
  height: 46px !important;
  padding: 0 30px !important;
  font-family: 'Inter', sans-serif !important;
  font-size: 14px !important;
  font-weight: 600 !important;
  cursor: pointer !important;
  box-shadow: 0 4px 18px rgba(59,130,246,0.35) !important;
  width: auto !important;
  display: inline-flex !important;
  align-items: center !important;
  visibility: visible !important;
  opacity: 1 !important;
}}
.stButton > button:hover {{
  opacity: .93 !important;
  box-shadow: 0 0 20px rgba(59,130,246,0.6), 0 0 40px rgba(59,130,246,0.3) !important;
  transform: translateY(-1px) !important;
}}
.stButton {{ margin-top: 14px !important; }}

.result {{
  background: {t["metric_card_bg"]};
  padding: 22px 24px;
  border-radius: 12px;
  margin-top: 20px;
  border-left: 4px solid #3b82f6;
  box-shadow: 0 2px 20px rgba(0,0,0,0.15);
}}
.result-title {{
  font-size: 12px;
  font-weight: 600;
  letter-spacing: .08em;
  text-transform: uppercase;
  color: #3b82f6;
  margin-bottom: 14px;
}}
.result-row {{
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 9px 0;
  border-bottom: 1px solid {t["border_radio"]};
  font-size: 14px;
}}
.result-row:last-child {{ border-bottom: none; padding-bottom: 0; }}
.result-label {{ color: {t["text_muted"]}; font-weight: 500; min-width: 120px; }}
.result-value {{ color: {t["text_primary"]}; font-weight: 600; }}

.msg-box {{
  background: rgba(245,158,11,0.08);
  border: 1px solid rgba(245,158,11,0.28);
  border-radius: 10px;
  padding: 13px 18px;
  margin-top: 16px;
  color: #fbbf24;
  font-size: 13.5px;
  line-height: 1.5;
}}
.msg-box.error {{
  background: rgba(239,68,68,0.08);
  border-color: rgba(239,68,68,0.28);
  color: #f87171;
}}
</style>
""", unsafe_allow_html=True)

# -------------------------------------------------
# LOAD MODEL — @st.cache_resource
# ஒரே ஒரு தடவை மட்டும் load ஆகும்
# page switch பண்ணும் போது திரும்ப load ஆகாது
# -------------------------------------------------
@st.cache_resource
def load_model():
    for p in ["../model/crime_nlp_model.pkl", "model/crime_nlp_model.pkl", "crime_nlp_model.pkl"]:
        if os.path.exists(p):
            try:
                return joblib.load(p), None
            except Exception as e:
                return None, str(e)
    return None, "Model file not found. Place crime_nlp_model.pkl in the model/ folder."

model, model_err = load_model()

# -------------------------------------------------
# IPC DATA — load from CSV (datas/ folder)
# -------------------------------------------------
@st.cache_data
def load_ipc_data():
    for p in ["../datas/ipc_law_mapping.csv", "datas/ipc_law_mapping.csv"]:
        if os.path.exists(p):
            try:
                df = pd.read_csv(p)
                return {
                    row["crime_head"].lower(): (
                        row["crime_head"],
                        row["ipc_section"],
                        row["law_name"],
                        row["punishment"]
                    )
                    for _, row in df.iterrows()
                }, None
            except Exception as e:
                return {}, str(e)
    return {}, "IPC CSV not found in datas/ folder."

ipc_dict, ipc_err = load_ipc_data()

if ipc_err:
    st.markdown(f'<div class="msg-box error">⚠️ &nbsp;{ipc_err}</div>', unsafe_allow_html=True)

def lookup_ipc(pred_label):
    pred = pred_label.lower().strip()
    for key, row in ipc_dict.items():
        if key in pred or pred in key:
            return row
    pred_tokens = set(re.split(r"[\s/&,]+", pred))
    for key, row in ipc_dict.items():
        if pred_tokens & set(re.split(r"[\s/&,]+", key)):
            return row
    return None

# -------------------------------------------------
# MAIN UI
# -------------------------------------------------
st.markdown("""
<div class="nlp-card">
  <div class="nlp-card-title">🧠 Crime Classification using NLP</div>
</div>
""", unsafe_allow_html=True)

if model_err:
    st.markdown(f'<div class="msg-box error">❌ &nbsp;{model_err}</div>', unsafe_allow_html=True)

text = st.text_area(
    label="crime_desc",
    placeholder="Describe the crime incident here…",
    height=180,
    label_visibility="collapsed",
)

predict_clicked = st.button("🔍  Predict Crime")

# -------------------------------------------------
# RESULT
# -------------------------------------------------
if predict_clicked:
    if not text.strip():
        st.markdown('<div class="msg-box">⚠️ &nbsp;Please enter a crime description before predicting.</div>', unsafe_allow_html=True)
    elif model is None:
        st.markdown('<div class="msg-box error">❌ &nbsp;Cannot classify — model is not loaded.</div>', unsafe_allow_html=True)
    else:
        try:
            pred  = model.predict([text.strip()])[0]
            match = lookup_ipc(str(pred))
            if match:
                crime, ipc, law, punishment = match
                st.markdown(f"""
                <div class="result">
                  <div class="result-title">✅ Classification Result</div>
                  <div class="result-row">
                    <span class="result-label">Crime</span>
                    <span class="result-value">{crime}</span>
                  </div>
                  <div class="result-row">
                    <span class="result-label">IPC Section</span>
                    <span class="result-value">{ipc}</span>
                  </div>
                 
                  <div class="result-row">
                    <span class="result-label">Punishment</span>
                    <span class="result-value">{punishment}</span>
                  </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="msg-box">⚠️ &nbsp;No IPC match found for: <strong>"{pred}"</strong>. Try rephrasing the description.</div>', unsafe_allow_html=True)
        except Exception as e:
            st.markdown(f'<div class="msg-box error">❌ &nbsp;Prediction failed: {e}</div>', unsafe_allow_html=True)