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
    "gold":"#D4A843","gold2":"#A88430",
    "pos":"#34C88A","neg":"#E55562","blue":"#5B9CF6","cyan":"#4CD4C0",
    "chart_bar":"#3D5A80",
}

_CB = dict(
    template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(17,20,25,0.5)",
    font=dict(family="IBM Plex Mono, monospace", color=P["t3"], size=10),
    xaxis=dict(gridcolor="rgba(35,40,51,0.5)", zerolinecolor="rgba(35,40,51,0.7)",
               tickfont=dict(size=9,color=P["t3"]), title_font=dict(size=10,color=P["t3"]), showgrid=True),
    yaxis=dict(gridcolor="rgba(35,40,51,0.5)", zerolinecolor="rgba(35,40,51,0.7)",
               tickfont=dict(size=9,color=P["t3"]), title_font=dict(size=10,color=P["t3"]), showgrid=True),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0.5, xanchor="center",
                font=dict(size=9,color=P["t2"]), bgcolor="rgba(0,0,0,0)"),
    margin=dict(l=52, r=20, t=30, b=45),
)

def _L(**ov):
    b = copy.deepcopy(_CB)
    for k,v in ov.items():
        if k in b and isinstance(b[k],dict) and isinstance(v,dict): b[k].update(v)
        else: b[k] = v
    return b

HL = {1:"1S",2:"2S",3:"3S",4:"1M",8:"2M",13:"3M",26:"6M",39:"9M",52:"1A"}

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
    section[data-testid="stSidebar"] {{ display:none !important; }}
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
        font-size:0.7rem !important; border-radius:8px; transition:all 0.3s ease;
    }}
    div[data-testid="stAlert"] {{ border-radius:10px; font-family:'Sora',sans-serif; font-size:0.82rem; }}
    details {{ border:1px solid {P["brd"]} !important; border-radius:12px !important; background:{P["s1"]} !important; }}

    .hero {{
        position:relative; padding:2rem 2.5rem 1.8rem; border-radius:20px; margin-bottom:1.2rem; overflow:hidden;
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
        padding:0.3rem 0.9rem; border-radius:100px; margin-bottom:0.8rem;
    }}
    .hero-pip::before {{ content:'◆'; font-size:0.5rem; }}
    .hero h1 {{
        font-family:'Sora',sans-serif !important; font-size:1.8rem !important; font-weight:800 !important;
        margin:0.5rem 0 0.4rem !important;
        background:linear-gradient(135deg,#fff 20%,{P["gold"]} 90%);
        -webkit-background-clip:text; -webkit-text-fill-color:transparent; line-height:1.12;
    }}
    .hero-sub {{ color:{P["t2"]}; font-size:0.82rem; line-height:1.6; max-width:680px; }}

    .cfg-box {{
        background:{P["s1"]}; border:1px solid {P["brd"]}; border-radius:14px;
        padding:1.2rem 1.5rem; margin-bottom:1rem;
    }}
    .cfg-label {{
        font-family:'IBM Plex Mono',monospace; font-size:0.55rem; font-weight:600;
        text-transform:uppercase; letter-spacing:0.18em; color:{P["gold2"]}; margin-bottom:0.4rem;
    }}

    .cards {{ display:flex; gap:0.55rem; margin:0.6rem 0 1rem; flex-wrap:wrap; }}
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
        font-family:'IBM Plex Mono',monospace; font-size:0.78rem;
    }}
    .dot {{ width:8px; height:8px; border-radius:50%; flex-shrink:0; }}
    .dot.on {{ background:{P["neg"]}; box-shadow:0 0 10px rgba(229,85,98,0.5); animation:blink 2s ease-in-out infinite; }}
    .dot.off {{ background:{P["pos"]}; box-shadow:0 0 6px rgba(52,200,138,0.3); }}
    @keyframes blink {{ 0%,100%{{opacity:1}} 50%{{opacity:0.35}} }}
    .stbar-t {{ color:{P["t2"]}; }} .stbar-t b {{ color:{P["text"]}; }}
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
</style>
""", unsafe_allow_html=True)

# ═══ HERO ═══
st.markdown("""
<div class="hero">
    <div class="hero-pip">Análisis Cuantitativo de Señales</div>
    <h1>Analizador de Patrones de Venta Semanal</h1>
    <p class="hero-sub">Clústeres extremos de venta · Retornos futuros · Bootstrap · Cross-asset · Underwater</p>
</div>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════
# CONFIGURACIÓN INLINE (sin sidebar)
# ═══════════════════════════════════════════════

c1, c2, c3, c4, c5 = st.columns([2, 2, 1, 1, 1])
with c1:
    tickers_input = st.text_input("Ticker(s)", "^IXIC", help="Varios separados por coma: ^IXIC, ^GSPC, SPY")
    tickers = [t.strip() for t in tickers_input.split(",") if t.strip()]
with c2:
    signal_type = st.selectbox("Señal", ["X de últimas Y bajistas", "X consecutivas bajistas"])
with c3:
    if signal_type == "X de últimas Y bajistas":
        threshold_x = st.number_input("Mín (X)", 1, 52, 9, 1)
    else:
        consecutive_n = st.number_input("Consecutivas", 2, 52, 5, 1)
with c4:
    if signal_type == "X de últimas Y bajistas":
        lookback_y = st.number_input("Ventana (Y)", 2, 52, 10, 1)
    else:
        mag_filter = st.number_input("Magnitud %", 0.0, 20.0, 0.0, 0.1)
with c5:
    if signal_type == "X de últimas Y bajistas":
        mag_filter = st.number_input("Magnitud %", 0.0, 20.0, 0.0, 0.1, help="0=cualquier caída")
    gap_val = st.number_input("Gap (sem)", 0, 52, 4, 1)

with st.expander("⚙ Opciones avanzadas"):
    ac1, ac2, ac3 = st.columns(3)
    with ac1:
        DEF_H = [1,2,3,4,8,13,26,39,52]
        sel_h = st.multiselect("Horizontes", DEF_H, DEF_H,
                               format_func=lambda x: f"{HL.get(x,str(x)+'S')} ({x}s)")
        if not sel_h: st.error("Selecciona ≥1"); st.stop()
        sel_h = sorted(sel_h)
    with ac2:
        s_dd   = st.checkbox("Máx Drawdown", True)
        s_rec  = st.checkbox("Recuperación", True)
        s_base = st.checkbox("Baseline Incondicional", True)
        s_pth  = st.checkbox("Trayectorias", True)
    with ac3:
        s_boot  = st.checkbox("Bootstrap (10K)", True)
        s_cross = st.checkbox("Cross-Asset", True)
        s_uw    = st.checkbox("Underwater", True)
        cross_tickers_input = ""
        if s_cross:
            cross_tickers_input = st.text_input("Tickers cross", "^VIX, TLT, GLD, SPY")

# Validation
if signal_type == "X de últimas Y bajistas" and threshold_x > lookback_y:
    st.error("X no puede ser mayor que Y"); st.stop()

run = st.button("◆  Ejecutar Análisis", type="primary", use_container_width=True)
st.markdown("---")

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
    df = df.copy(); df["ret"] = df["Close"].pct_change()
    df["dn"] = (df["ret"] < -mag/100).astype(int); return df

def sig_xofy(df, x, y, g):
    df = df.copy(); df["rd"] = df["dn"].rolling(y, min_periods=y).sum()
    sd = df.index[df["rd"] >= x].tolist()
    f, last = [], None
    for d in sd:
        if last is None or (d-last).days >= g*7: f.append(d); last = d
    return df, f

def sig_consec(df, n, g):
    df = df.copy(); gr = (df["dn"] != df["dn"].shift()).cumsum()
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
        ct = max(0, i-10); r["trail"] = (p/c.iloc[ct]-1) if ct < i else np.nan
        for h in hs:
            t = i+h; r[f"{h}w"] = (c.iloc[t]/p-1) if t < len(c) else np.nan
        if dd:
            e = min(i+mh+1, len(c))
            if i+1 < e:
                mn = c.iloc[i:e].min(); r["mloss"] = mn/p-1
                pk = c.iloc[max(0,i-mh):i+1].max(); r["mdd"] = mn/pk-1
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
        lb = HL.get(h,f"{h}S"); af = (c.shift(-h)/c-1).dropna()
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

# NO @st.cache_data — DatetimeIndex is unhashable
def bootstrap_test(df, signal_dates, horizons, n_perms=10000):
    c = df["Close"]; n_sig = len(signal_dates); max_h = max(horizons)
    real_avgs = {}
    for h in horizons:
        lb = HL.get(h, f"{h}S")
        rets = []
        for d in signal_dates:
            idx = c.index.get_loc(d); t = idx+h
            if t < len(c): rets.append(c.iloc[t]/c.iloc[idx]-1)
        real_avgs[lb] = np.mean(rets) if rets else np.nan
    valid = list(range(10, len(c)-max_h))
    if len(valid) < n_sig: return real_avgs, {}, {}
    rng = np.random.default_rng(42)
    bd = {HL.get(h,f"{h}S"):[] for h in horizons}
    c_arr = c.values  # numpy for speed
    for _ in range(n_perms):
        si = rng.choice(valid, size=n_sig, replace=False)
        for h in horizons:
            lb = HL.get(h,f"{h}S")
            bd[lb].append(np.mean([(c_arr[i+h]/c_arr[i]-1) for i in si if i+h < len(c_arr)]))
    pctls = {}
    for lb in bd:
        arr = np.array(bd[lb]); arr = arr[~np.isnan(arr)]
        if len(arr)>0 and not np.isnan(real_avgs.get(lb,np.nan)):
            pctls[lb] = np.mean(arr <= real_avgs[lb])*100
        else: pctls[lb] = np.nan
    return real_avgs, bd, pctls

@st.cache_data(ttl=3600, show_spinner=False)
def fetch_cross(cross_str):
    tks = [t.strip() for t in cross_str.split(",") if t.strip()]; dfs = {}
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
            mask = s.index[s.index <= d]
            if len(mask)==0: continue
            nearest = mask[-1]; idx = s.index.get_loc(nearest); p = s.iloc[idx]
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
# TABLES + CHARTS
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
    cols = [("Fecha","date","dt"),("Precio","price","pr"),("Trail 10s","trail","pct")]
    for h in hs: cols.append((HL.get(h,f"{h}S"), f"{h}w", "pct"))
    if dd:
        if "mloss" in fdf.columns: cols.append(("Máx Pérdida","mloss","pct"))
        if "mdd" in fdf.columns: cols.append(("Máx DD","mdd","pct"))
    if rec and "rec" in fdf.columns: cols.append(("Rec","rec","rc"))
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
                a=vs.mean(); hr=(vs>0).mean()
                fc += f'<td><span class="{"pos" if a>0 else "neg"}">{a:+.2%}</span><br><span class="muted" style="font-size:0.6rem">{hr:.0%} pos</span></td>'
            else: fc += '<td class="muted">—</td>'
        elif fmt=="rc":
            vs = fdf[k].dropna()
            fc += f'<td>{vs.median():.0f}s</td>' if len(vs)>0 else '<td class="muted">—</td>'
    return f'<div class="tbl-wrap"><table class="ptable"><thead><tr>{hdr}</tr></thead><tbody>{body}</tbody><tfoot><tr>{fc}</tr></tfoot></table></div>'

def build_summ(fdf, hs, dd, rec):
    metrics = [("Trail 10s","trail")]
    for h in hs: metrics.append((HL.get(h,f"{h}S"), f"{h}w"))
    if dd:
        if "mloss" in fdf.columns: metrics.append(("Máx Pérdida","mloss"))
        if "mdd" in fdf.columns: metrics.append(("Máx DD","mdd"))
    hdr = "<th>Métrica</th><th>Media</th><th>Mediana</th><th>% Pos</th><th>Mejor</th><th>Peor</th>"
    body = ""
    for nm,k in metrics:
        v = fdf[k].dropna()
        if len(v)==0:
            body += f'<tr><td style="text-align:left">{nm}</td>'+'<td class="muted">—</td>'*5+'</tr>'; continue
        a,m,ps,b,w = v.mean(),v.median(),(v>0).mean(),v.max(),v.min()
        body += f'<tr><td style="text-align:left">{nm}</td><td class="{_cc(a)}">{_fp(a)}</td><td class="{_cc(m)}">{_fp(m)}</td><td>{ps:.0%}</td><td class="pos">{_fp(b)}</td><td class="neg">{_fp(w)}</td></tr>'
    if rec and "rec" in fdf.columns:
        rv = fdf["rec"].dropna()
        if len(rv)>0:
            pr = fdf["rec"].notna().mean()
            body += f'<tr><td style="text-align:left">Recuperación</td><td>{rv.mean():.1f}s</td><td>{rv.median():.0f}s</td><td>{pr:.0%}</td><td class="pos">{rv.min():.0f}s</td><td class="neg">{rv.max():.0f}s</td></tr>'
    return f'<table class="ptable"><thead><tr>{hdr}</tr></thead><tbody>{body}</tbody></table>'

def build_bl(tdf):
    hdr = "<th>Horizonte</th><th>Señal</th><th>Baseline</th><th>Diff</th><th>t</th><th>p-valor</th><th>N</th>"
    body = ""
    for idx,row in tdf.iterrows():
        dc = _cc(row["diff"]) if pd.notna(row["diff"]) else "muted"
        pc = "highlight" if pd.notna(row["p"]) and row["p"]<0.05 else ""
        body += f'<tr><td style="text-align:left">{idx}</td><td class="{_cc(row["sig_avg"])}">{_fp(row["sig_avg"])}</td><td>{_fp(row["base_avg"])}</td><td class="{dc}">{_fp(row["diff"])}</td><td>{row["t"]:.2f}</td><td class="{pc}">{"—" if pd.isna(row["p"]) else f"{row['p']:.4f}"}</td><td>{row["n"]:.0f}</td></tr>'
    return f'<table class="ptable"><thead><tr>{hdr}</tr></thead><tbody>{body}</tbody></table>'

def build_cross(cadf, cdfs, kh):
    tks = list(cdfs.keys())
    hdr = '<th>Fecha</th>'
    for tk in tks:
        for h in kh: hdr += f'<th>{tk} {HL.get(h,f"{h}S")}</th>'
    body = ""
    for _,row in cadf.iterrows():
        cells = f'<td style="text-align:left">{row["date"].strftime("%Y-%m-%d")}</td>'
        for tk in tks:
            for h in kh:
                k = f"{tk}_{HL.get(h,f'{h}S')}"; v = row.get(k, np.nan)
                cells += f'<td class="{_cc(v)}">{_fp(v)}</td>'
        body += f"<tr>{cells}</tr>"
    fc = f'<td style="text-align:left">Media</td>'
    for tk in tks:
        for h in kh:
            k = f"{tk}_{HL.get(h,f'{h}S')}"
            if k in cadf.columns:
                vs = cadf[k].dropna()
                fc += f'<td class="{_cc(vs.mean())}">{_fp(vs.mean())}</td>' if len(vs)>0 else '<td class="muted">—</td>'
            else: fc += '<td class="muted">—</td>'
    return f'<div class="tbl-wrap"><table class="ptable"><thead><tr>{hdr}</tr></thead><tbody>{body}</tbody><tfoot><tr>{fc}</tr></tfoot></table></div>'

# ── Charts ──

def ch_price(df, sigs):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df.index,y=df["Close"],mode="lines",name="Precio",line=dict(color=P["blue"],width=1.6)))
    sp = [df.loc[d,"Close"] for d in sigs]
    fig.add_trace(go.Scatter(x=sigs,y=sp,mode="markers",name="Señal",
                             marker=dict(color=P["neg"],size=8,symbol="diamond",line=dict(color=P["bg"],width=1.5))))
    fig.update_layout(**_L(height=370, yaxis=dict(type="log",title="Precio (log)")))
    return fig

def ch_rolling(df, thr):
    clr = [P["gold"] if v >= thr else P["chart_bar"] for v in df["rd"].fillna(0)]
    fig = go.Figure(); fig.add_trace(go.Bar(x=df.index,y=df["rd"],marker_color=clr))
    fig.add_hline(y=thr,line_dash="dot",line_color=P["gold2"],line_width=1)
    fig.update_layout(**_L(height=220, showlegend=False, yaxis=dict(title="Sem. bajistas")))
    return fig

def ch_paths(ps):
    fig = go.Figure()
    for lb,p in ps.items():
        fig.add_trace(go.Scatter(x=list(range(len(p))),y=p,mode="lines",name=lb,
                                 line=dict(width=1.2,color=P["pos"] if p[-1]>=100 else P["neg"]),opacity=0.35))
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
    fig.add_trace(go.Bar(x=xl,y=avgs,name="Media Señal",marker_color=[P["pos"] if v>=0 else P["neg"] for v in avgs],opacity=0.85))
    if bl is not None:
        bv = [bl.loc[HL.get(h,f"{h}S"),"avg"]*100 for h in hs]
        fig.add_trace(go.Bar(x=xl,y=bv,name="Baseline",marker_color=P["chart_bar"],opacity=0.5))
    fig.add_trace(go.Scatter(x=xl,y=meds,name="Mediana",mode="lines+markers",line=dict(color=P["gold"],width=2.5),marker=dict(size=6)))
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
    dist = np.array(bd[hlabel]); dist = dist[~np.isnan(dist)]; real = ra[hlabel]; pc = pct[hlabel]
    fig = go.Figure()
    fig.add_trace(go.Histogram(x=dist*100,nbinsx=80,marker_color=P["chart_bar"],opacity=0.7))
    fig.add_vline(x=real*100,line_color=P["gold"],line_width=2.5,
                  annotation_text=f"Señal: {real*100:.2f}% (P{pc:.0f})",
                  annotation_font=dict(color=P["gold"],size=11,family="IBM Plex Mono"),annotation_position="top")
    fig.add_vline(x=np.median(dist)*100,line_color=P["t3"],line_width=1,line_dash="dash")
    fig.update_layout(**_L(height=300, showlegend=False, xaxis=dict(title=f"{hlabel} Ret. Medio (%)"), yaxis=dict(title="Frecuencia")))
    return fig

def ch_uw(uw_curves):
    fig = go.Figure(); max_len = 0
    for lb,data in uw_curves.items():
        uw = data["uw"]*100; max_len = max(max_len, len(uw))
        fig.add_trace(go.Scatter(x=list(range(len(uw))),y=uw,mode="lines",name=lb,line=dict(width=1.2,color=P["neg"]),opacity=0.35))
    avg_uw = [np.mean([d["uw"][i]*100 for d in uw_curves.values() if i<len(d["uw"])]) for i in range(max_len)]
    med_uw = [np.median([d["uw"][i]*100 for d in uw_curves.values() if i<len(d["uw"])]) for i in range(max_len)]
    fig.add_trace(go.Scatter(x=list(range(len(avg_uw))),y=avg_uw,mode="lines",name="Media DD",line=dict(width=3,color=P["gold"])))
    fig.add_trace(go.Scatter(x=list(range(len(med_uw))),y=med_uw,mode="lines",name="Mediana DD",line=dict(width=2.5,color=P["cyan"],dash="dot")))
    fig.add_hline(y=0,line_dash="dash",line_color=P["brd2"],line_width=1)
    fig.update_layout(**_L(height=370, xaxis=dict(title="Semanas →"), yaxis=dict(title="Drawdown (%)")))
    return fig

# ═══════════════════════════════════════════════
# ANÁLISIS
# ═══════════════════════════════════════════════

def analyze(tk, wdf, st_type, sigs, hs, dd, rec, base, pth, boot, cross, cross_in, uw, desc, mag):
    tw = len(wdf.dropna(subset=["ret"]))
    rar = len(sigs)/tw*100 if tw > 0 else 0
    mag_txt = f" (≥{mag:.1f}%)" if mag > 0 else ""

    st.markdown(f"""<div class="cards">
        <div class="sc"><div class="sc-l">Ticker</div><div class="sc-v gd">{tk.upper()}</div></div>
        <div class="sc"><div class="sc-l">Señal</div><div class="sc-v sm">{desc}{mag_txt}</div></div>
        <div class="sc"><div class="sc-l">Histórico</div><div class="sc-v">{wdf.index[0].strftime('%Y')}–{wdf.index[-1].strftime('%Y')}</div></div>
        <div class="sc"><div class="sc-l">Señales</div><div class="sc-v">{len(sigs)}</div></div>
        <div class="sc"><div class="sc-l">Rareza</div><div class="sc-v">{rar:.2f}%</div></div>
    </div>""", unsafe_allow_html=True)

    if not sigs:
        st.warning("No se encontraron señales."); return None

    if st_type == "X de últimas Y bajistas":
        cur = int(wdf["rd"].iloc[-1]) if pd.notna(wdf["rd"].iloc[-1]) else 0
        on = cur >= threshold_x; kind = f"de últimas {lookback_y}"
    else:
        cur = int(wdf["cd"].iloc[-1]) if pd.notna(wdf["cd"].iloc[-1]) else 0
        on = cur >= consecutive_n; kind = "consecutivas"
    lbl = f'<span class="on-lbl">Señal Activa</span>' if on else "Inactiva"
    st.markdown(f'<div class="stbar"><div class="dot {"on" if on else "off"}"></div>'
                f'<span class="stbar-t"><b>{cur}</b> semanas bajistas {kind} · {lbl}</span></div>', unsafe_allow_html=True)

    st.markdown('<div class="sh">Precio · Señales</div>', unsafe_allow_html=True)
    st.plotly_chart(ch_price(wdf, sigs), use_container_width=True)

    if st_type == "X de últimas Y bajistas":
        st.markdown(f'<div class="sh">Semanas Bajistas · Últimas {lookback_y}</div>', unsafe_allow_html=True)
        st.plotly_chart(ch_rolling(wdf, threshold_x), use_container_width=True)

    st.markdown('<div class="sh">Retornos Futuros</div>', unsafe_allow_html=True)
    fd = fwd_ret(wdf, sigs, hs, dd, rec)
    st.markdown(build_fwd(fd, hs, dd, rec), unsafe_allow_html=True)

    st.markdown('<div class="sh">Estadísticas</div>', unsafe_allow_html=True)
    st.markdown(build_summ(fd, hs, dd, rec), unsafe_allow_html=True)

    if base:
        st.markdown('<div class="sh">Señal vs Baseline</div>', unsafe_allow_html=True)
        td = ttest(wdf, sigs, hs)
        st.markdown(build_bl(td), unsafe_allow_html=True)
        sig_h = td[td["p"]<0.05].index.tolist()
        if sig_h: st.success(f"Significativo (p<0.05): **{', '.join(sig_h)}**")
        else: st.info("Sin diferencia significativa (p>0.05).")

    if boot and len(sigs) >= 2:
        st.markdown('<div class="sh">Bootstrap · 10.000 Permutaciones</div>', unsafe_allow_html=True)
        with st.spinner("Bootstrap..."):
            ra, bd, pct = bootstrap_test(wdf, sigs, hs, 10000)
        if bd:
            bh = [h for h in [4,13,26,52] if h in hs]
            if not bh: bh = hs[:3]
            bcols = st.columns(len(bh))
            for i,h in enumerate(bh):
                lb = HL.get(h,f"{h}S")
                with bcols[i]:
                    pv = pct.get(lb,np.nan); rv = ra.get(lb,np.nan)
                    cls = "sig" if pd.notna(pv) and (pv>95 or pv<5) else ""
                    interp = "⚡ Extremo" if cls else "Rango aleatorio"
                    st.markdown(f"""<div class="boot-box">
                        <div class="bb-row"><span class="bb-label">{lb}</span><span class="bb-val {cls}">{_fp(rv)}</span></div>
                        <div class="bb-row"><span class="bb-label">Percentil</span><span class="bb-val {cls}">P{pv:.0f}</span></div>
                        <div class="bb-row"><span class="bb-label"></span><span class="bb-val" style="font-size:0.68rem">{interp}</span></div>
                    </div>""", unsafe_allow_html=True)
            best_lb = max(pct, key=lambda k: abs(pct[k]-50) if pd.notna(pct[k]) else 0)
            st.plotly_chart(ch_boot(bd, ra, pct, best_lb), use_container_width=True)

    if uw and len(sigs) > 1:
        st.markdown('<div class="sh">Curvas Underwater</div>', unsafe_allow_html=True)
        st.plotly_chart(ch_uw(underwater(wdf, sigs, max(hs))), use_container_width=True)

    if cross and cross_in:
        st.markdown('<div class="sh">Cross-Asset</div>', unsafe_allow_html=True)
        with st.spinner("Cross-asset..."):
            ca_dfs = fetch_cross(cross_in)
        if ca_dfs:
            ca_df, kh = cross_ret(sigs, ca_dfs, hs)
            st.markdown(build_cross(ca_df, ca_dfs, kh), unsafe_allow_html=True)

    if pth and len(sigs) > 1:
        st.markdown('<div class="sh">Trayectorias · Indexadas a 100</div>', unsafe_allow_html=True)
        st.plotly_chart(ch_paths(get_paths(wdf, sigs, max(hs))), use_container_width=True)

    st.markdown('<div class="sh">Distribución</div>', unsafe_allow_html=True)
    st.plotly_chart(ch_dist(fd, hs, bl_baseline(wdf, hs) if base else None), use_container_width=True)

    if len(sigs) > 1:
        st.markdown('<div class="sh">Mapa de Calor</div>', unsafe_allow_html=True)
        st.plotly_chart(ch_heat(fd, hs), use_container_width=True)

    csv = fd.copy(); csv["date"] = csv["date"].dt.strftime("%Y-%m-%d")
    return csv

# ═══ MAIN ═══

if run:
    aw, asig, acsv = {}, {}, {}
    multi = len(tickers) > 1
    for i, tk in enumerate(tickers):
        with st.spinner(f"Cargando {tk}..."):
            w = fetch(tk)
        if w.empty: st.error(f"Sin datos para '{tk}'."); continue
        w = prep(w, mag_filter)
        if signal_type == "X de últimas Y bajistas":
            w, s = sig_xofy(w, threshold_x, lookback_y, gap_val)
            desc = f"{threshold_x} de {lookback_y} bajistas"
        else:
            w, s = sig_consec(w, consecutive_n, gap_val)
            desc = f"{consecutive_n} consecutivas"
        aw[tk] = w; asig[tk] = s
        if not multi:
            csv = analyze(tk, w, signal_type, s, sel_h, s_dd, s_rec, s_base, s_pth,
                          s_boot, s_cross, cross_tickers_input, s_uw, desc, mag_filter)
            if csv is not None: acsv[tk] = csv
        else:
            with st.expander(f"**{tk.upper()}** · {len(s)} señales", expanded=(i==0)):
                csv = analyze(tk, w, signal_type, s, sel_h, s_dd, s_rec, s_base, s_pth,
                              s_boot, s_cross, cross_tickers_input, s_uw, desc, mag_filter)
                if csv is not None: acsv[tk] = csv

    # Multi comparison
    if multi and len(aw) > 1:
        st.markdown('<div class="sh">Comparación Multi-Ticker</div>', unsafe_allow_html=True)
        hdr = "<th>Ticker</th><th>N</th><th>Rareza</th>"
        for h in sel_h: hdr += f"<th>{HL.get(h,f'{h}S')}</th><th>Hit%</th>"
        body = ""
        for tk in tickers:
            if tk not in asig or not asig[tk]: continue
            f = fwd_ret(aw[tk], asig[tk], sel_h, False, False)
            tw = len(aw[tk].dropna(subset=["ret"]))
            rar = len(asig[tk])/tw*100 if tw > 0 else 0
            row = f'<td style="text-align:left" class="gold">{tk.upper()}</td><td>{len(asig[tk])}</td><td>{rar:.2f}%</td>'
            for h in sel_h:
                v = f[f"{h}w"].dropna()
                if len(v)>0: row += f'<td class="{_cc(v.mean())}">{_fp(v.mean())}</td><td>{(v>0).mean():.0%}</td>'
                else: row += '<td class="muted">—</td><td class="muted">—</td>'
            body += f"<tr>{row}</tr>"
        if body:
            st.markdown(f'<table class="ptable"><thead><tr>{hdr}</tr></thead><tbody>{body}</tbody></table>', unsafe_allow_html=True)

    st.markdown("---")
    cols = st.columns(max(len(acsv),1))
    for idx,(tk,csv) in enumerate(acsv.items()):
        with cols[idx%len(cols)]:
            st.download_button(f"◆ {tk.upper()}", csv.to_csv(index=False),
                               f"{tk.replace('^','')}_{desc.replace(' ','_')}.csv","text/csv",key=f"dl_{tk}")
