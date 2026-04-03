import streamlit as st
st.set_page_config(
    page_title="Crime Analysis Dashboard",
    layout="wide")
from layout import init_layout

t = init_layout(active_page="insights")  
import os
import streamlit as st
import pandas as pd

# ── Column aliases ───────────────────────────────────────────────
YEAR_COL   = "year"
REGION_COL = "region_name"
CRIME_COL  = "crime_head"
COUNT_COL  = "cases"
TYPE_COL   = "region_type"

# ── Auto-path resolution ─────────────────────────────────────────
_THIS_DIR    = os.path.dirname(os.path.abspath(__file__))
_DEFAULT_CSV = os.path.join(_THIS_DIR, "..", "datas", "crime_fact.csv")


# ════════════════════════════════════════════════════════════════
#  INLINE STYLE TOKENS
# ════════════════════════════════════════════════════════════════
def _get_card_style():
    return (
        f"background:{t['metric_card_bg']};"
        f"border:1px solid {t['border_radio']};"
        "border-radius:16px;"
        "padding:1.5rem 1.75rem 1.5rem 2rem;"
        "margin-bottom:1.2rem;"
        "box-shadow:0 0 22px rgba(56,189,248,0.07),0 4px 28px rgba(0,0,0,0.15);"
        "position:relative;overflow:hidden;"
    )

_ACCENT = {
    "trend":   "linear-gradient(180deg,#38bdf8,#0ea5e9)",
    "region":  "linear-gradient(180deg,#a78bfa,#7c3aed)",
    "conc":    "linear-gradient(180deg,#34d399,#059669)",
    "summary": "linear-gradient(180deg,#fb923c,#ea580c)",
    "safety":  "linear-gradient(180deg,#f472b6,#db2777)",
    "mix":     "linear-gradient(180deg,#fbbf24,#d97706)",
    "compare": "linear-gradient(180deg,#60a5fa,#2563eb)",
}

_CRIME_COLORS = {
    "Theft":                    "#38bdf8",
    "Cheating":                 "#a78bfa",
    "Kidnapping & Abduction":   "#fb923c",
    "Murder":                   "#f87171",
    "Rape":                     "#f472b6",
    "Robbery":                  "#fbbf24",
    "Riots":                    "#34d399",
    "Forgery":                  "#818cf8",
    "Criminal Breach of Trust": "#6ee7b7",
    "Criminal Trespass/Burglary":"#93c5fd",
    "Arson":                    "#fca5a5",
    "Dowry Deaths":             "#c4b5fd",
    "Grievous Hurt":            "#86efac",
    "Counterfeiting":           "#fde68a",
}


# ════════════════════════════════════════════════════════════════
#  HTML PRIMITIVES
# ════════════════════════════════════════════════════════════════

def _card(key, body):
    bar = (
        '<div style="position:absolute;top:0;left:0;width:4px;height:100%;'
        'border-radius:16px 0 0 16px;background:' + _ACCENT[key] + '"></div>'
    )
    return '<div style="' + _get_card_style() + '">' + bar + '<div style="margin-left:0.2rem">' + body + '</div></div>'


def _hdr(icon, title):
    return (
        '<div style="display:flex;align-items:center;gap:0.65rem;margin-bottom:1rem">'
        '<span style="font-size:1.3rem;line-height:1">' + icon + '</span>'
        '<span style="font-size:0.82rem;font-weight:700;letter-spacing:0.04em;'
        'color:#e2e8f0">' + title + '</span>'
        '</div>'
    )


def _hr():
    return f'<div style="border-top:1px solid {t["border_radio"]};margin:0.65rem 0 0.95rem"></div>'


def _lbl(label_text):
    return (
        f'<p style="font-size:0.65rem;font-weight:700;letter-spacing:0.09em;'
        f'text-transform:uppercase;color:{t["text_muted"]};margin:0 0 0.42rem">' + label_text + '</p>'
    )


def _note(html):
    return (
        f'<p style="font-size:0.81rem;color:{t["text_muted"]};line-height:1.72;margin:0.65rem 0 0">'
        + html + '</p>'
    )


def _para(html, last=False):
    m = "0" if last else "0 0 0.8rem"
    return (
        f'<p style="font-size:0.87rem;color:{t["text_primary"]};line-height:1.82;margin:' + m + ';'
        'padding-left:0.8rem;border-left:2px solid rgba(251,146,60,0.4)">' + html + '</p>'
    )


def _stat_box(label, value, color=None):
    if color is None: color = t["text_primary"]
    return (
        f'<div style="background:{t["bg_radio"]};'
        f'border:1px solid {t["border_radio"]};'
        'border-radius:10px;padding:0.65rem 0.85rem;text-align:center">'
        f'<div style="font-size:0.6rem;color:{t["text_primary"]};text-transform:uppercase;'
        'letter-spacing:0.09em;margin-bottom:0.2rem">' + label + '</div>'
        '<div style="font-size:1.05rem;font-weight:800;color:' + color + '">' + value + '</div>'
        '</div>'
    )


def _pill(text, bg, border, color):
    return (
        '<span style="display:inline-flex;align-items:center;'
        'font-size:0.68rem;font-weight:700;border-radius:99px;'
        'padding:0.15rem 0.58rem;margin:0.15rem 0.15rem 0 0;'
        'background:' + bg + ';border:1px solid ' + border + ';color:' + color + '">'
        + text + '</span>'
    )


def _bar_row(label, value, max_val, color, pct_label, sub=""):
    w = str(round(value / max_val * 100, 1)) if max_val else "0"
    return (
        '<div style="margin-bottom:0.72rem">'
        '<div style="display:flex;justify-content:space-between;'
        'font-size:0.78rem;margin-bottom:0.24rem">'
        f'<span style="font-weight:600;color:{t["text_primary"]}">' + label + '</span>'
        '<span style="color:' + color + ';font-weight:700">' + pct_label +
        ('<span style="color:#475569;font-weight:400;font-size:0.7rem"> (' + sub + ')</span>' if sub else '') +
        '</span></div>'
        '<div style="background:rgba(255,255,255,0.05);border-radius:99px;'
        'height:6px;overflow:hidden">'
        '<div style="width:' + w + '%;height:100%;border-radius:99px;'
        'background:' + color + '"></div>'
        '</div></div>'
    )


# ════════════════════════════════════════════════════════════════
#  DATA HELPERS
# ════════════════════════════════════════════════════════════════

def _filter(df, rtype):
    return df[df[TYPE_COL] == rtype].copy()


def _yoy_pills(df):
    yearly = df.groupby(YEAR_COL)[COUNT_COL].sum().sort_index()
    yoy    = (yearly.pct_change() * 100).round(1).dropna()
    pills  = ""
    for yr, val in yoy.items():
        v   = float(val)
        bg  = "rgba(248,113,113,0.12)" if v > 0 else "rgba(52,211,153,0.12)"
        brd = "rgba(248,113,113,0.35)" if v > 0 else "rgba(52,211,153,0.35)"
        fc  = "#f87171" if v > 0 else "#34d399"
        a   = "&#8593;" if v > 0 else "&#8595;"
        pills += _pill(str(int(yr)) + " " + a + str(abs(v)) + "%", bg, brd, fc)
    return pills, yearly, yoy


def _trend_data(df):
    _, yearly, yoy = _yoy_pills(df)
    yrs = sorted(yearly.index.tolist())
    ly, py = yrs[-1], yrs[-2]
    lv, pv = float(yearly[ly]), float(yearly[py])
    chg  = round((lv - pv) / pv * 100, 1) if pv else 0
    cagr = round(((lv / float(yearly[yrs[0]])) ** (1 / (len(yrs) - 1)) - 1) * 100, 1)
    return {
        "yearly": yearly, "yoy": yoy, "yrs": yrs,
        "ly": int(ly), "py": int(py),
        "lv": int(lv), "pv": int(pv),
        "chg": chg, "cagr": cagr,
        "peak": int(yearly.idxmax()), "low": int(yearly.idxmin()),
    }


def _dom_crime(df, top_n):
    rt   = df.groupby(REGION_COL)[COUNT_COL].sum()
    tops = rt.nlargest(top_n).index.tolist()
    piv  = df[df[REGION_COL].isin(tops)].groupby([REGION_COL, CRIME_COL])[COUNT_COL].sum().reset_index()
    dom  = piv.loc[piv.groupby(REGION_COL)[COUNT_COL].idxmax()]
    dom  = dom.merge(rt.reset_index().rename(columns={COUNT_COL: "total"}), on=REGION_COL)
    dom["dom_pct"] = (dom[COUNT_COL] / dom["total"] * 100).round(1)
    return dom.sort_values("total", ascending=False).reset_index(drop=True)


def _conc(df, top_n=5):
    rt    = df.groupby(REGION_COL)[COUNT_COL].sum()
    grand = float(rt.sum())
    topN  = rt.nlargest(top_n)
    pct   = round(topN.sum() / grand * 100, 1)
    rows  = [{"r": str(r), "v": int(v), "p": round(v / grand * 100, 1)} for r, v in topN.items()]
    return {"pct": pct, "grand": int(grand), "rows": rows, "top_n": top_n}


def _crime_mix(df, region):
    sub   = df[df[REGION_COL] == region].groupby(CRIME_COL)[COUNT_COL].sum().sort_values(ascending=False)
    total = sub.sum()
    return [{"crime": str(c), "v": int(v), "pct": round(v / total * 100, 1)} for c, v in sub.items()], int(total)


def _safety_rank(df):
    rt = df.groupby(REGION_COL)[COUNT_COL].sum().sort_values()
    return rt


# ════════════════════════════════════════════════════════════════
#  SHARED SECTION RENDERERS
# ════════════════════════════════════════════════════════════════

def _render_trend(df, level="State"):
    td  = _trend_data(df)
    _, yearly, yoy = _yoy_pills(df)
    clr = "#f87171" if td["chg"] > 0 else "#34d399"
    cclr= "#f87171" if td["cagr"] > 0 else "#34d399"
    arw = "&#8593;" if td["chg"] > 0 else "&#8595;"
    wrd = "increase" if td["chg"] > 0 else "decrease"

    pills = ""
    # 2015 base year — show total cases, no % (no previous year to compare)
    base_yr  = td["yrs"][0]
    base_val = int(td["yearly"][base_yr])
    pills += _pill(
        str(int(base_yr)) + " • " + f'{base_val:,}',
        "rgba(100,116,139,0.12)",
        "rgba(100,116,139,0.3)",
        "#64748b"
    )
    for yr, val in td["yoy"].items():
        v   = float(val)
        bg  = "rgba(248,113,113,0.12)" if v > 0 else "rgba(52,211,153,0.12)"
        brd = "rgba(248,113,113,0.35)" if v > 0 else "rgba(52,211,153,0.35)"
        fc  = "#f87171" if v > 0 else "#34d399"
        a   = "&#8593;" if v > 0 else "&#8595;"
        pills += _pill(str(int(yr)) + " " + a + str(abs(v)) + "%", bg, brd, fc)

    stats = (
        '<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:0.55rem;margin-bottom:1.1rem">'
        + _stat_box("Avg Growth", str(td["cagr"]) + "%", cclr)
        + _stat_box("Peak Year", str(td["peak"]))
        + _stat_box("Lowest Year", str(td["low"]))
        + '</div>'
    )

    explain = (
        level + '-level crimes grew at an average rate of <b style="color:#e2e8f0">' + str(td["cagr"]) + '%</b> per year '
        '(2015–2023). Latest year shows '
        '<b style="color:' + clr + '">' + str(abs(td["chg"])) + '% ' + wrd + '</b>: '
        + f'{td["pv"]:,}' + ' (' + str(td["py"]) + ') &rarr; '
        + f'{td["lv"]:,}' + ' (' + str(td["ly"]) + '). '
        'Year-to-year swings partly reflect NCRB reporting expansions.'
    )

    body = (
        _hdr("&#128200;", "Trend Change · 2015 – 2023")
        + '<div style="font-size:1.55rem;font-weight:800;color:' + clr + ';'
          'line-height:1.15;margin-bottom:0.22rem">'
        + arw + ' ' + str(abs(td["chg"])) + '% ' + wrd + '</div>'
        + f'<div style="font-size:0.8rem;color:{t["text_primary"]};margin-bottom:1rem">'
        + str(td["py"]) + ' &rarr; ' + str(td["ly"])
        + ' &nbsp;&middot;&nbsp; '
        + f'{td["pv"]:,}' + ' &rarr; ' + f'{td["lv"]:,}' + ' cases'
        + '</div>'
        + stats
        + _lbl("Year-on-Year % Change")
        + '<div style="margin-bottom:1.1rem">' + pills + '</div>'
        + _hr()
        + _note(explain)
    )
    st.markdown(_card("trend", body), unsafe_allow_html=True)


def _render_region_table(df, top_n, level="State"):
    dom = _dom_crime(df, top_n)
    th  = (
        "font-size:0.62rem;font-weight:700;text-transform:uppercase;"
        "letter-spacing:0.08em;color:#475569;padding:0 0.4rem 0.55rem;text-align:left;"
    )
    tbl = (
        '<table style="width:100%;border-collapse:collapse">'
        '<thead><tr>'
        '<th style="' + th + 'width:26%">' + level + '</th>'
        '<th style="' + th + 'width:26%">Top Crime</th>'
        '<th style="' + th + 'width:26%">Crime Share</th>'
        '<th style="' + th + 'width:22%;text-align:right">Cases</th>'
        '</tr></thead><tbody>'
    )
    for i, row in dom.iterrows():
        bg  = "rgba(255,255,255,0.025)" if i % 2 == 0 else "transparent"
        bw  = str(min(float(row["dom_pct"]), 100))
        clr = _CRIME_COLORS.get(str(row[CRIME_COL]), "#94a3b8")
        tbl += (
            '<tr style="background:' + bg + ';'
            'border-bottom:1px solid rgba(255,255,255,0.04)">'

            f'<td style="padding:0.5rem 0.4rem;font-size:0.78rem;'
            f'font-weight:600;color:{t["text_primary"]}">' + str(row[REGION_COL]) + '</td>'

            '<td style="padding:0.5rem 0.4rem">'
            '<span style="font-size:0.7rem;background:rgba(124,58,237,0.18);'
            'color:#a78bfa;border:1px solid rgba(124,58,237,0.3);'
            'border-radius:20px;padding:0.12rem 0.55rem;font-weight:600;'
            'white-space:nowrap">' + str(row[CRIME_COL]) + '</span></td>'

            '<td style="padding:0.5rem 0.4rem">'
            '<div style="display:flex;align-items:center;gap:0.38rem">'
            '<div style="flex:1;background:rgba(255,255,255,0.06);'
            'border-radius:99px;height:5px;overflow:hidden">'
            '<div style="width:' + bw + '%;height:100%;border-radius:99px;'
            'background:' + clr + '"></div></div>'
            '<span style="font-size:0.7rem;color:' + clr + ';font-weight:700;'
            'min-width:32px">' + str(row["dom_pct"]) + '%</span>'
            '</div></td>'

            f'<td style="padding:0.5rem 0.4rem;font-size:0.76rem;'
            f'color:{t["text_muted"]};font-weight:600;text-align:right">'
            + f'{int(row["total"]):,}' + '</td></tr>'
        )
    tbl += '</tbody></table>'

    body = (
        _hdr("&#128270;", "Region vs Crime Pattern · Top " + str(top_n) + " " + level + "s")
        + '<div style="font-size:0.79rem;color:#64748b;margin-bottom:0.85rem">'
        'Dominant crime type &amp; its share of each ' + level.lower() + '\'s total caseload'
        '</div>'
        + tbl
        + _hr()
        + _note(
            '<b style="color:#e2e8f0">Theft dominates</b> nearly every ' + level.lower() + ', '
            'but cities show more diverse crime mixes — Mumbai (Cheating 16.6%), '
            'Bengaluru (Cheating 17.8%), Kochi &amp; Kozhikode where '
            '<b style="color:#a78bfa">Cheating overtakes Theft</b> as the top crime.'
        )
    )
    st.markdown(_card("region", body), unsafe_allow_html=True)


def _render_concentration(df, top_n=5, level="State"):
    conc = _conc(df, top_n)
    gf   = f'{conc["grand"]:,}'
    fill = str(min(conc["pct"], 100))
    rest = str(round(100 - conc["pct"], 1))
    mx   = conc["rows"][0]["v"]

    rbars = ""
    for r in conc["rows"]:
        bw = str(round(r["v"] / mx * 100, 1))
        rbars += _bar_row(r["r"], r["v"], mx, "#34d399", str(r["p"]) + "%", f'{r["v"]:,}')

    mbar = (
        '<div style="margin-bottom:1.2rem">'
        '<div style="display:flex;justify-content:space-between;'
        'font-size:0.7rem;color:#64748b;margin-bottom:0.32rem">'
        '<span>Top ' + str(top_n) + ' ' + level.lower() + 's</span>'
        '<span>Rest</span></div>'
        '<div style="background:rgba(255,255,255,0.05);border-radius:99px;'
        'height:9px;overflow:hidden">'
        '<div style="width:' + fill + '%;height:100%;border-radius:99px;'
        'background:linear-gradient(90deg,#34d399,#059669)"></div></div>'
        '<div style="display:flex;justify-content:space-between;'
        'font-size:0.72rem;margin-top:0.25rem">'
        '<span style="color:#34d399;font-weight:700">' + str(conc["pct"]) + '%</span>'
        '<span style="color:#64748b">' + rest + '%</span>'
        '</div></div>'
    )

    body = (
        _hdr("&#128202;", "Crime Concentration · Top " + str(top_n) + " " + level + "s")

        + '<div style="display:grid;grid-template-columns:auto 1fr;'
        'gap:1.2rem;align-items:center;margin-bottom:1.15rem">'
        '<div>'
        '<div style="font-size:2rem;font-weight:900;color:#34d399;line-height:1;margin-bottom:0.12rem">'
        + str(conc["pct"]) + '%</div>'
        '<div style="font-size:0.72rem;color:#64748b">of ' + gf + ' cases</div>'
        '<div style="font-size:0.65rem;color:#475569;margin-top:0.1rem">'
        'from ' + str(top_n) + ' ' + level.lower() + 's</div>'
        '</div>'
        + mbar +
        '</div>'

        + _lbl(level + " Breakdown")
        + rbars
        + _hr()
        + _note(
            'Top <b style="color:#e2e8f0">' + str(top_n) + ' ' + level.lower() + 's</b> = '
            '<b style="color:#34d399">' + str(conc["pct"]) + '%</b> of all ' + gf + ' cases. '
            + ('Delhi alone contributes ~60% of all city-level crime — '
               'driven almost entirely by Theft (94.7%).' if level == "City"
               else 'Delhi UT + Maharashtra = 20%+ of national state-level totals.')
        )
    )
    st.markdown(_card("conc", body), unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════
#  STATE-SPECIFIC SECTIONS
# ════════════════════════════════════════════════════════════════

def _render_state_summary(df):
    td     = _trend_data(df)
    top_r  = str(df.groupby(REGION_COL)[COUNT_COL].sum().idxmax())
    top_c  = str(df.groupby(CRIME_COL)[COUNT_COL].sum().idxmax())
    conc   = _conc(df, 5)
    chg    = td["chg"]
    clr    = "#f87171" if chg > 0 else "#34d399"
    wrd    = "increased" if chg > 0 else "decreased"

    cs = "display:inline-block;border-radius:10px;padding:0.8rem 0.95rem;text-align:center;flex:1;"
    chips = (
        '<div style="display:flex;gap:0.65rem;margin-bottom:1.2rem">'
        '<div style="' + cs + 'background:rgba(56,189,248,0.07);border:1px solid rgba(56,189,248,0.2)">'
        '<div style="font-size:0.6rem;text-transform:uppercase;letter-spacing:0.1em;color:#475569;margin-bottom:0.28rem">Top State</div>'
        '<div style="font-size:0.85rem;font-weight:800;color:#38bdf8">' + top_r + '</div></div>'
        '<div style="' + cs + 'background:rgba(167,139,250,0.07);border:1px solid rgba(167,139,250,0.2)">'
        '<div style="font-size:0.6rem;text-transform:uppercase;letter-spacing:0.1em;color:#475569;margin-bottom:0.28rem">Top Crime</div>'
        '<div style="font-size:0.85rem;font-weight:800;color:#a78bfa">' + top_c + '</div></div>'
        '<div style="' + cs + 'background:rgba(52,211,153,0.07);border:1px solid rgba(52,211,153,0.2)">'
        '<div style="font-size:0.6rem;text-transform:uppercase;letter-spacing:0.1em;color:#475569;margin-bottom:0.28rem">Latest Trend</div>'
        '<div style="font-size:0.85rem;font-weight:800;color:' + clr + '">' + str(abs(chg)) + '% ' + wrd + '</div></div>'
        '</div>'
    )
    body = (
        _hdr("&#129504;", "Summary")
        + chips + _hr()
        + _para(
            'Across <b style="color:#e2e8f0">36 states/UTs</b>, crime has grown at '
            '<b style="color:' + clr + '">' + str(td["cagr"]) + '% per year on average</b> since 2015. '
            '<b style="color:#38bdf8">' + top_r + '</b> leads all states, '
            'with <b style="color:#a78bfa">' + top_c + '</b> as the #1 offence nationally.'
        )
        + _para(
            'Crime is spatially concentrated: top <b style="color:#e2e8f0">5 states = '
            + str(conc["pct"]) + '%</b> of national cases. '
            'Most states show Theft as dominant (43–95% of local caseload), '
            'though diverse states like Telangana and Assam show broader crime portfolios.'
        )
        + _para(
            'In ' + str(td["ly"]) + ', state-level crime <b style="color:' + clr + '">'
            + wrd + ' by ' + str(abs(chg)) + '%</b>. '
            'Overall, crime has been rising <b style="color:#e2e8f0">' + str(td["cagr"]) + '% every year on average</b> '
            '— a persistent upward pressure. '
            'Theft prevention in top-5 states offers the highest impact.',
            last=True
        )
    )
    st.markdown(_card("summary", body), unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════
#  CITY-SPECIFIC SECTIONS
# ════════════════════════════════════════════════════════════════

def _render_city_safety_rank(df):
    rank = _safety_rank(df).reset_index()
    rank.columns = [REGION_COL, COUNT_COL]
    total = float(rank[COUNT_COL].sum())
    mx    = float(rank[COUNT_COL].max())

    rows_html = ""
    for i, row in rank.iterrows():
        v     = float(row[COUNT_COL])
        pct   = round(v / total * 100, 2)
        bw    = str(round(v / mx * 100, 1))
        medal = ""
        if i == 0:   medal = ' <span style="color:#34d399;font-size:0.7rem">&#9679; Safest</span>'
        elif i == len(rank)-1: medal = ' <span style="color:#f87171;font-size:0.7rem">&#9679; Highest</span>'
        bar_clr = "#34d399" if v / mx < 0.2 else ("#fbbf24" if v / mx < 0.5 else "#f87171")

        rows_html += (
            '<div style="display:flex;align-items:center;gap:0.7rem;'
            'padding:0.42rem 0;border-bottom:1px solid rgba(255,255,255,0.04)">'
            '<span style="font-size:0.7rem;color:#475569;min-width:18px;text-align:right">'
            + str(i + 1) + '</span>'
            f'<span style="font-size:0.8rem;font-weight:600;color:{t["text_primary"]};min-width:90px">'
            + str(row[REGION_COL]) + medal + '</span>'
            '<div style="flex:1;background:rgba(255,255,255,0.05);'
            'border-radius:99px;height:6px;overflow:hidden">'
            '<div style="width:' + bw + '%;height:100%;border-radius:99px;'
            'background:' + bar_clr + '"></div></div>'
            f'<span style="font-size:0.73rem;color:{t["text_muted"]};min-width:70px;text-align:right">'
            + f'{int(v):,}' + '</span>'
            '<span style="font-size:0.68rem;color:#475569;min-width:38px;text-align:right">'
            + str(pct) + '%</span>'
            '</div>'
        )

    body = (
        _hdr("&#128274;", "City Safety Ranking · All 19 Cities")
        + '<div style="font-size:0.79rem;color:#64748b;margin-bottom:0.85rem">'
        'Ranked safest &rarr; highest crime &nbsp;&middot;&nbsp; '
        '<span style="color:#34d399">&#9679;</span> Low &nbsp;'
        '<span style="color:#fbbf24">&#9679;</span> Medium &nbsp;'
        '<span style="color:#f87171">&#9679;</span> High'
        '</div>'
        + rows_html
        + _hr()
        + _note(
            '<b style="color:#34d399">Kochi, Coimbatore &amp; Kozhikode</b> are the '
            'safest cities (&lt;9,000 cases). '
            '<b style="color:#f87171">Delhi</b> stands apart at 1.39M cases — '
            '9× more than second-place Mumbai. '
            'Southern cities (Kerala cluster) consistently rank low-crime.'
        )
    )
    st.markdown(_card("safety", body), unsafe_allow_html=True)


def _render_city_summary(df):
    td    = _trend_data(df)
    top_r = str(df.groupby(REGION_COL)[COUNT_COL].sum().idxmax())
    conc  = _conc(df, 5)
    chg   = td["chg"]
    clr   = "#f87171" if chg > 0 else "#34d399"
    wrd   = "increased" if chg > 0 else "decreased"

    # Safest city
    safest = str(df.groupby(REGION_COL)[COUNT_COL].sum().idxmin())

    cs = "display:inline-block;border-radius:10px;padding:0.8rem 0.95rem;text-align:center;flex:1;"
    chips = (
        '<div style="display:flex;gap:0.65rem;margin-bottom:1.2rem">'
        '<div style="' + cs + 'background:rgba(248,113,113,0.07);border:1px solid rgba(248,113,113,0.2)">'
        '<div style="font-size:0.6rem;text-transform:uppercase;letter-spacing:0.1em;color:#475569;margin-bottom:0.28rem">Highest Crime</div>'
        '<div style="font-size:0.85rem;font-weight:800;color:#f87171">' + top_r + '</div></div>'
        '<div style="' + cs + 'background:rgba(52,211,153,0.07);border:1px solid rgba(52,211,153,0.2)">'
        '<div style="font-size:0.6rem;text-transform:uppercase;letter-spacing:0.1em;color:#475569;margin-bottom:0.28rem">Safest City</div>'
        '<div style="font-size:0.85rem;font-weight:800;color:#34d399">' + safest + '</div></div>'
        '<div style="' + cs + 'background:rgba(56,189,248,0.07);border:1px solid rgba(56,189,248,0.2)">'
        '<div style="font-size:0.6rem;text-transform:uppercase;letter-spacing:0.1em;color:#475569;margin-bottom:0.28rem">19 Cities Total</div>'
        '<div style="font-size:0.85rem;font-weight:800;color:#38bdf8">' + f'{conc["grand"]:,}' + '</div></div>'
        '</div>'
    )
    body = (
        _hdr("&#129504;", "Summary")
        + chips + _hr()
        + _para(
            '<b style="color:#f87171">Delhi</b> accounts for ~60% of all city-level crime, '
            'driven by an extraordinary Theft concentration (94.7%). '
            'Without Delhi, city crime patterns look vastly different.'
        )
        + _para(
            'Metro cities show two distinct profiles: '
            '<b style="color:#e2e8f0">Theft-dominant</b> (Delhi, Jaipur, Patna) vs '
            '<b style="color:#a78bfa">Diverse-crime</b> (Mumbai, Bengaluru — significant Cheating + K&amp;A). '
            '<b style="color:#34d399">Kerala cities</b> (Kochi, Kozhikode, Coimbatore) '
            'consistently rank safest, with Cheating — not Theft — as the top offence.'
        )
        + _para(
            'On average, city crime ' + wrd + ' <b style="color:' + clr + '">' + str(abs(td["cagr"])) + '% per year</b> over 9 years. '
            'Most recently (' + str(td["ly"]) + ') it <b style="color:' + clr + '">'
            + wrd + ' by ' + str(abs(chg)) + '%</b>. '
            'Safest city: <b style="color:#34d399">' + safest + '</b>.',
            last=True
        )
    )
    st.markdown(_card("summary", body), unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════
#  TAB 3 — STATE vs CITY COMPARISON
# ════════════════════════════════════════════════════════════════

def _render_compare(state_df, city_df):

    # Crime category: state vs city side by side
    crimes   = ["Theft", "Cheating", "Robbery", "Murder", "Rape",
                "Kidnapping & Abduction", "Riots", "Forgery"]
    s_total  = float(state_df[COUNT_COL].sum())
    c_total  = float(city_df[COUNT_COL].sum())

    rows_html = ""
    th = (
        "font-size:0.62rem;font-weight:700;text-transform:uppercase;"
        "letter-spacing:0.08em;color:#475569;padding:0 0.5rem 0.55rem;text-align:left;"
    )
    tbl = (
        '<table style="width:100%;border-collapse:collapse">'
        '<thead><tr>'
        '<th style="' + th + 'width:28%">Crime Type</th>'
        '<th style="' + th + 'width:24%">State Cases</th>'
        '<th style="' + th + 'width:24%">City Cases</th>'
        '<th style="' + th + 'width:24%;text-align:right">City Share</th>'
        '</tr></thead><tbody>'
    )
    for i, crime in enumerate(crimes):
        sv   = float(state_df[state_df[CRIME_COL] == crime][COUNT_COL].sum())
        cv   = float(city_df[city_df[CRIME_COL] == crime][COUNT_COL].sum())
        cpct = round(cv / (sv + cv) * 100, 1) if (sv + cv) else 0
        clr  = _CRIME_COLORS.get(crime, "#94a3b8")
        bg   = "rgba(255,255,255,0.025)" if i % 2 == 0 else "transparent"
        tbl += (
            '<tr style="background:' + bg + ';border-bottom:1px solid rgba(255,255,255,0.04)">'
            f'<td style="padding:0.48rem 0.5rem;font-size:0.78rem;font-weight:600;color:{t["text_primary"]}">'
            + crime + '</td>'
            f'<td style="padding:0.48rem 0.5rem;font-size:0.75rem;color:{t["text_muted"]};font-weight:600">'
            + f'{int(sv):,}' + '</td>'
            '<td style="padding:0.48rem 0.5rem;font-size:0.75rem;color:' + clr + ';font-weight:600">'
            + f'{int(cv):,}' + '</td>'
            '<td style="padding:0.48rem 0.5rem;text-align:right">'
            '<div style="display:flex;align-items:center;justify-content:flex-end;gap:0.4rem">'
            '<div style="width:55px;background:rgba(255,255,255,0.06);'
            'border-radius:99px;height:5px;overflow:hidden">'
            '<div style="width:' + str(cpct) + '%;height:100%;'
            'border-radius:99px;background:' + clr + '"></div></div>'
            '<span style="font-size:0.72rem;color:' + clr + ';font-weight:700;min-width:35px">'
            + str(cpct) + '%</span>'
            '</div></td>'
            '</tr>'
        )
    tbl += '</tbody></table>'

    # Overall volume comparison
    s_grand = int(state_df[COUNT_COL].sum())
    c_grand = int(city_df[COUNT_COL].sum())
    total   = s_grand + c_grand
    s_pct   = round(s_grand / total * 100, 1)
    c_pct   = round(c_grand / total * 100, 1)

    vol = (
        '<div style="display:grid;grid-template-columns:1fr 1fr;gap:0.7rem;margin-bottom:1.2rem">'
        '<div style="background:rgba(56,189,248,0.06);border:1px solid rgba(56,189,248,0.18);'
        'border-radius:12px;padding:0.9rem;text-align:center">'
        '<div style="font-size:0.62rem;text-transform:uppercase;letter-spacing:0.08em;'
        'color:#475569;margin-bottom:0.3rem">State Total</div>'
        '<div style="font-size:1.4rem;font-weight:900;color:#38bdf8">' + f'{s_grand:,}' + '</div>'
        f'<div style="font-size:0.7rem;color:{t["text_muted"]}">' + str(s_pct) + '% of combined</div>'
        '</div>'
        '<div style="background:rgba(167,139,250,0.06);border:1px solid rgba(167,139,250,0.18);'
        'border-radius:12px;padding:0.9rem;text-align:center">'
        '<div style="font-size:0.62rem;text-transform:uppercase;letter-spacing:0.08em;'
        'color:#475569;margin-bottom:0.3rem">City Total</div>'
        '<div style="font-size:1.4rem;font-weight:900;color:#a78bfa">' + f'{c_grand:,}' + '</div>'
        f'<div style="font-size:0.7rem;color:{t["text_muted"]}">' + str(c_pct) + '% of combined</div>'
        '</div>'
        '</div>'
    )

    body = (
        _hdr("&#9878;&#65039;", "State vs City · Crime Volume &amp; Category Breakdown")
        + vol
        + _lbl("Crime Category: State vs City Cases")
        + tbl
        + _hr()
        + _note(
            'States capture <b style="color:#38bdf8">' + str(s_pct) + '%</b> of combined cases — '
            'cities are not a subset of state rows in this dataset. '
            '<b style="color:#a78bfa">Cheating</b> has the highest city representation (16.7%), '
            'suggesting urban economic crime is concentrated in metros. '
            '<b style="color:#f87171">Murder &amp; Rape</b> are relatively lower in cities '
            '(6–7%), indicating violent crime is more rural/semi-urban.'
        )
    )
    st.markdown(_card("compare", body), unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════
#  MAIN ENTRY POINT
# ════════════════════════════════════════════════════════════════

def show_insights_page(df=None, csv_path=None):
    """
    Entry point. Call from your app router:
        show_insights_page()                 # auto path → ../datas/crime_fact.csv
        show_insights_page(df=your_df)       # pass existing df
        show_insights_page(csv_path="x.csv") # custom path
    """
    if df is None:
        path = csv_path or _DEFAULT_CSV
        if not os.path.exists(path):
            st.error(
                "Dataset not found at: " + path +
                "  —  Ensure crime_fact.csv is inside the datas/ folder."
            )
            return
        df = pd.read_csv(path)

    state_df = _filter(df, "STATE")
    city_df  = _filter(df, "CITY")

    # ── Hide UI + inject theme background ──
    _bg = t['bg_page']
    _hide_css = (
        f"<style>"
        f"html,body,.stApp,[data-testid='stAppViewContainer'],.main{{background:{_bg}!important;}}"
        "#MainMenu,footer,header,[data-testid='stToolbar'],[data-testid='stDecoration'],.stDeployButton{display:none}"
        "a.anchor{display:none!important;}"
        "</style>"
    )
    st.markdown(_hide_css, unsafe_allow_html=True)

    # ── Page heading — CHANGED: color uses t["text_primary"] ──
    st.markdown(
        '<div style="margin-top:-60px"></div>'
        f'<div style="font-size:1.8rem;font-weight:800;color:{t["text_primary"]};-webkit-text-fill-color:{t["text_primary"]};'
        f'letter-spacing:0.03em;margin-bottom:0.4rem;display:flex;align-items:center;gap:0.5rem;">&#128301; Insights</div>'
        f'<div style="border-top:1px solid {t["border_radio"]};margin-bottom:1.5rem"></div>',
        unsafe_allow_html=True,
    )

    # ── Tabs ──
    tab1, tab2, tab3 = st.tabs(["&#127968;  State-Level", "&#127961;  City-Level", "&#9878;  State vs City"])

    # ════ TAB 1 — STATE ════
    with tab1:
        st.markdown(
            f'<p style="font-size:0.78rem;color:{t["text_muted"]};margin:0.5rem 0 1.2rem">'
            '&#9432; Uses STATE rows only to avoid double-counting with CITY rows.</p>',
            unsafe_allow_html=True,
        )
        _render_trend(state_df, "State")

        c1, c2 = st.columns([1.1, 1], gap="medium")
        with c1:
            _render_region_table(state_df, top_n=10, level="State")
        with c2:
            _render_concentration(state_df, top_n=5, level="State")

        _render_state_summary(state_df)

    # ════ TAB 2 — CITY ════
    with tab2:
        st.markdown(
            f'<p style="font-size:0.78rem;color:{t["text_muted"]};margin:0.5rem 0 1.2rem">'
            '&#9432; 19 cities tracked. Delhi dominates — filter mentally when comparing metros.</p>',
            unsafe_allow_html=True,
        )
        _render_trend(city_df, "City")

        c1, c2 = st.columns([1.05, 1], gap="medium")
        with c1:
            _render_city_safety_rank(city_df)
        with c2:
            _render_concentration(city_df, top_n=5, level="City")

        _render_city_summary(city_df)

    # ════ TAB 3 — COMPARE ════
    with tab3:
        st.markdown(
            f'<p style="font-size:0.78rem;color:{t["text_muted"]};margin:0.5rem 0 1.2rem">'
            '&#9432; State and City rows are independent datasets — not subsets of each other.</p>',
            unsafe_allow_html=True,
        )
        _render_compare(state_df, city_df)


# ── Run page when loaded by Streamlit multipage router ──────────
if '_insights_rendered' not in st.session_state:
    st.session_state['_insights_rendered'] = True
show_insights_page()

# ════════════════════════════════════════════════════════════════
#  STANDALONE:  streamlit run insights_page.py
# ════════════════════════════════════════════════════════════════

# ── Standalone mode (not needed for multipage) ──
# if __name__ == "__main__": use "streamlit run insights.py" directly