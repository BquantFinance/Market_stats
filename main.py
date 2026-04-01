import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from scipy import stats as scipy_stats
import copy

st.set_page_config(page_title="Análisis de Patrones de Venta", page_icon="◆", layout="wide")

P = {
    "bg":"#08090C","bg2":"#0C0E12","s1":"#111419","s2":"#161A21","s3":"#1C2029",
    "brd":"#232833","brd2":"#2E3441",
    "text":"#E4E8EF","t2":"#9BA3B5","t3":"#5C6478","t4":"#3A4050",
    "gold":"#D4A843","gold2":"#A88430","gold3":"#7A6020",
    "pos":"#34C88A","neg":"#E55562","blue":"#5B9CF6","cyan":"#4CD4C0",
    "chart_bar":"#3D5A80",
}

_CHART_BASE = dict(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(17,20,25,0.5)",
    font=dict(family="IBM Plex Mono, monospace", color=P["t3"], size=10),
    xaxis=dict(gridcolor="rgba(35,40,51,0.5)", zerolinecolor="rgba(35,40,51,0.7)",
               tickfont=dict(size=9,color=P["t3"]), title_font=dict(size=10,color=P["t3"]), showgrid=True, gridwidth=1),
    yaxis=dict(gridcolor="rgba(35,40,51,0.5)", zerolinecolor="rgba(35,40,51,0.7)",
               tickfont=dict(size=9,color=P["t3"]), title_font=dict(size=10,color=P["t3"]), showgrid=True, gridwidth=1),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0.5, xanchor="center",
                font=dict(size=9,color=P["t2"]), bgcolor="rgba(0,0,0,0)"),
    margin=dict(l=52, r=20, t=30, b=45),
)

def _L(**overrides):
    """Deep-merge chart base with overrides (fixes duplicate yaxis/xaxis)."""
    base = copy.deepcopy(_CHART_BASE)
    for k, v in overrides.items():
        if k in base and isinstance(base[k], dict) and isinstance(v, dict):
            base[k].update(v)
        else:
            base[k] = v
    return base

st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Sora:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@300;400;500;600&display=swap');
    .stApp {{ background:{P["bg"]}; color:{P["text"]}; }}
    .stApp::before {{
        content:''; position:fixed; inset:0;
        background-image: radial-gradient(circle,{P["brd"]} 0.6px,transparent 0.6px);
        background-size:28px 28px; opacity:0.25; pointer-events:none; z-index:0;
    }}
    .stApp::after {{
        content:''; position:fixed; inset:0; opacity:0.018; pointer-events:none; z-index:0;
        background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
        background-repeat:repeat; background-size:256px;
    }}
    .main .block-container {{ padding-top:1rem; max-width:1400px; position:relative; z-index:1; }}
    h1,h2,h3,h4,h5,h6,.stMarkdown h1,.stMarkdown h2,.stMarkdown h3,.stMarkdown h4 {{
        font-family:'Sora',sans-serif !important; color:{P["text"]} !important; letter-spacing:-0.04em;
    }}
    p,li,span,div {{ font-family:'Sora',sans-serif; }}
    ::-webkit-scrollbar {{ width:6px; height:6px; }}
    ::-webkit-scrollbar-track {{ background:{P["bg"]}; }}
    ::-webkit-scrollbar-thumb {{ background:{P["brd2"]}; border-radius:3px; }}
    section[data-testid="stSidebar"] {{ background:{P["s1"]} !important; border-right:1px solid {P["brd"]}; }}
    section[data-testid="stSidebar"] .stMarkdown h3 {{
        font-family:'IBM Plex Mono',monospace !important; font-size:0.62rem !important;
        text-transform:uppercase; letter-spacing:0.18em; color:{P["gold"]} !important;
        font-weight:600; margin-bottom:0.5rem;
    }}
    section[data-testid="stSidebar"] .stRadio label,
    section[data-testid="stSidebar"] .stCheckbox label {{
        font-family:'IBM Plex Mono',monospace !important; font-size:0.78rem !important; color:{P["t2"]} !important;
    }}
    section[data-testid="stSidebar"] hr {{ border-color:{P["brd"]}; margin:0.8rem 0; opacity:0.5; }}
    section[data-testid="stSidebar"] .stNumberInput label,
    section[data-testid="stSidebar"] .stTextInput label,
    section[data-testid="stSidebar"] .stMultiSelect label {{
        font-family:'IBM Plex Mono',monospace !important; font-size:0.72rem !important;
        color:{P["t3"]} !important; text-transform:uppercase; letter-spacing:0.06em;
    }}
    .stButton > button[kind="primary"] {{
        background:linear-gradient(135deg,{P["gold2"]} 0%,{P["gold"]} 100%) !important;
        color:{P["bg"]} !important; font-family:'IBM Plex Mono',monospace !important;
        font-weight:600 !important; font-size:0.72rem !important; letter-spacing:0.14em;
        text-transform:uppercase; border:none !important; border-radius:8px;
        padding:0.7rem 1.4rem !important; transition:all 0.35s cubic-bezier(0.4,0,0.2,1);
        box-shadow:0 2px 12px rgba(212,168,67,0.15);
    }}
    .stButton > button[kind="primary"]:hover {{
        box-shadow:0 4px 28px rgba(212,168,67,0.3); transform:translateY(-2px);
    }}
    .stDownloadButton > button {{
        background:transparent !important; color:{P["gold"]} !important;
        border:1px solid {P["brd2"]} !important; font-family:'IBM Plex Mono',monospace !important;
        font-size:0.7rem !important; letter-spacing:0.06em; border-radius:8px; transition:all 0.3s ease;
    }}
    .stDownloadButton > button:hover {{ border-color:{P["gold2"]} !important; box-shadow:0 0 16px rgba(212,168,67,0.12); }}
    div[data-testid="stDataFrame"] {{ border:1px solid {P["brd"]}; border-radius:10px; overflow:hidden; }}
    div[data-testid="stAlert"] {{ border-radius:10px; font-family:'Sora',sans-serif; font-size:0.82rem; }}
    details {{ border:1px solid {P["brd"]} !important; border-radius:12px !important; background:{P["s1"]} !important; }}

    .hero {{
        position:relative; padding:2.5rem 3rem 2.2rem; border-radius:20px; margin-bottom:1.5rem; overflow:hidden;
        background:linear-gradient(160deg,{P["s1"]} 0%,{P["bg2"]} 50%,#100D14 100%);
        border:1px solid {P["brd"]}; animation:hi 0.8s ease-out;
    }}
    @keyframes hi {{ from{{opacity:0;transform:translateY(12px)}} to{{opacity:1;transform:translateY(0)}} }}
    .hero::before {{
        content:''; position:absolute; top:-40%; right:-15%; width:600px; height:600px;
        background:radial-gradient(circle,rgba(212,168,67,0.04) 0%,transparent 55%); pointer-events:none;
    }}
    .hero-pip {{
        display:inline-flex; align-items:center; gap:0.45rem;
        font-family:'IBM Plex Mono',monospace; font-size:0.58rem; font-weight:500;
        letter-spacing:0.2em; text-transform:uppercase; color:{P["gold"]};
        background:rgba(212,168,67,0.08); border:1px solid rgba(212,168,67,0.18);
        padding:0.3rem 0.9rem; border-radius:100px; margin-bottom:1rem; animation:hi 0.8s ease-out 0.15s both;
    }}
    .hero-pip::before {{ content:'◆'; font-size:0.5rem; }}
    .hero h1 {{
        font-family:'Sora',sans-serif !important; font-size:2.1rem !important; font-weight:800 !important;
        margin:0.7rem 0 0.6rem !important;
        background:linear-gradient(135deg,#fff 20%,{P["gold"]} 90%);
        -webkit-background-clip:text; -webkit-text-fill-color:transparent;
        line-height:1.12; animation:hi 0.8s ease-out 0.25s both;
    }}
    .hero-sub {{ color:{P["t2"]}; font-family:'Sora',sans-serif; font-size:0.84rem; line-height:1.65; max-width:680px; animation:hi 0.8s ease-out 0.35s both; }}

    .cards {{ display:flex; gap:0.55rem; margin:0.6rem 0 1rem; flex-wrap:wrap; animation:hi 0.6s ease-out 0.1s both; }}
    .sc {{
        flex:1; min-width:120px; background:linear-gradient(145deg,{P["s1"]} 0%,{P["s2"]} 100%);
        border:1px solid {P["brd"]}; border-radius:14px; padding:1rem 1.1rem; text-align:center;
        transition:all 0.35s cubic-bezier(0.4,0,0.2,1);
    }}
    .sc:hover {{ transform:translateY(-2px); }}
    .sc-l {{ font-family:'IBM Plex Mono',monospace; font-size:0.55rem; font-weight:500; text-transform:uppercase; letter-spacing:0.16em; color:{P["t4"]}; margin-bottom:0.35rem; }}
    .sc-v {{ font-family:'IBM Plex Mono',monospace; font-size:1.3rem; font-weight:600; color:{P["text"]}; }}
    .sc-v.gd {{ color:{P["gold"]}; }} .sc-v.sm {{ font-size:0.95rem; }}

    .stbar {{
        background:{P["s1"]}; border:1px solid {P["brd"]}; border-radius:12px;
        padding:0.75rem 1.2rem; margin:0.5rem 0 1rem; display:flex; align-items:center; gap:0.75rem;
        font-family:'IBM Plex Mono',monospace; font-size:0.78rem; animation:hi 0.6s ease-out 0.2s both;
    }}
    .dot {{ width:8px; height:8px; border-radius:50%; flex-shrink:0; }}
    .dot.on {{ background:{P["neg"]}; box-shadow:0 0 10px rgba(229,85,98,0.5),0 0 3px rgba(229,85,98,0.8); animation:blink 2s ease-in-out infinite; }}
    .dot.off {{ background:{P["pos"]}; box-shadow:0 0 6px rgba(52,200,138,0.3); }}
    @keyframes blink {{ 0%,100%{{opacity:1}} 50%{{opacity:0.35}} }}
    .stbar-t {{ color:{P["t2"]}; }} .stbar-t b {{ color:{P["text"]}; font-weight:600; }}
    .stbar-t .on-lbl {{ color:{P["neg"]}; font-weight:600; text-transform:uppercase; letter-spacing:0.1em; font-size:0.7rem; }}

    .sh {{
        font-family:'IBM Plex Mono',monospace; font-size:0.58rem; font-weight:600;
        text-transform:uppercase; letter-spacing:0.2em; color:{P["gold2"]};
        margin:2.2rem 0 0.9rem; padding-bottom:0.6rem; border-bottom:1px solid {P["brd"]};
        display:flex; align-items:center; gap:0.5rem;
    }}
    .sh::before {{ content:''; width:3px; height:12px; background:{P["gold"]}; border-radius:2px; flex-shrink:0; }}

    .ptable {{
        width:100%; border-collapse:separate; border-spacing:0;
        font-family:'IBM Plex Mono',monospace; font-size:0.76rem;
        background:{P["s1"]}; border:1px solid {P["brd"]}; border-radius:12px; overflow:hidden; margin:0.4rem 0 1rem;
    }}
    .ptable thead th {{
        padding:0.65rem 0.7rem; text-align:right; font-size:0.58rem; font-weight:600;
        text-transform:uppercase; letter-spacing:0.12em; color:{P["t4"]};
        background:{P["s2"]}; border-bottom:1px solid {P["brd"]}; position:sticky; top:0; z-index:2;
    }}
    .ptable thead th:first-child {{ text-align:left; }}
    .ptable tbody td {{
        padding:0.5rem 0.7rem; text-align:right; color:{P["t2"]};
        border-bottom:1px solid rgba(35,40,51,0.35); transition:background 0.15s ease; white-space:nowrap;
    }}
    .ptable tbody td:first-child {{ text-align:left; color:{P["text"]}; font-weight:500; }}
    .ptable tbody tr:last-child td {{ border-bottom:none; }}
    .ptable tbody tr:hover td {{ background:rgba(212,168,67,0.03); }}
    .ptable .pos {{ color:{P["pos"]}; }} .ptable .neg {{ color:{P["neg"]}; }}
    .ptable .c-pos {{ background:rgba(52,200,138,0.12); color:{P["pos"]}; }}
    .ptable .c-neg {{ background:rgba(229,85,98,0.12); color:{P["neg"]}; }}
    .ptable .c-pos-s {{ background:rgba(52,200,138,0.22); color:#fff; }}
    .ptable .c-neg-s {{ background:rgba(229,85,98,0.22); color:#fff; }}
    .ptable .c-pos-h {{ background:rgba(52,200,138,0.35); color:#fff; font-weight:500; }}
    .ptable .c-neg-h {{ background:rgba(229,85,98,0.35); color:#fff; font-weight:500; }}
    .ptable .gold {{ color:{P["gold"]}; }} .ptable .muted {{ color:{P["t4"]}; }}
    .ptable .highlight {{ background:rgba(212,168,67,0.08); }}
    .ptable tfoot td {{
        padding:0.6rem 0.7rem; text-align:right; font-weight:600; color:{P["text"]};
        border-top:1px solid {P["brd"]}; background:{P["s2"]};
    }}
    .ptable tfoot td:first-child {{ text-align:left; }}
    .tbl-wrap {{ max-height:520px; overflow:auto; border-radius:12px; border:1px solid {P["brd"]}; margin:0.4rem 0 1rem; }}
    .tbl-wrap .ptable {{ border:none; border-radius:0; margin:0; }}

    .boot-box {{
        background:{P["s1"]}; border:1px solid {P["brd"]}; border-radius:12px;
        padding:1rem 1.3rem; margin:0.5rem 0 1rem; font-family:'IBM Plex Mono',monospace;
    }}
    .boot-box .bb-row {{ display:flex; justify-content:space-between; padding:0.3rem 0; font-size:0.78rem; }}
    .boot-box .bb-label {{ color:{P["t3"]}; }} .boot-box .bb-val {{ color:{P["text"]}; font-weight:500; }}
    .boot-box .bb-val.sig {{ color:{P["gold"]}; font-weight:600; }}

    .feat-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:0.6rem; margin:0.8rem 0; }}
    .feat {{ background:{P["s1"]}; border:1px solid {P["brd"]}; border-radius:12px; padding:1rem 1.1rem; transition:border-color 0.3s ease; }}
    .feat:hover {{ border-color:{P["brd2"]}; }}
    .feat-t {{ font-family:'Sora',sans-serif; font-weight:700; font-size:0.82rem; color:{P["text"]}; margin-bottom:0.2rem; }}
    .feat-d {{ font-family:'Sora',sans-serif; font-size:0.74rem; color:{P["t3"]}; line-height:1.5; }}
    .qs-table {{ width:100%; border-collapse:separate; border-spacing:0; font-family:'IBM Plex Mono',monospace; font-size:0.76rem; }}
    .qs-table th {{ text-align:left; padding:0.55rem 0.8rem; color:{P["gold2"]}; font-size:0.58rem; font-weight:600; text-transform:uppercase; letter-spacing:0.12em; border-bottom:1px solid {P["brd"]}; }}
    .qs-table td {{ padding:0.5rem 0.8rem; color:{P["t2"]}; border-bottom:1px solid rgba(35,40,51,0.3); }}
    .qs-table tr:hover td {{ color:{P["text"]}; }}
</style>
""", unsafe_allow_html=True)

# ═══ HERO ═══
st.markdown("""
<div class="hero">
    <div class="hero-pip">Análisis Cuantitativo de Señales</div>
    <h1>Analizador de Patrones<br>de Venta Semanal</h1>
    <p class="hero-sub">
        Clústeres extremos de venta semanal · Retornos futuros · Validación bootstrap ·
        Análisis cross-asset · Curvas underwater
    </p>
</div>
""", unsafe_allow_html=True)

# ═══ SIDEBAR ═══
with st.sidebar:
    st.markdown("### Configuración")
    mode = st.radio("Modo", ["Ticker Único","Multi-Ticker"], horizontal=True)
    if mode == "Ticker Único":
        ti = st.text_input("Ticker", "^IXIC", help="^IXIC=NASDAQ · ^GSPC=S&P500")
        tickers = [ti.strip()]
    else:
        ti = st.text_input("Tickers", "^IXIC, ^GSPC, SPY, QQQ")
        tickers = [t.strip() for t in ti.split(",") if t.strip()]

    st.markdown("---")
    st.markdown("### Tipo de Señal")
    signal_type = st.radio("Tipo", ["X de últimas Y semanas bajistas","X semanas consecutivas bajistas"])
    if signal_type == "X de últimas Y semanas bajistas":
        c1,c2 = st.columns(2)
        with c1: lookback_y = st.number_input("Ventana (Y)",2,52,10,1)
        with c2: threshold_x = st.number_input("Mín Bajistas (X)",1,52,9,1)
        if threshold_x > lookback_y: st.error("X > Y"); st.stop()
    else:
        consecutive_n = st.number_input("Semanas consecutivas",2,52,5,1)

    st.markdown("---")
    st.markdown("### Filtro de Magnitud")
    mag_filter = st.number_input("Caída mínima semanal %", 0.0, 20.0, 0.0, 0.1,
                                  help="0 = cualquier semana negativa. Ej: 0.5 = solo semanas con caída ≥0.5%")

    st.markdown("---")
    st.markdown("### Horizontes")
    DEF_H = [1,2,3,4,8,13,26,39,52]
    HL = {1:"1S",2:"2S",3:"3S",4:"1M",8:"2M",13:"3M",26:"6M",39:"9M",52:"1A"}
    sel_h = st.multiselect("Semanas forward", DEF_H, DEF_H,
                           format_func=lambda x: f"{HL.get(x,str(x)+'S')} ({x}s)")
    if not sel_h: st.error("Selecciona ≥1"); st.stop()
    sel_h = sorted(sel_h)

    st.markdown("---")
    st.markdown("### Visualización")
    s_dd   = st.checkbox("Máx Drawdown", True)
    s_rec  = st.checkbox("Tiempo de Recuperación", True)
    s_base = st.checkbox("Baseline Incondicional", True)
    s_pth  = st.checkbox("Trayectorias de Precio", True)
    s_boot = st.checkbox("Validación Bootstrap", True, help="Test de 10.000 permutaciones")
    s_cross = st.checkbox("Análisis Cross-Asset", True)
    s_uw   = st.checkbox("Curvas Underwater", True)

    cross_tickers_input = ""
    if s_cross:
        cross_tickers_input = st.text_input("Tickers cross-asset", "^VIX, TLT, GLD, SPY",
                                             help="Activos a analizar cuando la señal se activa")

    gap_val = st.number_input("Gap mín entre señales (s)",0,52,4,1)
    run = st.button("Ejecutar Análisis", type="primary", use_container_width=True)

# ═══════════════════════════════════════════════
# ENGINE
# ═══════════════════════════════════════════════

@st.cache_data(ttl=3600, show_spinner=False)
def fetch(tk):
    r = yf.download(tk, period="max", auto_adjust=True, progress=False)
    if r.empty: return pd.DataFrame()
    if isinstance(r.columns, pd.MultiIndex): r.columns = r.columns.get_level_values(0)
    return r["Close"].resample("W-FRI").last().dropna().to_frame("Close")

def prep(df, mag=0.0):
    df = df.copy()
    df["ret"] = df["Close"].pct_change()
    df["dn"] = (df["ret"] < -mag/100).astype(int)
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
        r = {"date":d, "price":p}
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

def bl_baseline(df, hs):
    c = df["Close"]; b = {}
    for h in hs:
        f = (c.shift(-h)/c-1).dropna()
        b[HL.get(h,f"{h}S")] = {"avg":f.mean(),"med":f.median(),"pos":(f>0).mean()}
    return pd.DataFrame(b).T

def ttest(df, sd, hs):
    c = df["Close"]; res = {}
    for h in hs:
        lb = HL.get(h,f"{h}S")
        af = (c.shift(-h)/c-1).dropna()
        sf = pd.Series([c.iloc[c.index.get_loc(d)+h]/c.iloc[c.index.get_loc(d)]-1
                        for d in sd if c.index.get_loc(d)+h < len(c)]).dropna()
        if len(sf) >= 2: ts, pv = scipy_stats.ttest_ind(sf, af, equal_var=False)
        else: ts = pv = np.nan
        res[lb] = {"sig_avg":sf.mean() if len(sf)>0 else np.nan, "base_avg":af.mean(),
                    "diff":(sf.mean()-af.mean()) if len(sf)>0 else np.nan,
                    "t":ts, "p":pv, "n":len(sf)}
    return pd.DataFrame(res).T

def get_paths(df, sd, mw):
    c = df["Close"]; ps = {}
    for d in sd:
        i = c.index.get_loc(d); e = min(i+mw+1, len(c))
        p = c.iloc[i:e]; ps[d.strftime("%Y-%m-%d")] = (p/p.iloc[0]*100).values
    return ps

@st.cache_data(ttl=3600, show_spinner=False)
def bootstrap_test(df_close_values, df_close_index, signal_dates_str, horizons_tuple, n_perms=10000):
    c_vals = df_close_values; c_idx = df_close_index
    signal_dates = pd.to_datetime(signal_dates_str)
    horizons = list(horizons_tuple)
    n_sig = len(signal_dates); max_h = max(horizons)
    real_avgs = {}
    for h in horizons:
        lb = HL.get(h, f"{h}S")
        rets = []
        for d in signal_dates:
            idx = c_idx.get_loc(d); t = idx+h
            if t < len(c_vals): rets.append(c_vals[t]/c_vals[idx]-1)
        real_avgs[lb] = np.mean(rets) if rets else np.nan
    valid = list(range(10, len(c_vals)-max_h))
    if len(valid) < n_sig: return real_avgs, {}, {}
    rng = np.random.default_rng(42)
    boot_dist = {HL.get(h,f"{h}S"):[] for h in horizons}
    for _ in range(n_perms):
        si = rng.choice(valid, size=n_sig, replace=False)
        for h in horizons:
            lb = HL.get(h,f"{h}S")
            rets = [(c_vals[i+h]/c_vals[i]-1) for i in si if i+h < len(c_vals)]
            boot_dist[lb].append(np.mean(rets) if rets else np.nan)
    pctls = {}
    for lb in boot_dist:
        arr = np.array(boot_dist[lb]); arr = arr[~np.isnan(arr)]
        if len(arr)>0 and not np.isnan(real_avgs.get(lb,np.nan)):
            pctls[lb] = np.mean(arr <= real_avgs[lb])*100
        else: pctls[lb] = np.nan
    return real_avgs, boot_dist, pctls

@st.cache_data(ttl=3600, show_spinner=False)
def fetch_cross(cross_str):
    tks = [t.strip() for t in cross_str.split(",") if t.strip()]
    dfs = {}
    for tk in tks:
        raw = yf.download(tk, period="max", auto_adjust=True, progress=False)
        if raw.empty: continue
        if isinstance(raw.columns, pd.MultiIndex): raw.columns = raw.columns.get_level_values(0)
        dfs[tk] = raw["Close"].resample("W-FRI").last().dropna()
    return dfs

def cross_ret(signal_dates, cross_dfs, horizons):
    key_h = [h for h in [4,13,26] if h in horizons]
    if not key_h: key_h = horizons[:3]
    rows = []
    for d in signal_dates:
        row = {"date":d}
        for tk, s in cross_dfs.items():
            if d not in s.index:
                mask = s.index[s.index <= d]
                if len(mask)==0: continue
                nearest = mask[-1]
            else: nearest = d
            idx = s.index.get_loc(nearest); p = s.iloc[idx]
            for h in key_h:
                t = idx+h; lb = f"{tk}_{HL.get(h,f'{h}S')}"
                row[lb] = (s.iloc[t]/p-1) if t < len(s) else np.nan
        rows.append(row)
    return pd.DataFrame(rows), key_h

def underwater(df, signal_dates, max_w):
    c = df["Close"]; curves = {}
    for d in signal_dates:
        idx = c.index.get_loc(d); p0 = c.iloc[idx]
        end = min(idx+max_w+1, len(c))
        ret = c.iloc[idx:end].values / p0 - 1
        curves[d.strftime("%Y-%m-%d")] = {"ret":ret, "uw":np.minimum.accumulate(ret)}
    return curves

# ═══════════════════════════════════════════════
# TABLE + CHART BUILDERS
# ═══════════════════════════════════════════════

def _cc(v):
    if pd.isna(v): return "muted"
    a = abs(v)
    if v>0: return "c-pos-h" if a>0.15 else "c-pos-s" if a>0.05 else "c-pos"
    if v<0: return "c-neg-h" if a>0.15 else "c-neg-s" if a>0.05 else "c-neg"
    return ""

def _fp(v):
    if pd.isna(v): return "—"
    return f"{v:+.2%}" if v!=0 else "0.00%"

def build_fwd(fdf, hs, dd, rec):
    cols = [("Fecha","date","dt"),("Precio","price","pr"),("Trailing 10s","trail","pct")]
    for h in hs: cols.append((HL.get(h,f"{h}S"), f"{h}w", "pct"))
    if dd:
        if "mloss" in fdf.columns: cols.append(("Máx Pérdida","mloss","pct"))
        if "mdd" in fdf.columns: cols.append(("Máx DD","mdd","pct"))
    if rec and "rec" in fdf.columns: cols.append(("Recuperación","rec","rc"))
    hdr = "".join(f'<th>{c[0]}</th>' for c in cols)
    body = ""
    for _, row in fdf.iterrows():
        cells = ""
        for nm,k,fmt in cols:
            v = row.get(k, np.nan)
            if fmt=="dt": cells += f'<td style="text-align:left">{v.strftime("%Y-%m-%d") if pd.notna(v) else "—"}</td>'
            elif fmt=="pr": cells += f'<td>{v:.2f}</td>'
            elif fmt=="pct": cells += f'<td class="{_cc(v)}">{_fp(v)}</td>'
            elif fmt=="rc": cells += f'<td class="muted">{"—" if pd.isna(v) else f"{int(v)}s"}</td>'
        body += f"<tr>{cells}</tr>\n"
    fc = ""
    for nm,k,fmt in cols:
        if fmt=="dt": fc += f'<td style="text-align:left">Resumen (N={len(fdf)})</td>'
        elif fmt=="pr": fc += "<td></td>"
        elif fmt=="pct":
            vs = fdf[k].dropna()
            if len(vs)>0:
                a=vs.mean(); h_r=(vs>0).mean()
                fc += f'<td><span class="{"pos" if a>0 else "neg"}">{a:+.2%}</span><br><span class="muted" style="font-size:0.6rem">{h_r:.0%} pos</span></td>'
            else: fc += '<td class="muted">—</td>'
        elif fmt=="rc":
            vs = fdf[k].dropna()
            fc += f'<td>{vs.median():.0f}s med</td>' if len(vs)>0 else '<td class="muted">—</td>'
    return f'<div class="tbl-wrap"><table class="ptable"><thead><tr>{hdr}</tr></thead><tbody>{body}</tbody><tfoot><tr>{fc}</tr></tfoot></table></div>'

def build_summ(fdf, hs, dd, rec):
    metrics = [("Trailing 10s","trail")]
    for h in hs: metrics.append((HL.get(h,f"{h}S"), f"{h}w"))
    if dd:
        if "mloss" in fdf.columns: metrics.append(("Máx Pérdida","mloss"))
        if "mdd" in fdf.columns: metrics.append(("Máx DD","mdd"))
    hdr = "<th>Métrica</th><th>Media</th><th>Mediana</th><th>% Pos</th><th>Mejor</th><th>Peor</th>"
    if rec and "rec" in fdf.columns: hdr += "<th>Rec Med</th>"
    body = ""
    for nm,k in metrics:
        v = fdf[k].dropna()
        if len(v)==0:
            body += f'<tr><td style="text-align:left">{nm}</td>'+'<td class="muted">—</td>'*5
            if rec and "rec" in fdf.columns: body += '<td></td>'
            body += '</tr>'; continue
        a,m,ps,b,w = v.mean(),v.median(),(v>0).mean(),v.max(),v.min()
        body += f'<tr><td style="text-align:left">{nm}</td><td class="{_cc(a)}">{_fp(a)}</td><td class="{_cc(m)}">{_fp(m)}</td><td>{ps:.0%}</td><td class="pos">{_fp(b)}</td><td class="neg">{_fp(w)}</td>'
        if rec and "rec" in fdf.columns: body += '<td></td>'
        body += '</tr>'
    if rec and "rec" in fdf.columns:
        rv = fdf["rec"].dropna()
        if len(rv)>0:
            pr = fdf["rec"].notna().mean()
            body += f'<tr><td style="text-align:left">Recuperación</td><td>{rv.mean():.1f}s</td><td>{rv.median():.0f}s</td><td>{pr:.0%} rec</td><td class="pos">{rv.min():.0f}s</td><td class="neg">{rv.max():.0f}s</td><td>{rv.median():.0f}s</td></tr>'
    return f'<table class="ptable"><thead><tr>{hdr}</tr></thead><tbody>{body}</tbody></table>'

def build_bl_tbl(tdf):
    hdr = "<th>Horizonte</th><th>Señal Avg</th><th>Baseline Avg</th><th>Diff</th><th>t-stat</th><th>p-valor</th><th>N</th>"
    body = ""
    for idx,row in tdf.iterrows():
        dc = _cc(row["diff"]) if pd.notna(row["diff"]) else "muted"
        pc = "highlight" if pd.notna(row["p"]) and row["p"]<0.05 else ""
        body += f'<tr><td style="text-align:left">{idx}</td><td class="{_cc(row["sig_avg"])}">{_fp(row["sig_avg"])}</td><td>{_fp(row["base_avg"])}</td><td class="{dc}">{_fp(row["diff"])}</td><td>{row["t"]:.2f}</td><td class="{pc}">{"—" if pd.isna(row["p"]) else f"{row['p']:.4f}"}</td><td>{row["n"]:.0f}</td></tr>'
    return f'<table class="ptable"><thead><tr>{hdr}</tr></thead><tbody>{body}</tbody></table>'

def build_cross_tbl(cadf, cross_dfs, key_h):
    ca_tks = list(cross_dfs.keys())
    hdr = '<th>Fecha</th>'
    for tk in ca_tks:
        for h in key_h: hdr += f'<th>{tk} {HL.get(h,f"{h}S")}</th>'
    body = ""
    for _,row in cadf.iterrows():
        cells = f'<td style="text-align:left">{row["date"].strftime("%Y-%m-%d")}</td>'
        for tk in ca_tks:
            for h in key_h:
                k = f"{tk}_{HL.get(h,f'{h}S')}"; v = row.get(k, np.nan)
                cells += f'<td class="{_cc(v)}">{_fp(v)}</td>'
        body += f"<tr>{cells}</tr>"
    fc = f'<td style="text-align:left">Media (N={len(cadf)})</td>'
    for tk in ca_tks:
        for h in key_h:
            k = f"{tk}_{HL.get(h,f'{h}S')}"
            if k in cadf.columns:
                vs = cadf[k].dropna()
                if len(vs)>0: a=vs.mean(); fc += f'<td class="{_cc(a)}">{_fp(a)}</td>'
                else: fc += '<td class="muted">—</td>'
            else: fc += '<td class="muted">—</td>'
    return f'<div class="tbl-wrap"><table class="ptable"><thead><tr>{hdr}</tr></thead><tbody>{body}</tbody><tfoot><tr>{fc}</tr></tfoot></table></div>'

# ─── CHARTS (using _L for safe layout merge) ───

def ch_price(df, sigs):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df.index,y=df["Close"],mode="lines",name="Precio",
                             line=dict(color=P["blue"],width=1.6),
                             hovertemplate="%{x|%Y-%m-%d}<br>%{y:.2f}<extra></extra>"))
    sp = [df.loc[d,"Close"] for d in sigs]
    fig.add_trace(go.Scatter(x=sigs,y=sp,mode="markers",name="Señal",
                             marker=dict(color=P["neg"],size=8,symbol="diamond",
                                         line=dict(color=P["bg"],width=1.5)),
                             hovertemplate="%{x|%Y-%m-%d}<br>%{y:.2f}<extra></extra>"))
    fig.update_layout(**_L(height=370, yaxis=dict(type="log",title="Precio (log)")))
    return fig

def ch_rolling(df, thr):
    clr = [P["gold"] if v >= thr else P["chart_bar"] for v in df["rd"].fillna(0)]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=df.index,y=df["rd"],marker_color=clr))
    fig.add_hline(y=thr,line_dash="dot",line_color=P["gold2"],line_width=1,
                  annotation_text=f"≥ {thr}",annotation_font=dict(color=P["gold2"],size=9))
    fig.update_layout(**_L(height=220, showlegend=False, yaxis=dict(title="Semanas bajistas")))
    return fig

def ch_paths(ps):
    fig = go.Figure()
    for lb,p in ps.items():
        clr = P["pos"] if p[-1]>=100 else P["neg"]
        fig.add_trace(go.Scatter(x=list(range(len(p))),y=p,mode="lines",name=lb,
                                 line=dict(width=1.2,color=clr),opacity=0.35))
    ml = max(len(p) for p in ps.values())
    av = [np.mean([p[i] for p in ps.values() if i<len(p)]) for i in range(ml)]
    md = [np.median([p[i] for p in ps.values() if i<len(p)]) for i in range(ml)]
    fig.add_trace(go.Scatter(x=list(range(len(av))),y=av,mode="lines",name="Media",line=dict(width=3,color=P["gold"])))
    fig.add_trace(go.Scatter(x=list(range(len(md))),y=md,mode="lines",name="Mediana",line=dict(width=2.5,color=P["cyan"],dash="dot")))
    fig.add_hline(y=100,line_dash="dash",line_color=P["brd2"],line_width=1)
    fig.update_layout(**_L(height=390, xaxis=dict(title="Semanas →"), yaxis=dict(title="Indexado (100)")))
    return fig

def ch_dist(fdf, hs, bl=None):
    avgs = [fdf[f"{h}w"].dropna().mean()*100 for h in hs]
    meds = [fdf[f"{h}w"].dropna().median()*100 for h in hs]
    xl = [HL.get(h,f"{h}S") for h in hs]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=xl,y=avgs,name="Media Señal",
                         marker_color=[P["pos"] if v>=0 else P["neg"] for v in avgs],opacity=0.85))
    if bl is not None:
        bv = [bl.loc[HL.get(h,f"{h}S"),"avg"]*100 for h in hs]
        fig.add_trace(go.Bar(x=xl,y=bv,name="Baseline",marker_color=P["chart_bar"],opacity=0.5))
    fig.add_trace(go.Scatter(x=xl,y=meds,name="Mediana Señal",mode="lines+markers",
                             line=dict(color=P["gold"],width=2.5),marker=dict(size=6)))
    fig.add_hline(y=0,line_dash="dash",line_color=P["brd2"],line_width=1)
    fig.update_layout(**_L(height=310, barmode="group", yaxis=dict(title="Retorno %"), xaxis=dict(title="Horizonte")))
    return fig

def ch_heat(fdf, hs):
    rc = [f"{h}w" for h in hs]; hm = fdf[rc].copy()
    hm.index = [d.strftime("%Y-%m-%d") for d in fdf["date"]]
    fig = go.Figure(data=go.Heatmap(
        z=hm.values*100, x=[HL.get(h,f"{h}S") for h in hs], y=hm.index,
        colorscale=[[0,P["neg"]],[0.5,P["s1"]],[1,P["pos"]]],zmid=0,
        text=[[f"{v:.1f}%" if not np.isnan(v) else "" for v in row] for row in hm.values*100],
        texttemplate="%{text}",textfont=dict(size=10,family="IBM Plex Mono"),
        colorbar=dict(title="Ret%",ticksuffix="%",tickfont=dict(size=8),len=0.6),
    ))
    fig.update_layout(**_L(height=max(240,36*len(hm)), yaxis=dict(autorange="reversed")))
    return fig

def ch_boot(bd, ra, pct, hlabel):
    dist = np.array(bd[hlabel]); dist = dist[~np.isnan(dist)]
    real = ra[hlabel]; pc = pct[hlabel]
    fig = go.Figure()
    fig.add_trace(go.Histogram(x=dist*100,nbinsx=80,name="Muestras aleatorias",
                               marker_color=P["chart_bar"],opacity=0.7))
    fig.add_vline(x=real*100,line_color=P["gold"],line_width=2.5,
                  annotation_text=f"Señal: {real*100:.2f}% (P{pc:.0f})",
                  annotation_font=dict(color=P["gold"],size=11,family="IBM Plex Mono"),
                  annotation_position="top")
    fig.add_vline(x=np.median(dist)*100,line_color=P["t3"],line_width=1,line_dash="dash",
                  annotation_text="Mediana aleatoria",
                  annotation_font=dict(color=P["t3"],size=9,family="IBM Plex Mono"),
                  annotation_position="bottom")
    fig.update_layout(**_L(height=300, showlegend=False, xaxis=dict(title=f"{hlabel} Retorno Medio (%)"), yaxis=dict(title="Frecuencia")))
    return fig

def ch_uw(uw_curves):
    fig = go.Figure(); max_len = 0
    for lb,data in uw_curves.items():
        uw = data["uw"]*100; max_len = max(max_len, len(uw))
        fig.add_trace(go.Scatter(x=list(range(len(uw))),y=uw,mode="lines",name=lb,
                                 line=dict(width=1.2,color=P["neg"]),opacity=0.35))
    avg_uw = [np.mean([d["uw"][i]*100 for d in uw_curves.values() if i<len(d["uw"])]) for i in range(max_len)]
    med_uw = [np.median([d["uw"][i]*100 for d in uw_curves.values() if i<len(d["uw"])]) for i in range(max_len)]
    fig.add_trace(go.Scatter(x=list(range(len(avg_uw))),y=avg_uw,mode="lines",name="Media DD",line=dict(width=3,color=P["gold"])))
    fig.add_trace(go.Scatter(x=list(range(len(med_uw))),y=med_uw,mode="lines",name="Mediana DD",line=dict(width=2.5,color=P["cyan"],dash="dot")))
    fig.add_hline(y=0,line_dash="dash",line_color=P["brd2"],line_width=1)
    fig.update_layout(**_L(height=370, xaxis=dict(title="Semanas tras señal →"), yaxis=dict(title="Drawdown desde señal (%)")))
    return fig

# ═══════════════════════════════════════════════
# ANÁLISIS
# ═══════════════════════════════════════════════

def analyze(tk, wdf, st_type, sigs, hs, dd, rec, base, pth, boot, cross, cross_in, uw, desc, mag):
    tw = len(wdf.dropna(subset=["ret"]))
    rar = len(sigs)/tw*100 if tw > 0 else 0
    mag_txt = f" (≥{mag:.1f}%)" if mag > 0 else ""

    st.markdown(f"""
    <div class="cards">
        <div class="sc"><div class="sc-l">Ticker</div><div class="sc-v gd">{tk.upper()}</div></div>
        <div class="sc"><div class="sc-l">Señal</div><div class="sc-v sm">{desc}{mag_txt}</div></div>
        <div class="sc"><div class="sc-l">Histórico</div><div class="sc-v">{wdf.index[0].strftime('%Y')}–{wdf.index[-1].strftime('%Y')}</div></div>
        <div class="sc"><div class="sc-l">Señales</div><div class="sc-v">{len(sigs)}</div></div>
        <div class="sc"><div class="sc-l">Rareza</div><div class="sc-v">{rar:.2f}%</div></div>
    </div>""", unsafe_allow_html=True)

    if not sigs:
        st.warning("No se encontraron señales. Prueba a relajar los criterios."); return None

    if st_type == "X de últimas Y semanas bajistas":
        cur = int(wdf["rd"].iloc[-1]) if pd.notna(wdf["rd"].iloc[-1]) else 0
        on = cur >= threshold_x
        kind = f"de últimas {lookback_y}"
    else:
        cur = int(wdf["cd"].iloc[-1]) if pd.notna(wdf["cd"].iloc[-1]) else 0
        on = cur >= consecutive_n
        kind = "consecutivas"
    lbl = f'<span class="on-lbl">Señal Activa</span>' if on else "Inactiva"
    st.markdown(f'<div class="stbar"><div class="dot {"on" if on else "off"}"></div>'
                f'<span class="stbar-t"><b>{cur}</b> semanas bajistas {kind} · {lbl}</span></div>',
                unsafe_allow_html=True)

    st.markdown('<div class="sh">Precio · Señales</div>', unsafe_allow_html=True)
    st.plotly_chart(ch_price(wdf, sigs), use_container_width=True)

    if st_type == "X de últimas Y semanas bajistas":
        st.markdown(f'<div class="sh">Contador de Semanas Bajistas · Últimas {lookback_y}</div>', unsafe_allow_html=True)
        st.plotly_chart(ch_rolling(wdf, threshold_x), use_container_width=True)

    st.markdown('<div class="sh">Retornos Futuros · Todas las Señales</div>', unsafe_allow_html=True)
    fd = fwd_ret(wdf, sigs, hs, dd, rec)
    st.markdown(build_fwd(fd, hs, dd, rec), unsafe_allow_html=True)

    st.markdown('<div class="sh">Estadísticas Resumen</div>', unsafe_allow_html=True)
    st.markdown(build_summ(fd, hs, dd, rec), unsafe_allow_html=True)

    if base:
        st.markdown('<div class="sh">Señal vs Baseline Incondicional</div>', unsafe_allow_html=True)
        td = ttest(wdf, sigs, hs)
        st.markdown(build_bl_tbl(td), unsafe_allow_html=True)
        sig_h = td[td["p"]<0.05].index.tolist()
        if sig_h: st.success(f"Estadísticamente significativo (p < 0.05) en: **{', '.join(sig_h)}**")
        else: st.info("Sin diferencia significativa (p > 0.05). Habitual con pocas señales.")

    # Bootstrap
    if boot and len(sigs) >= 2:
        st.markdown('<div class="sh">Validación Bootstrap · 10.000 Permutaciones</div>', unsafe_allow_html=True)
        st.caption("Si los retornos de la señal fueran aleatorios, ¿dónde caerían en 10.000 muestras al azar del mismo tamaño?")
        with st.spinner("Ejecutando bootstrap..."):
            c_vals = wdf["Close"].values; c_idx = wdf["Close"].index
            sd_str = [d.isoformat() for d in sigs]
            ra, bd, pct = bootstrap_test(tuple(c_vals), c_idx, tuple(sd_str), tuple(hs), 10000)
        if bd:
            bh = [h for h in [4,13,26,52] if h in hs]
            if not bh: bh = hs[:3]
            bcols = st.columns(len(bh))
            for i,h in enumerate(bh):
                lb = HL.get(h,f"{h}S")
                with bcols[i]:
                    pv = pct.get(lb,np.nan); rv = ra.get(lb,np.nan)
                    cls = "sig" if pd.notna(pv) and (pv>95 or pv<5) else ""
                    interp = "⚡ Extremo" if cls else "Dentro del rango aleatorio"
                    st.markdown(f"""<div class="boot-box">
                        <div class="bb-row"><span class="bb-label">{lb} Media Señal</span><span class="bb-val {cls}">{_fp(rv)}</span></div>
                        <div class="bb-row"><span class="bb-label">Percentil</span><span class="bb-val {cls}">P{pv:.0f}</span></div>
                        <div class="bb-row"><span class="bb-label">Interpretación</span><span class="bb-val" style="font-size:0.68rem">{interp}</span></div>
                    </div>""", unsafe_allow_html=True)
            best_lb = max(pct, key=lambda k: abs(pct[k]-50) if pd.notna(pct[k]) else 0)
            st.plotly_chart(ch_boot(bd, ra, pct, best_lb), use_container_width=True)

    # Underwater
    if uw and len(sigs) > 1:
        st.markdown('<div class="sh">Curvas Underwater · Drawdown desde Señal</div>', unsafe_allow_html=True)
        st.caption("Máximo drawdown acumulado desde el precio de la señal — profundidad y duración del dolor")
        uw_data = underwater(wdf, sigs, max(hs))
        st.plotly_chart(ch_uw(uw_data), use_container_width=True)

    # Cross-asset
    if cross and cross_in:
        st.markdown('<div class="sh">Retornos Cross-Asset</div>', unsafe_allow_html=True)
        st.caption("¿Qué pasa con otros activos cuando se activa esta señal?")
        with st.spinner("Cargando datos cross-asset..."):
            ca_dfs = fetch_cross(cross_in)
        if ca_dfs:
            ca_df, kh = cross_ret(sigs, ca_dfs, hs)
            st.markdown(build_cross_tbl(ca_df, ca_dfs, kh), unsafe_allow_html=True)
        else: st.warning("No se pudieron cargar los datos cross-asset.")

    if pth and len(sigs) > 1:
        st.markdown('<div class="sh">Trayectorias de Precio · Indexadas a 100</div>', unsafe_allow_html=True)
        st.plotly_chart(ch_paths(get_paths(wdf, sigs, max(hs))), use_container_width=True)

    st.markdown('<div class="sh">Distribución de Retornos · Señal vs Baseline</div>', unsafe_allow_html=True)
    bl = bl_baseline(wdf, hs) if base else None
    st.plotly_chart(ch_dist(fd, hs, bl), use_container_width=True)

    if len(sigs) > 1:
        st.markdown('<div class="sh">Mapa de Calor de Señales</div>', unsafe_allow_html=True)
        st.plotly_chart(ch_heat(fd, hs), use_container_width=True)

    csv = fd.copy()
    csv["date"] = csv["date"].dt.strftime("%Y-%m-%d")
    return csv

def multi_comp(tl, wdfs, asigs, hs):
    st.markdown('<div class="sh">Comparación Cross-Ticker</div>', unsafe_allow_html=True)
    hdr = "<th>Ticker</th><th>N</th><th>Rareza</th>"
    for h in hs: hdr += f"<th>{HL.get(h,f'{h}S')} Media</th><th>Hit%</th>"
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
            if len(v)>0:
                a=v.mean(); ht=(v>0).mean()
                row += f'<td class="{_cc(a)}">{_fp(a)}</td><td>{ht:.0%}</td>'
            else: row += '<td class="muted">—</td><td class="muted">—</td>'
        rv = f["rec"].dropna() if "rec" in f.columns else pd.Series()
        row += f'<td>{rv.median():.0f}s</td>' if len(rv)>0 else '<td class="muted">—</td>'
        body += f"<tr>{row}</tr>"
    if body:
        st.markdown(f'<table class="ptable"><thead><tr>{hdr}</tr></thead><tbody>{body}</tbody></table>', unsafe_allow_html=True)

# ═══════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════

if run:
    aw, asig, acsv = {}, {}, {}
    for i, tk in enumerate(tickers):
        with st.spinner(f"Cargando {tk}..."):
            w = fetch(tk)
        if w.empty: st.error(f"Sin datos para '{tk}'."); continue
        w = prep(w, mag_filter)
        if signal_type == "X de últimas Y semanas bajistas":
            w, s = sig_xofy(w, threshold_x, lookback_y, gap_val)
            desc = f"{threshold_x} de {lookback_y} bajistas"
        else:
            w, s = sig_consec(w, consecutive_n, gap_val)
            desc = f"{consecutive_n} consecutivas"
        aw[tk] = w; asig[tk] = s
        if mode == "Ticker Único":
            csv = analyze(tk, w, signal_type, s, sel_h, s_dd, s_rec, s_base, s_pth,
                          s_boot, s_cross, cross_tickers_input, s_uw, desc, mag_filter)
            if csv is not None: acsv[tk] = csv
        else:
            with st.expander(f"**{tk.upper()}** · {len(s)} señales", expanded=(i==0)):
                csv = analyze(tk, w, signal_type, s, sel_h, s_dd, s_rec, s_base, s_pth,
                              s_boot, s_cross, cross_tickers_input, s_uw, desc, mag_filter)
                if csv is not None: acsv[tk] = csv

    if mode == "Multi-Ticker" and len(aw) > 1:
        multi_comp(tickers, aw, asig, sel_h)

    st.markdown("---")
    cols = st.columns(max(len(acsv),1))
    for idx,(tk,csv) in enumerate(acsv.items()):
        with cols[idx%len(cols)]:
            st.download_button(f"◆ {tk.upper()}", csv.to_csv(index=False),
                               f"{tk.replace('^','')}_{desc.replace(' ','_')}.csv","text/csv",key=f"dl_{tk}")

else:
    c1, c2 = st.columns([3, 2])
    with c1:
        st.markdown(f"""
        <div class="sh" style="margin-top:0.5rem">Tipos de Señal</div>
        <p style="color:{P["t2"]}; font-size:0.84rem; line-height:1.7; font-family:'Sora',sans-serif;">
        <strong style="color:{P["text"]}">X de últimas Y semanas bajistas</strong> —
        ej: 9 de las últimas 10 semanas negativas. Captura presión de venta extrema
        incluso con una semana ligeramente positiva.<br><br>
        <strong style="color:{P["text"]}">X semanas consecutivas bajistas</strong> —
        ej: 5 semanas seguidas de pérdidas. Criterio más estricto que requiere
        una racha ininterrumpida.<br><br>
        <strong style="color:{P["gold"]}">Filtro de magnitud</strong> — solo cuenta semanas
        con caída superior a un umbral (ej: ≥0.5%), ignorando caídas triviales de -0.01%.
        </p>

        <div class="sh">Ventaja Analítica</div>
        <div class="feat-grid">
            <div class="feat"><div class="feat-t">Test Bootstrap</div><div class="feat-d">10.000 permutaciones — ¿es esta señal real o ruido?</div></div>
            <div class="feat"><div class="feat-t">Cross-Asset</div><div class="feat-d">Bonos, oro, VIX en las fechas de señal</div></div>
            <div class="feat"><div class="feat-t">Curvas Underwater</div><div class="feat-d">Máx drawdown acumulado — profundidad y duración</div></div>
            <div class="feat"><div class="feat-t">Filtro de Magnitud</div><div class="feat-d">Señales más limpias — solo caídas significativas</div></div>
            <div class="feat"><div class="feat-t">Baseline Incondicional</div><div class="feat-d">Comparar vs comprar cualquier semana al azar</div></div>
            <div class="feat"><div class="feat-t">Tiempo de Recuperación</div><div class="feat-d">Semanas hasta recuperar el nivel de la señal</div></div>
            <div class="feat"><div class="feat-t">Trayectorias</div><div class="feat-d">Caminos de precio indexados mostrando dispersión</div></div>
            <div class="feat"><div class="feat-t">Multi-Ticker</div><div class="feat-d">Misma señal en varios tickers simultáneamente</div></div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
        <div class="sh" style="margin-top:0.5rem">Inicio Rápido</div>
        <table class="qs-table">
            <tr><th>Señal</th><th>Ticker</th><th>Contexto</th></tr>
            <tr><td>9 de 10</td><td>^IXIC</td><td>NASDAQ extremo</td></tr>
            <tr><td>5 consec</td><td>^GSPC</td><td>S&P venta semanal</td></tr>
            <tr><td>7 de 10</td><td>^GSPC</td><td>Presión amplia</td></tr>
            <tr><td>4 consec</td><td>QQQ</td><td>Rachas tech</td></tr>
            <tr><td>6 de 8</td><td>IWM</td><td>Estrés small-cap</td></tr>
        </table>

        <div class="sh" style="margin-top:1.5rem">Magnitud</div>
        <table class="qs-table">
            <tr><th>Filtro</th><th>Efecto</th></tr>
            <tr><td>0%</td><td>Cualquier semana negativa</td></tr>
            <tr><td>0.5%</td><td>Filtra caídas triviales</td></tr>
            <tr><td>1.0%</td><td>Solo ventas significativas</td></tr>
            <tr><td>2.0%</td><td>Solo caídas fuertes</td></tr>
        </table>
        """, unsafe_allow_html=True)
