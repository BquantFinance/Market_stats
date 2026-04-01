import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from scipy import stats as scipy_stats

st.set_page_config(page_title="Selling Pattern Analyzer", page_icon="◆", layout="wide")

# ═══════════════════════════════════════════════
# DESIGN SYSTEM — "Institutional Noir"
# Near-black base · Amber accent · Grain texture
# Custom HTML tables · Dot grid · Glass surfaces
# ═══════════════════════════════════════════════

P = {
    "bg":       "#08090C",
    "bg2":      "#0C0E12",
    "s1":       "#111419",
    "s2":       "#161A21",
    "s3":       "#1C2029",
    "brd":      "#232833",
    "brd2":     "#2E3441",
    "text":     "#E4E8EF",
    "t2":       "#9BA3B5",
    "t3":       "#5C6478",
    "t4":       "#3A4050",
    "gold":     "#D4A843",
    "gold2":    "#A88430",
    "gold3":    "#7A6020",
    "pos":      "#34C88A",
    "pos_bg":   "rgba(52,200,138,{a})",
    "neg":      "#E55562",
    "neg_bg":   "rgba(229,85,98,{a})",
    "blue":     "#5B9CF6",
    "cyan":     "#4CD4C0",
}

# Chart layout base
CHART = dict(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(17,20,25,0.5)",
    font=dict(family="IBM Plex Mono, monospace", color=P["t3"], size=10),
    xaxis=dict(gridcolor="rgba(35,40,51,0.5)", zerolinecolor="rgba(35,40,51,0.7)",
               tickfont=dict(size=9, color=P["t3"]), title_font=dict(size=10, color=P["t3"]),
               showgrid=True, gridwidth=1),
    yaxis=dict(gridcolor="rgba(35,40,51,0.5)", zerolinecolor="rgba(35,40,51,0.7)",
               tickfont=dict(size=9, color=P["t3"]), title_font=dict(size=10, color=P["t3"]),
               showgrid=True, gridwidth=1),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0.5, xanchor="center",
                font=dict(size=9, color=P["t2"]), bgcolor="rgba(0,0,0,0)"),
    margin=dict(l=52, r=20, t=30, b=45),
)

# ═══════════════════════════════════════════════
# MASTER CSS
# ═══════════════════════════════════════════════

st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Sora:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@300;400;500;600&display=swap');

    /* ── ROOT ── */
    .stApp {{
        background: {P["bg"]};
        color: {P["text"]};
    }}
    /* dot grid overlay */
    .stApp::before {{
        content: '';
        position: fixed;
        inset: 0;
        background-image: radial-gradient(circle, {P["brd"]} 0.6px, transparent 0.6px);
        background-size: 28px 28px;
        opacity: 0.25;
        pointer-events: none;
        z-index: 0;
    }}
    /* grain overlay */
    .stApp::after {{
        content: '';
        position: fixed;
        inset: 0;
        opacity: 0.018;
        pointer-events: none;
        z-index: 0;
        background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)'/%3E%3C/svg%3E");
        background-repeat: repeat;
        background-size: 256px 256px;
    }}

    .main .block-container {{
        padding-top: 1rem;
        max-width: 1400px;
        position: relative;
        z-index: 1;
    }}

    /* ── TYPOGRAPHY ── */
    h1,h2,h3,h4,h5,h6,
    .stMarkdown h1,.stMarkdown h2,.stMarkdown h3,.stMarkdown h4 {{
        font-family: 'Sora', sans-serif !important;
        color: {P["text"]} !important;
        letter-spacing: -0.04em;
    }}
    p, li, span, div {{
        font-family: 'Sora', sans-serif;
    }}

    /* ── SCROLLBAR ── */
    ::-webkit-scrollbar {{ width: 6px; height: 6px; }}
    ::-webkit-scrollbar-track {{ background: {P["bg"]}; }}
    ::-webkit-scrollbar-thumb {{
        background: {P["brd2"]};
        border-radius: 3px;
    }}
    ::-webkit-scrollbar-thumb:hover {{ background: {P["t4"]}; }}

    /* ── SIDEBAR ── */
    section[data-testid="stSidebar"] {{
        background: {P["s1"]} !important;
        border-right: 1px solid {P["brd"]};
    }}
    section[data-testid="stSidebar"] .stMarkdown h3 {{
        font-family: 'IBM Plex Mono', monospace !important;
        font-size: 0.62rem !important;
        text-transform: uppercase;
        letter-spacing: 0.18em;
        color: {P["gold"]} !important;
        font-weight: 600;
        margin-bottom: 0.5rem;
        opacity: 0.9;
    }}
    section[data-testid="stSidebar"] .stRadio label,
    section[data-testid="stSidebar"] .stCheckbox label {{
        font-family: 'IBM Plex Mono', monospace !important;
        font-size: 0.78rem !important;
        color: {P["t2"]} !important;
    }}
    section[data-testid="stSidebar"] hr {{
        border-color: {P["brd"]};
        margin: 0.8rem 0;
        opacity: 0.5;
    }}
    section[data-testid="stSidebar"] .stNumberInput label,
    section[data-testid="stSidebar"] .stTextInput label,
    section[data-testid="stSidebar"] .stMultiSelect label {{
        font-family: 'IBM Plex Mono', monospace !important;
        font-size: 0.72rem !important;
        color: {P["t3"]} !important;
        text-transform: uppercase;
        letter-spacing: 0.06em;
    }}

    /* ── PRIMARY BUTTON ── */
    .stButton > button[kind="primary"] {{
        background: linear-gradient(135deg, {P["gold2"]} 0%, {P["gold"]} 100%) !important;
        color: {P["bg"]} !important;
        font-family: 'IBM Plex Mono', monospace !important;
        font-weight: 600 !important;
        font-size: 0.72rem !important;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        border: none !important;
        border-radius: 8px;
        padding: 0.7rem 1.4rem !important;
        transition: all 0.35s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 2px 12px rgba(212,168,67,0.15);
    }}
    .stButton > button[kind="primary"]:hover {{
        box-shadow: 0 4px 28px rgba(212,168,67,0.3);
        transform: translateY(-2px);
    }}

    /* ── DOWNLOAD ── */
    .stDownloadButton > button {{
        background: transparent !important;
        color: {P["gold"]} !important;
        border: 1px solid {P["brd2"]} !important;
        font-family: 'IBM Plex Mono', monospace !important;
        font-size: 0.7rem !important;
        letter-spacing: 0.06em;
        border-radius: 8px;
        transition: all 0.3s ease;
    }}
    .stDownloadButton > button:hover {{
        border-color: {P["gold2"]} !important;
        box-shadow: 0 0 16px rgba(212,168,67,0.12);
    }}

    /* ── DATAFRAMES (fallback) ── */
    div[data-testid="stDataFrame"] {{
        border: 1px solid {P["brd"]};
        border-radius: 10px;
        overflow: hidden;
    }}

    /* ── METRICS ── */
    div[data-testid="stMetric"] {{
        background: {P["s2"]};
        border: 1px solid {P["brd"]};
        border-radius: 10px;
        padding: 0.9rem;
    }}
    div[data-testid="stMetric"] label {{
        font-family: 'IBM Plex Mono', monospace !important;
        font-size: 0.62rem !important;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        color: {P["t4"]} !important;
    }}
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {{
        font-family: 'IBM Plex Mono', monospace !important;
    }}

    /* ── ALERTS ── */
    div[data-testid="stAlert"] {{
        border-radius: 10px;
        font-family: 'Sora', sans-serif;
        font-size: 0.82rem;
    }}

    /* ── EXPANDER ── */
    details {{
        border: 1px solid {P["brd"]} !important;
        border-radius: 12px !important;
        background: {P["s1"]} !important;
    }}
    details summary {{
        font-family: 'Sora', sans-serif !important;
        font-weight: 600 !important;
    }}

    /* ═══ CUSTOM COMPONENTS ═══ */

    /* ── HERO ── */
    .hero {{
        position: relative;
        padding: 2.5rem 3rem 2.2rem;
        border-radius: 20px;
        margin-bottom: 1.5rem;
        overflow: hidden;
        background: linear-gradient(160deg, {P["s1"]} 0%, {P["bg2"]} 50%, #100D14 100%);
        border: 1px solid {P["brd"]};
        animation: heroIn 0.8s ease-out;
    }}
    @keyframes heroIn {{
        from {{ opacity: 0; transform: translateY(12px); }}
        to {{ opacity: 1; transform: translateY(0); }}
    }}
    .hero::before {{
        content: '';
        position: absolute;
        top: -40%;
        right: -15%;
        width: 600px;
        height: 600px;
        background: radial-gradient(circle, rgba(212,168,67,0.04) 0%, transparent 55%);
        pointer-events: none;
    }}
    .hero::after {{
        content: '';
        position: absolute;
        bottom: -60%;
        left: -10%;
        width: 400px;
        height: 400px;
        background: radial-gradient(circle, rgba(91,156,246,0.03) 0%, transparent 55%);
        pointer-events: none;
    }}
    .hero-pip {{
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.58rem;
        font-weight: 500;
        letter-spacing: 0.2em;
        text-transform: uppercase;
        color: {P["gold"]};
        background: rgba(212,168,67,0.08);
        border: 1px solid rgba(212,168,67,0.18);
        padding: 0.3rem 0.9rem;
        border-radius: 100px;
        margin-bottom: 1rem;
        animation: heroIn 0.8s ease-out 0.15s both;
    }}
    .hero-pip::before {{
        content: '◆';
        font-size: 0.5rem;
    }}
    .hero h1 {{
        font-family: 'Sora', sans-serif !important;
        font-size: 2.1rem !important;
        font-weight: 800 !important;
        margin: 0.7rem 0 0.6rem !important;
        background: linear-gradient(135deg, #fff 20%, {P["gold"]} 90%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        line-height: 1.12;
        animation: heroIn 0.8s ease-out 0.25s both;
    }}
    .hero-sub {{
        color: {P["t2"]};
        font-family: 'Sora', sans-serif;
        font-size: 0.84rem;
        line-height: 1.65;
        max-width: 680px;
        animation: heroIn 0.8s ease-out 0.35s both;
    }}

    /* ── STAT CARDS ── */
    .cards {{
        display: flex;
        gap: 0.55rem;
        margin: 0.6rem 0 1rem;
        flex-wrap: wrap;
        animation: heroIn 0.6s ease-out 0.1s both;
    }}
    .sc {{
        flex: 1;
        min-width: 130px;
        background: linear-gradient(145deg, {P["s1"]} 0%, {P["s2"]} 100%);
        border: 1px solid {P["brd"]};
        border-radius: 14px;
        padding: 1rem 1.1rem;
        text-align: center;
        position: relative;
        overflow: hidden;
        transition: all 0.35s cubic-bezier(0.4,0,0.2,1);
    }}
    .sc::before {{
        content: '';
        position: absolute;
        inset: 0;
        border-radius: 14px;
        padding: 1px;
        background: linear-gradient(145deg, rgba(212,168,67,0) 0%, rgba(212,168,67,0.08) 100%);
        -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
        -webkit-mask-composite: xor;
        mask-composite: exclude;
        pointer-events: none;
        opacity: 0;
        transition: opacity 0.35s ease;
    }}
    .sc:hover {{ transform: translateY(-2px); }}
    .sc:hover::before {{ opacity: 1; }}
    .sc-l {{
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.55rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.16em;
        color: {P["t4"]};
        margin-bottom: 0.35rem;
    }}
    .sc-v {{
        font-family: 'IBM Plex Mono', monospace;
        font-size: 1.3rem;
        font-weight: 600;
        color: {P["text"]};
    }}
    .sc-v.gd {{ color: {P["gold"]}; }}
    .sc-v.sm {{ font-size: 0.95rem; }}

    /* ── STATUS BAR ── */
    .stbar {{
        background: {P["s1"]};
        border: 1px solid {P["brd"]};
        border-radius: 12px;
        padding: 0.75rem 1.2rem;
        margin: 0.5rem 0 1rem;
        display: flex;
        align-items: center;
        gap: 0.75rem;
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.78rem;
        animation: heroIn 0.6s ease-out 0.2s both;
    }}
    .dot {{
        width: 8px; height: 8px;
        border-radius: 50%; flex-shrink: 0;
    }}
    .dot.on {{
        background: {P["neg"]};
        box-shadow: 0 0 10px rgba(229,85,98,0.5), 0 0 3px rgba(229,85,98,0.8);
        animation: blink 2s ease-in-out infinite;
    }}
    .dot.off {{
        background: {P["pos"]};
        box-shadow: 0 0 6px rgba(52,200,138,0.3);
    }}
    @keyframes blink {{
        0%,100% {{ opacity:1; }} 50% {{ opacity:0.35; }}
    }}
    .stbar-t {{ color: {P["t2"]}; }}
    .stbar-t b {{ color: {P["text"]}; font-weight: 600; }}
    .stbar-t .on-lbl {{
        color: {P["neg"]};
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        font-size: 0.7rem;
    }}

    /* ── SECTION HEADER ── */
    .sh {{
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.58rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.2em;
        color: {P["gold2"]};
        margin: 2.2rem 0 0.9rem;
        padding-bottom: 0.6rem;
        border-bottom: 1px solid {P["brd"]};
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }}
    .sh::before {{
        content: '';
        width: 3px;
        height: 12px;
        background: {P["gold"]};
        border-radius: 2px;
        flex-shrink: 0;
    }}

    /* ── PREMIUM TABLE ── */
    .ptable {{
        width: 100%;
        border-collapse: separate;
        border-spacing: 0;
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.76rem;
        background: {P["s1"]};
        border: 1px solid {P["brd"]};
        border-radius: 12px;
        overflow: hidden;
        margin: 0.4rem 0 1rem;
    }}
    .ptable thead th {{
        padding: 0.65rem 0.7rem;
        text-align: right;
        font-size: 0.58rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.12em;
        color: {P["t4"]};
        background: {P["s2"]};
        border-bottom: 1px solid {P["brd"]};
        position: sticky;
        top: 0;
        z-index: 2;
    }}
    .ptable thead th:first-child {{ text-align: left; }}
    .ptable tbody td {{
        padding: 0.5rem 0.7rem;
        text-align: right;
        color: {P["t2"]};
        border-bottom: 1px solid rgba(35,40,51,0.35);
        transition: background 0.15s ease;
        white-space: nowrap;
    }}
    .ptable tbody td:first-child {{
        text-align: left;
        color: {P["text"]};
        font-weight: 500;
    }}
    .ptable tbody tr:last-child td {{ border-bottom: none; }}
    .ptable tbody tr:hover td {{ background: rgba(212,168,67,0.03); }}
    .ptable .pos {{ color: {P["pos"]}; }}
    .ptable .neg {{ color: {P["neg"]}; }}
    .ptable .c-pos {{ background: rgba(52,200,138,0.12); color: {P["pos"]}; }}
    .ptable .c-neg {{ background: rgba(229,85,98,0.12); color: {P["neg"]}; }}
    .ptable .c-pos-s {{ background: rgba(52,200,138,0.22); color: #fff; }}
    .ptable .c-neg-s {{ background: rgba(229,85,98,0.22); color: #fff; }}
    .ptable .c-pos-h {{ background: rgba(52,200,138,0.35); color: #fff; font-weight: 500; }}
    .ptable .c-neg-h {{ background: rgba(229,85,98,0.35); color: #fff; font-weight: 500; }}
    .ptable .gold {{ color: {P["gold"]}; }}
    .ptable .muted {{ color: {P["t4"]}; }}
    .ptable .highlight {{ background: rgba(212,168,67,0.08); }}

    /* summary row */
    .ptable tfoot td {{
        padding: 0.6rem 0.7rem;
        text-align: right;
        font-weight: 600;
        color: {P["text"]};
        border-top: 1px solid {P["brd"]};
        background: {P["s2"]};
    }}
    .ptable tfoot td:first-child {{ text-align: left; }}

    /* scrollable wrapper */
    .tbl-wrap {{
        max-height: 520px;
        overflow: auto;
        border-radius: 12px;
        border: 1px solid {P["brd"]};
        margin: 0.4rem 0 1rem;
    }}
    .tbl-wrap .ptable {{
        border: none;
        border-radius: 0;
        margin: 0;
    }}

    /* ── LANDING ── */
    .feat-grid {{
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 0.6rem;
        margin: 0.8rem 0;
    }}
    .feat {{
        background: {P["s1"]};
        border: 1px solid {P["brd"]};
        border-radius: 12px;
        padding: 1rem 1.1rem;
        transition: border-color 0.3s ease;
    }}
    .feat:hover {{ border-color: {P["brd2"]}; }}
    .feat-t {{
        font-family: 'Sora', sans-serif;
        font-weight: 700;
        font-size: 0.82rem;
        color: {P["text"]};
        margin-bottom: 0.2rem;
    }}
    .feat-d {{
        font-family: 'Sora', sans-serif;
        font-size: 0.74rem;
        color: {P["t3"]};
        line-height: 1.5;
    }}
    .qs-table {{
        width: 100%;
        border-collapse: separate;
        border-spacing: 0;
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.76rem;
    }}
    .qs-table th {{
        text-align: left;
        padding: 0.55rem 0.8rem;
        color: {P["gold2"]};
        font-size: 0.58rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.12em;
        border-bottom: 1px solid {P["brd"]};
    }}
    .qs-table td {{
        padding: 0.5rem 0.8rem;
        color: {P["t2"]};
        border-bottom: 1px solid rgba(35,40,51,0.3);
    }}
    .qs-table tr:hover td {{ color: {P["text"]}; }}
</style>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════
# HERO
# ═══════════════════════════════════════════════

st.markdown("""
<div class="hero">
    <div class="hero-pip">Quantitative Signal Analysis</div>
    <h1>Weekly Selling<br>Pattern Analyzer</h1>
    <p class="hero-sub">
        Identify extreme weekly selling clusters on any ticker.
        Forward returns with unconditional baseline, statistical significance,
        recovery analysis, and multi-ticker comparison.
    </p>
</div>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════

with st.sidebar:
    st.markdown("### Configuration")
    mode = st.radio("Mode", ["Single Ticker", "Multi-Ticker"], horizontal=True)
    if mode == "Single Ticker":
        ticker_input = st.text_input("Ticker", value="^IXIC",
                                     help="^IXIC = NASDAQ · ^GSPC = S&P 500")
        tickers = [ticker_input.strip()]
    else:
        ticker_input = st.text_input("Tickers", value="^IXIC, ^GSPC, SPY, QQQ")
        tickers = [t.strip() for t in ticker_input.split(",") if t.strip()]

    st.markdown("---")
    st.markdown("### Signal Type")
    signal_type = st.radio("Type", ["X of last Y weeks down", "X consecutive weeks down"])
    if signal_type == "X of last Y weeks down":
        c1, c2 = st.columns(2)
        with c1: lookback_y = st.number_input("Lookback Y", 2, 52, 10, 1)
        with c2: threshold_x = st.number_input("Min Down X", 1, 52, 9, 1)
        if threshold_x > lookback_y:
            st.error("X > Y"); st.stop()
    else:
        consecutive_n = st.number_input("Consecutive weeks", 2, 52, 5, 1)

    st.markdown("---")
    st.markdown("### Horizons")
    DEF_H = [1,2,3,4,8,13,26,39,52]
    HL = {1:"1W",2:"2W",3:"3W",4:"1M",8:"2M",13:"3M",26:"6M",39:"9M",52:"1Y"}
    sel_h = st.multiselect("Forward weeks", DEF_H, DEF_H,
                           format_func=lambda x: f"{HL.get(x,str(x)+'W')} ({x}w)")
    if not sel_h: st.error("Pick ≥1 horizon"); st.stop()
    sel_h = sorted(sel_h)

    st.markdown("---")
    st.markdown("### Display")
    s_dd   = st.checkbox("Max Drawdown", True)
    s_rec  = st.checkbox("Recovery Time", True)
    s_base = st.checkbox("Unconditional Baseline", True)
    s_pth  = st.checkbox("Forward Price Paths", True)
    gap    = st.number_input("Min signal gap (w)", 0, 52, 4, 1)
    run    = st.button("Run Analysis", type="primary", use_container_width=True)


# ═══════════════════════════════════════════════
# ENGINE
# ═══════════════════════════════════════════════

@st.cache_data(ttl=3600, show_spinner=False)
def fetch(tk):
    r = yf.download(tk, period="max", auto_adjust=True, progress=False)
    if r.empty: return pd.DataFrame()
    if isinstance(r.columns, pd.MultiIndex): r.columns = r.columns.get_level_values(0)
    return r["Close"].resample("W-FRI").last().dropna().to_frame("Close")

def prep(df):
    df = df.copy()
    df["ret"] = df["Close"].pct_change()
    df["dn"] = (df["ret"] < 0).astype(int)
    return df

def sig_xofy(df, x, y, g):
    df = df.copy()
    df["rd"] = df["dn"].rolling(y, min_periods=y).sum()
    sd = df.index[df["rd"] >= x].tolist()
    f, last = [], None
    for d in sd:
        if last is None or (d-last).days >= g*7: f.append(d); last = d
    return df, f

def sig_consec(df, n, g):
    df = df.copy()
    gr = (df["dn"] != df["dn"].shift()).cumsum()
    df["cd"] = df.groupby(gr)["dn"].cumsum() * df["dn"]
    sd = df.index[df["cd"] == n].tolist()
    f, last = [], None
    for d in sd:
        if last is None or (d-last).days >= g*7: f.append(d); last = d
    return df, f

def fwd_ret(df, sd, hs, dd, rec):
    c = df["Close"]; mh = max(hs); rows = []
    for d in sd:
        i = c.index.get_loc(d); p = c.iloc[i]
        r = {"date": d, "price": p}
        ct = max(0, i-10)
        r["trail"] = (p/c.iloc[ct]-1) if ct < i else np.nan
        for h in hs:
            t = i+h
            r[f"{h}w"] = (c.iloc[t]/p-1) if t < len(c) else np.nan
        if dd:
            e = min(i+mh+1, len(c))
            if i+1 < e:
                mn = c.iloc[i:e].min()
                r["mloss"] = mn/p-1
                pk = c.iloc[max(0,i-mh):i+1].max()
                r["mdd"] = mn/pk-1
            else: r["mloss"] = r["mdd"] = np.nan
        if rec:
            lim = min(i+mh*2, len(c)); rw = np.nan
            for fi in range(i+1, lim):
                if c.iloc[fi] >= p: rw = fi-i; break
            r["rec"] = rw
        rows.append(r)
    return pd.DataFrame(rows)

def baseline(df, hs):
    c = df["Close"]; b = {}
    for h in hs:
        f = (c.shift(-h)/c-1).dropna()
        b[HL.get(h,f"{h}W")] = {"avg":f.mean(),"med":f.median(),"pos":(f>0).mean()}
    return pd.DataFrame(b).T

def ttest(df, sd, hs):
    c = df["Close"]; res = {}
    for h in hs:
        lb = HL.get(h,f"{h}W")
        af = (c.shift(-h)/c-1).dropna()
        sf = pd.Series([c.iloc[c.index.get_loc(d)+h]/c.iloc[c.index.get_loc(d)]-1
                        for d in sd if c.index.get_loc(d)+h < len(c)]).dropna()
        if len(sf) >= 2:
            ts, pv = scipy_stats.ttest_ind(sf, af, equal_var=False)
        else: ts = pv = np.nan
        res[lb] = {"sig_avg":sf.mean() if len(sf)>0 else np.nan, "base_avg":af.mean(),
                    "diff":(sf.mean()-af.mean()) if len(sf)>0 else np.nan,
                    "t":ts, "p":pv, "n":len(sf)}
    return pd.DataFrame(res).T

def paths(df, sd, mw):
    c = df["Close"]; ps = {}
    for d in sd:
        i = c.index.get_loc(d); e = min(i+mw+1, len(c))
        p = c.iloc[i:e]; ps[d.strftime("%Y-%m-%d")] = (p/p.iloc[0]*100).values
    return ps


# ═══════════════════════════════════════════════
# HTML TABLE BUILDER
# ═══════════════════════════════════════════════

def _cell_class(v, strong=False):
    """Returns CSS class based on value magnitude."""
    if pd.isna(v): return "muted"
    a = abs(v)
    if v > 0:
        if a > 0.15: return "c-pos-h"
        if a > 0.05: return "c-pos-s"
        return "c-pos"
    if v < 0:
        if a > 0.15: return "c-neg-h"
        if a > 0.05: return "c-neg-s"
        return "c-neg"
    return ""

def _fmt_pct(v):
    if pd.isna(v): return "—"
    return f"{v:+.2%}" if v != 0 else "0.00%"

def _fmt_rec(v):
    if pd.isna(v): return "—"
    return f"{int(v)}w"

def build_fwd_table(fdf, hs, dd, rec):
    """Build premium HTML table for forward returns."""
    cols = []
    cols.append(("Date", "date", "date"))
    cols.append(("Price", "price", "price"))
    cols.append(("Trail 10w", "trail", "pct"))
    for h in hs:
        cols.append((HL.get(h,f"{h}W"), f"{h}w", "pct"))
    if dd:
        if "mloss" in fdf.columns: cols.append(("Max Loss", "mloss", "pct"))
        if "mdd" in fdf.columns: cols.append(("Max DD", "mdd", "pct"))
    if rec and "rec" in fdf.columns:
        cols.append(("Recovery", "rec", "rec"))

    # Header
    hdr = "".join(f'<th>{c[0]}</th>' for c in cols)
    # Body
    body = ""
    for _, row in fdf.iterrows():
        cells = ""
        for name, key, fmt in cols:
            v = row.get(key, np.nan)
            if fmt == "date":
                cells += f'<td style="text-align:left">{v.strftime("%Y-%m-%d") if pd.notna(v) else "—"}</td>'
            elif fmt == "price":
                cells += f'<td>{v:.2f}</td>'
            elif fmt == "pct":
                cls = _cell_class(v)
                cells += f'<td class="{cls}">{_fmt_pct(v)}</td>'
            elif fmt == "rec":
                cells += f'<td class="muted">{_fmt_rec(v)}</td>'
        body += f"<tr>{cells}</tr>\n"

    # Summary footer
    foot_cells = ""
    for name, key, fmt in cols:
        if fmt == "date":
            foot_cells += f'<td style="text-align:left">Summary (N={len(fdf)})</td>'
        elif fmt == "price":
            foot_cells += "<td></td>"
        elif fmt == "pct":
            vals = fdf[key].dropna()
            if len(vals) > 0:
                avg = vals.mean()
                hit = (vals > 0).mean()
                cls = "pos" if avg > 0 else "neg" if avg < 0 else ""
                foot_cells += f'<td><span class="{cls}">{avg:+.2%}</span><br><span class="muted" style="font-size:0.6rem">{hit:.0%} pos</span></td>'
            else:
                foot_cells += '<td class="muted">—</td>'
        elif fmt == "rec":
            vals = fdf[key].dropna()
            if len(vals) > 0:
                foot_cells += f'<td>{vals.median():.0f}w med</td>'
            else:
                foot_cells += '<td class="muted">—</td>'

    return f"""
    <div class="tbl-wrap">
    <table class="ptable">
        <thead><tr>{hdr}</tr></thead>
        <tbody>{body}</tbody>
        <tfoot><tr>{foot_cells}</tr></tfoot>
    </table>
    </div>
    """

def build_summary_table(fdf, hs, dd, rec):
    """Build premium summary stats table."""
    metrics = [("Trailing 10w", "trail")]
    for h in hs:
        metrics.append((HL.get(h,f"{h}W"), f"{h}w"))
    if dd:
        if "mloss" in fdf.columns: metrics.append(("Max Loss", "mloss"))
        if "mdd" in fdf.columns: metrics.append(("Max DD", "mdd"))

    hdr = "<th>Metric</th><th>Average</th><th>Median</th><th>% Positive</th><th>Best</th><th>Worst</th>"
    if rec and "rec" in fdf.columns:
        hdr += "<th>Recovery Med</th>"

    body = ""
    for name, key in metrics:
        v = fdf[key].dropna()
        if len(v) == 0:
            body += f'<tr><td style="text-align:left">{name}</td>' + '<td class="muted">—</td>' * 5
            if rec and "rec" in fdf.columns: body += '<td></td>'
            body += '</tr>'
            continue
        avg, med, pos, best, worst = v.mean(), v.median(), (v>0).mean(), v.max(), v.min()
        ca, cm = _cell_class(avg), _cell_class(med)
        body += f'''<tr>
            <td style="text-align:left">{name}</td>
            <td class="{ca}">{_fmt_pct(avg)}</td>
            <td class="{cm}">{_fmt_pct(med)}</td>
            <td>{pos:.0%}</td>
            <td class="pos">{_fmt_pct(best)}</td>
            <td class="neg">{_fmt_pct(worst)}</td>'''
        if rec and "rec" in fdf.columns:
            body += '<td></td>'
        body += '</tr>'

    # Recovery row
    if rec and "rec" in fdf.columns:
        rv = fdf["rec"].dropna()
        if len(rv) > 0:
            pct_rec = fdf["rec"].notna().mean()
            body += f'''<tr>
                <td style="text-align:left">Recovery</td>
                <td>{rv.mean():.1f}w</td><td>{rv.median():.0f}w</td>
                <td>{pct_rec:.0%} rec</td>
                <td class="pos">{rv.min():.0f}w</td><td class="neg">{rv.max():.0f}w</td>
                <td>{rv.median():.0f}w</td></tr>'''

    return f'<table class="ptable"><thead><tr>{hdr}</tr></thead><tbody>{body}</tbody></table>'

def build_baseline_table(tdf):
    """Build premium baseline comparison table."""
    hdr = "<th>Horizon</th><th>Signal Avg</th><th>Baseline Avg</th><th>Diff</th><th>t-stat</th><th>p-value</th><th>N</th>"
    body = ""
    for idx, row in tdf.iterrows():
        dc = _cell_class(row["diff"]) if pd.notna(row["diff"]) else "muted"
        pc = "highlight" if pd.notna(row["p"]) and row["p"] < 0.05 else ""
        body += f'''<tr>
            <td style="text-align:left">{idx}</td>
            <td class="{_cell_class(row["sig_avg"])}">{_fmt_pct(row["sig_avg"])}</td>
            <td>{_fmt_pct(row["base_avg"])}</td>
            <td class="{dc}">{_fmt_pct(row["diff"])}</td>
            <td>{row["t"]:.2f}</td>
            <td class="{pc}">{"—" if pd.isna(row["p"]) else f'{row["p"]:.4f}'}</td>
            <td>{row["n"]:.0f}</td></tr>'''
    return f'<table class="ptable"><thead><tr>{hdr}</tr></thead><tbody>{body}</tbody></table>'


# ═══════════════════════════════════════════════
# CHART BUILDERS
# ═══════════════════════════════════════════════

def ch_price(df, sigs):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df.index, y=df["Close"], mode="lines", name="Price",
                             line=dict(color=P["blue"], width=1.6),
                             hovertemplate="%{x|%Y-%m-%d}<br>%{y:.2f}<extra></extra>"))
    sp = [df.loc[d,"Close"] for d in sigs]
    fig.add_trace(go.Scatter(x=sigs, y=sp, mode="markers", name="Signal",
                             marker=dict(color=P["neg"], size=8, symbol="diamond",
                                         line=dict(color=P["bg"], width=1.5)),
                             hovertemplate="%{x|%Y-%m-%d}<br>%{y:.2f}<extra></extra>"))
    fig.update_layout(**CHART, height=370,
                      yaxis=dict(type="log", title="Price (log)", **CHART["yaxis"]))
    return fig

def ch_rolling(df, thr):
    clr = [P["gold"] if v >= thr else P["chart_bar"] for v in df["rd"].fillna(0)]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=df.index, y=df["rd"], marker_color=clr))
    fig.add_hline(y=thr, line_dash="dot", line_color=P["gold2"], line_width=1,
                  annotation_text=f"≥ {thr}", annotation_font=dict(color=P["gold2"], size=9))
    fig.update_layout(**CHART, height=220, showlegend=False,
                      yaxis=dict(title="Down count", **CHART["yaxis"]))
    return fig

def ch_paths(ps, hs):
    fig = go.Figure()
    for lb, p in ps.items():
        clr = P["pos"] if p[-1] >= 100 else P["neg"]
        fig.add_trace(go.Scatter(x=list(range(len(p))), y=p, mode="lines", name=lb,
                                 line=dict(width=1.2, color=clr), opacity=0.35,
                                 hovertemplate=f"{lb}<br>Wk %{{x}} · %{{y:.1f}}<extra></extra>"))
    ml = max(len(p) for p in ps.values())
    av = [np.mean([p[i] for p in ps.values() if i<len(p)]) for i in range(ml)]
    md = [np.median([p[i] for p in ps.values() if i<len(p)]) for i in range(ml)]
    fig.add_trace(go.Scatter(x=list(range(len(av))), y=av, mode="lines", name="Avg",
                             line=dict(width=3, color=P["gold"])))
    fig.add_trace(go.Scatter(x=list(range(len(md))), y=md, mode="lines", name="Median",
                             line=dict(width=2.5, color=P["cyan"], dash="dot")))
    fig.add_hline(y=100, line_dash="dash", line_color=P["brd2"], line_width=1)
    fig.update_layout(**CHART, height=390,
                      xaxis=dict(title="Weeks →", **CHART["xaxis"]),
                      yaxis=dict(title="Indexed (100)", **CHART["yaxis"]))
    return fig

def ch_dist(fdf, hs, bl=None):
    avgs = [fdf[f"{h}w"].dropna().mean()*100 for h in hs]
    meds = [fdf[f"{h}w"].dropna().median()*100 for h in hs]
    xl = [HL.get(h,f"{h}W") for h in hs]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=xl, y=avgs, name="Signal Avg",
                         marker_color=[P["pos"] if v>=0 else P["neg"] for v in avgs], opacity=0.85))
    if bl is not None:
        bv = [bl.loc[HL.get(h,f"{h}W"),"avg"]*100 for h in hs]
        fig.add_trace(go.Bar(x=xl, y=bv, name="Baseline", marker_color=P["chart_bar"], opacity=0.5))
    fig.add_trace(go.Scatter(x=xl, y=meds, name="Signal Median", mode="lines+markers",
                             line=dict(color=P["gold"], width=2.5), marker=dict(size=6)))
    fig.add_hline(y=0, line_dash="dash", line_color=P["brd2"], line_width=1)
    fig.update_layout(**CHART, height=310, barmode="group",
                      yaxis=dict(title="Return %", **CHART["yaxis"]),
                      xaxis=dict(title="Horizon", **CHART["xaxis"]))
    return fig

def ch_heat(fdf, hs):
    rc = [f"{h}w" for h in hs]
    hm = fdf[rc].copy()
    hm.index = [d.strftime("%Y-%m-%d") for d in fdf["date"]]
    fig = go.Figure(data=go.Heatmap(
        z=hm.values*100, x=[HL.get(h,f"{h}W") for h in hs], y=hm.index,
        colorscale=[[0,P["neg"]],[0.5,P["s1"]],[1,P["pos"]]],
        zmid=0,
        text=[[f"{v:.1f}%" if not np.isnan(v) else "" for v in row] for row in hm.values*100],
        texttemplate="%{text}", textfont=dict(size=10, family="IBM Plex Mono"),
        hovertemplate="%{y}<br>%{x}: %{z:.2f}%<extra></extra>",
        colorbar=dict(title="Ret%", ticksuffix="%", tickfont=dict(size=8), len=0.6),
    ))
    fig.update_layout(**CHART, height=max(240, 36*len(hm)),
                      yaxis=dict(autorange="reversed", **CHART["yaxis"]))
    return fig


# ═══════════════════════════════════════════════
# ANALYSIS RENDERER
# ═══════════════════════════════════════════════

def analyze(tk, wdf, st_type, sigs, hs, dd, rec, base, pth, desc):
    tw = len(wdf.dropna(subset=["ret"]))
    rar = len(sigs)/tw*100 if tw > 0 else 0

    # Cards
    st.markdown(f"""
    <div class="cards">
        <div class="sc"><div class="sc-l">Ticker</div><div class="sc-v gd">{tk.upper()}</div></div>
        <div class="sc"><div class="sc-l">Signal</div><div class="sc-v sm">{desc}</div></div>
        <div class="sc"><div class="sc-l">History</div><div class="sc-v">{wdf.index[0].strftime('%Y')}–{wdf.index[-1].strftime('%Y')}</div></div>
        <div class="sc"><div class="sc-l">Signals</div><div class="sc-v">{len(sigs)}</div></div>
        <div class="sc"><div class="sc-l">Rarity</div><div class="sc-v">{rar:.2f}%</div></div>
    </div>""", unsafe_allow_html=True)

    if not sigs:
        st.warning("No signals found."); return None

    # Status
    if st_type == "X of last Y weeks down":
        cur = int(wdf["rd"].iloc[-1]) if pd.notna(wdf["rd"].iloc[-1]) else 0
        on = cur >= threshold_x
    else:
        cur = int(wdf["cd"].iloc[-1]) if pd.notna(wdf["cd"].iloc[-1]) else 0
        on = cur >= consecutive_n
    lbl = f'<span class="on-lbl">Signal Active</span>' if on else "Inactive"
    kind = f"of last {lookback_y}" if st_type == "X of last Y weeks down" else "consecutive"
    st.markdown(f'<div class="stbar"><div class="dot {"on" if on else "off"}"></div>'
                f'<span class="stbar-t"><b>{cur}</b> {kind} weeks down · {lbl}</span></div>',
                unsafe_allow_html=True)

    # Price
    st.markdown('<div class="sh">Price · Signal Overlay</div>', unsafe_allow_html=True)
    st.plotly_chart(ch_price(wdf, sigs), use_container_width=True)

    # Rolling
    if st_type == "X of last Y weeks down":
        st.markdown(f'<div class="sh">Down Weeks Counter · Last {lookback_y}</div>', unsafe_allow_html=True)
        st.plotly_chart(ch_rolling(wdf, threshold_x), use_container_width=True)

    # Forward returns — CUSTOM HTML TABLE
    st.markdown('<div class="sh">Forward Returns · All Signals</div>', unsafe_allow_html=True)
    fd = fwd_ret(wdf, sigs, hs, dd, rec)
    st.markdown(build_fwd_table(fd, hs, dd, rec), unsafe_allow_html=True)

    # Summary — CUSTOM HTML TABLE
    st.markdown('<div class="sh">Summary Statistics</div>', unsafe_allow_html=True)
    st.markdown(build_summary_table(fd, hs, dd, rec), unsafe_allow_html=True)

    # Baseline
    if base:
        st.markdown('<div class="sh">Signal vs Unconditional Baseline</div>', unsafe_allow_html=True)
        td = ttest(wdf, sigs, hs)
        st.markdown(build_baseline_table(td), unsafe_allow_html=True)
        sig_h = td[td["p"] < 0.05].index.tolist()
        if sig_h:
            st.success(f"Statistically significant (p < 0.05) at: **{', '.join(sig_h)}**")
        else:
            st.info("No significant difference (p > 0.05). Common with few signals.")

    # Paths
    if pth and len(sigs) > 1:
        st.markdown('<div class="sh">Forward Price Paths · Indexed to 100</div>', unsafe_allow_html=True)
        st.plotly_chart(ch_paths(paths(wdf, sigs, max(hs)), hs), use_container_width=True)

    # Distribution
    st.markdown('<div class="sh">Return Distribution · Signal vs Baseline</div>', unsafe_allow_html=True)
    bl = baseline(wdf, hs) if base else None
    st.plotly_chart(ch_dist(fd, hs, bl), use_container_width=True)

    # Heatmap
    if len(sigs) > 1:
        st.markdown('<div class="sh">Signal Heatmap</div>', unsafe_allow_html=True)
        st.plotly_chart(ch_heat(fd, hs), use_container_width=True)

    csv = fd.copy()
    csv["date"] = csv["date"].dt.strftime("%Y-%m-%d")
    return csv


# ═══════════════════════════════════════════════
# MULTI-TICKER
# ═══════════════════════════════════════════════

def multi(tl, wdfs, asigs, hs):
    st.markdown('<div class="sh">Cross-Ticker Comparison</div>', unsafe_allow_html=True)
    hdr = "<th>Ticker</th><th>N</th><th>Rarity</th>"
    for h in hs: hdr += f"<th>{HL.get(h,f'{h}W')} Avg</th><th>Hit%</th>"
    hdr += "<th>Rec Med</th>"

    body = ""
    for tk in tl:
        if tk not in asigs or not asigs[tk]: continue
        f = fwd_ret(wdfs[tk], asigs[tk], hs, False, True)
        tw = len(wdfs[tk].dropna(subset=["ret"]))
        rar = len(asigs[tk])/tw*100 if tw > 0 else 0
        row = f'<td style="text-align:left" class="gold">{tk.upper()}</td><td>{len(asigs[tk])}</td><td>{rar:.2f}%</td>'
        for h in hs:
            v = f[f"{h}w"].dropna()
            avg = v.mean() if len(v)>0 else np.nan
            hit = (v>0).mean() if len(v)>0 else np.nan
            ac = _cell_class(avg) if pd.notna(avg) else "muted"
            row += f'<td class="{ac}">{_fmt_pct(avg)}</td><td>{hit:.0%}</td>' if pd.notna(avg) else '<td class="muted">—</td><td class="muted">—</td>'
        rv = f["rec"].dropna() if "rec" in f.columns else pd.Series()
        row += f'<td>{rv.median():.0f}w</td>' if len(rv) > 0 else '<td class="muted">—</td>'
        body += f"<tr>{row}</tr>"

    if body:
        st.markdown(f'<table class="ptable"><thead><tr>{hdr}</tr></thead><tbody>{body}</tbody></table>',
                    unsafe_allow_html=True)


# ═══════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════

if run:
    aw, asig, acsv = {}, {}, {}
    for i, tk in enumerate(tickers):
        with st.spinner(f"Loading {tk}..."):
            w = fetch(tk)
        if w.empty: st.error(f"No data for '{tk}'."); continue
        w = prep(w)
        if signal_type == "X of last Y weeks down":
            w, s = sig_xofy(w, threshold_x, lookback_y, gap)
            desc = f"{threshold_x} of {lookback_y} down"
        else:
            w, s = sig_consec(w, consecutive_n, gap)
            desc = f"{consecutive_n} consecutive"
        aw[tk] = w; asig[tk] = s
        if mode == "Single Ticker":
            csv = analyze(tk, w, signal_type, s, sel_h, s_dd, s_rec, s_base, s_pth, desc)
            if csv is not None: acsv[tk] = csv
        else:
            with st.expander(f"**{tk.upper()}** · {len(s)} signals", expanded=(i==0)):
                csv = analyze(tk, w, signal_type, s, sel_h, s_dd, s_rec, s_base, s_pth, desc)
                if csv is not None: acsv[tk] = csv

    if mode == "Multi-Ticker" and len(aw) > 1:
        multi(tickers, aw, asig, sel_h)

    st.markdown("---")
    cols = st.columns(max(len(acsv),1))
    for idx, (tk, csv) in enumerate(acsv.items()):
        with cols[idx % len(cols)]:
            st.download_button(f"◆ {tk.upper()}", csv.to_csv(index=False),
                               f"{tk.replace('^','')}_{desc.replace(' ','_')}.csv",
                               "text/csv", key=f"dl_{tk}")

else:
    # ── LANDING ──
    c1, c2 = st.columns([3, 2])
    with c1:
        st.markdown(f"""
        <div class="sh" style="margin-top:0.5rem">Signal Types</div>
        <p style="color:{P["t2"]}; font-size:0.84rem; line-height:1.7; font-family:'Sora',sans-serif;">
        <strong style="color:{P["text"]}">X of last Y weeks down</strong> —
        e.g. 9 of the last 10 weeks negative. Captures extreme selling
        even with one slightly positive week.<br><br>
        <strong style="color:{P["text"]}">X consecutive weeks down</strong> —
        e.g. 5 straight weeks of losses. Stricter criterion requiring
        an unbroken selling streak.
        </p>

        <div class="sh">Analytical Edge</div>
        <div class="feat-grid">
            <div class="feat"><div class="feat-t">Unconditional Baseline</div><div class="feat-d">Compare signal returns vs any random week</div></div>
            <div class="feat"><div class="feat-t">Welch t-test</div><div class="feat-d">Statistical significance with honest framing</div></div>
            <div class="feat"><div class="feat-t">Recovery Time</div><div class="feat-d">Weeks until price returns to signal level</div></div>
            <div class="feat"><div class="feat-t">Forward Paths</div><div class="feat-d">Indexed trajectories showing dispersion</div></div>
            <div class="feat"><div class="feat-t">Trailing Context</div><div class="feat-d">Damage already priced in at signal date</div></div>
            <div class="feat"><div class="feat-t">Multi-Ticker</div><div class="feat-d">Same signal across tickers simultaneously</div></div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
        <div class="sh" style="margin-top:0.5rem">Quick Start</div>
        <table class="qs-table">
            <tr><th>Signal</th><th>Ticker</th><th>Context</th></tr>
            <tr><td>9 of 10</td><td>^IXIC</td><td>NASDAQ extreme</td></tr>
            <tr><td>5 consec</td><td>^GSPC</td><td>S&P weekly selling</td></tr>
            <tr><td>7 of 10</td><td>^GSPC</td><td>Broad pressure</td></tr>
            <tr><td>4 consec</td><td>QQQ</td><td>Tech streaks</td></tr>
            <tr><td>6 of 8</td><td>IWM</td><td>Small-cap stress</td></tr>
        </table>
        """, unsafe_allow_html=True)
