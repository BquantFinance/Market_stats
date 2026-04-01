import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from scipy import stats as scipy_stats
import copy

st.set_page_config(page_title="Análisis de Patrones de Venta", page_icon="◆", layout="wide")

P = {
    "bg":"#08090C","bg2":"#0C0E12","s1":"#111419","s2":"#161A21",
    "brd":"#232833","brd2":"#2E3441",
    "text":"#E4E8EF","t2":"#9BA3B5","t3":"#5C6478","t4":"#3A4050",
    "gold":"#D4A843","gold2":"#A88430","gold3":"#6B5420",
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
        position:relative; padding:1.4rem 2.2rem 1.2rem; border-radius:16px; margin-bottom:1rem; overflow:hidden;
        background:linear-gradient(160deg,{P["s1"]} 0%,{P["bg2"]} 100%);
        border:1px solid {P["brd"]};
    }}
    .hero-pip {{
        display:inline-flex; align-items:center; gap:0.4rem;
        font-family:'IBM Plex Mono',monospace; font-size:0.52rem; font-weight:500;
        letter-spacing:0.2em; text-transform:uppercase; color:{P["gold"]};
        background:rgba(212,168,67,0.08); border:1px solid rgba(212,168,67,0.18);
        padding:0.2rem 0.7rem; border-radius:100px; margin-bottom:0.5rem;
    }}
    .hero-pip::before {{ content:'◆'; font-size:0.45rem; }}
    .hero h1 {{
        font-family:'Sora',sans-serif !important; font-size:1.5rem !important; font-weight:800 !important;
        margin:0.3rem 0 0.2rem !important;
        background:linear-gradient(135deg,#fff 20%,{P["gold"]} 90%);
        -webkit-background-clip:text; -webkit-text-fill-color:transparent; line-height:1.15;
    }}
    .hero-sub {{ color:{P["t3"]}; font-size:0.76rem; line-height:1.5; }}

    .cards {{ display:flex; gap:0.5rem; margin:0.5rem 0 0.8rem; flex-wrap:wrap; }}
    .sc {{
        flex:1; min-width:110px; background:linear-gradient(145deg,{P["s1"]} 0%,{P["s2"]} 100%);
        border:1px solid {P["brd"]}; border-radius:12px; padding:0.8rem 0.9rem; text-align:center;
        transition:all 0.3s ease;
    }}
    .sc:hover {{ transform:translateY(-1px); box-shadow:0 4px 16px rgba(0,0,0,0.3); border-color:{P["brd2"]}; }}
    .sc-l {{ font-family:'IBM Plex Mono',monospace; font-size:0.5rem; font-weight:500; text-transform:uppercase; letter-spacing:0.14em; color:{P["t4"]}; margin-bottom:0.25rem; }}
    .sc-v {{ font-family:'IBM Plex Mono',monospace; font-size:1.2rem; font-weight:600; color:{P["text"]}; font-variant-numeric:tabular-nums; }}
    .sc-v.gd {{ color:{P["gold"]}; }} .sc-v.sm {{ font-size:0.88rem; }}
    .sc-v.pos {{ color:{P["pos"]}; }} .sc-v.neg {{ color:{P["neg"]}; }}

    .stbar {{
        background:{P["s1"]}; border:1px solid {P["brd"]}; border-radius:12px;
        padding:0.7rem 1.2rem; margin:0.5rem 0 1rem; display:flex; align-items:center; gap:0.75rem;
        font-family:'IBM Plex Mono',monospace; font-size:0.76rem;
    }}
    .dot {{ width:8px; height:8px; border-radius:50%; flex-shrink:0; }}
    .dot.on {{ background:{P["neg"]}; box-shadow:0 0 10px rgba(229,85,98,0.5); animation:blink 2s ease-in-out infinite; }}
    .dot.off {{ background:{P["pos"]}; box-shadow:0 0 6px rgba(52,200,138,0.3); }}
    @keyframes blink {{ 0%,100%{{opacity:1}} 50%{{opacity:0.35}} }}
    .stbar-t {{ color:{P["t2"]}; }} .stbar-t b {{ color:{P["text"]}; }}
    .stbar-t .on-lbl {{ color:{P["neg"]}; font-weight:600; text-transform:uppercase; letter-spacing:0.1em; font-size:0.68rem; }}

    .sh {{
        font-family:'IBM Plex Mono',monospace; font-size:0.58rem; font-weight:600;
        text-transform:uppercase; letter-spacing:0.2em; color:{P["gold2"]};
        margin:2rem 0 0.8rem; padding-bottom:0.5rem; border-bottom:1px solid {P["brd"]};
        display:flex; align-items:center; gap:0.5rem;
    }}
    .sh::before {{ content:''; width:3px; height:12px; background:{P["gold"]}; border-radius:2px; flex-shrink:0; }}
    .sh-cap {{
        font-family:'Sora',sans-serif; font-size:0.74rem; color:{P["t3"]};
        margin:-0.4rem 0 0.7rem 0; line-height:1.5; padding-left:0.5rem;
        border-left:2px solid {P["brd"]}; 
    }}

    .ptable {{
        width:100%; border-collapse:separate; border-spacing:0;
        font-family:'IBM Plex Mono',monospace; font-size:0.76rem;
        font-variant-numeric:tabular-nums;
        background:{P["s1"]}; border:1px solid {P["brd"]}; border-radius:12px; overflow:hidden; margin:0.4rem 0 0.8rem;
    }}
    .ptable thead th {{
        padding:0.55rem 0.6rem; text-align:right; font-size:0.54rem; font-weight:600;
        text-transform:uppercase; letter-spacing:0.1em; color:{P["t4"]};
        background:{P["s2"]}; border-bottom:1px solid {P["brd"]}; position:sticky; top:0; z-index:2;
    }}
    .ptable thead th:first-child {{ text-align:left; }}
    .ptable tbody td {{
        padding:0.42rem 0.6rem; text-align:right; color:{P["t2"]};
        border-bottom:1px solid rgba(35,40,51,0.25); transition:background 0.15s ease; white-space:nowrap;
    }}
    .ptable tbody td:first-child {{ text-align:left; color:{P["text"]}; font-weight:500; }}
    .ptable tbody tr:last-child td {{ border-bottom:none; }}
    .ptable tbody tr:hover td {{ background:rgba(212,168,67,0.04); }}
    .ptable .pos {{ color:{P["pos"]}; }} .ptable .neg {{ color:{P["neg"]}; }}
    .ptable .c-pos {{ background:rgba(52,200,138,0.10); color:{P["pos"]}; }}
    .ptable .c-neg {{ background:rgba(229,85,98,0.10); color:{P["neg"]}; }}
    .ptable .c-pos-s {{ background:rgba(52,200,138,0.20); color:#fff; }}
    .ptable .c-neg-s {{ background:rgba(229,85,98,0.20); color:#fff; }}
    .ptable .c-pos-h {{ background:rgba(52,200,138,0.32); color:#fff; font-weight:500; }}
    .ptable .c-neg-h {{ background:rgba(229,85,98,0.32); color:#fff; font-weight:500; }}
    .ptable .gold {{ color:{P["gold"]}; }} .ptable .muted {{ color:{P["t4"]}; }}
    .ptable .highlight {{ background:rgba(212,168,67,0.08); }}
    .ptable tfoot td {{
        padding:0.5rem 0.6rem; text-align:right; font-weight:600; color:{P["text"]};
        border-top:2px solid {P["gold3"]}; background:linear-gradient(90deg,rgba(212,168,67,0.04) 0%,{P["s2"]} 20%);
    }}
    .ptable tfoot td:first-child {{ text-align:left; color:{P["gold"]}; }}
    .tbl-wrap {{ max-height:520px; overflow:auto; border-radius:12px; border:1px solid {P["brd"]}; margin:0.4rem 0 1rem; }}
    .tbl-wrap .ptable {{ border:none; border-radius:0; margin:0; }}

    .boot-box {{
        background:{P["s1"]}; border:1px solid {P["brd"]}; border-radius:12px;
        padding:0.85rem 1.1rem; margin:0.4rem 0; font-family:'IBM Plex Mono',monospace;
        transition:border-color 0.3s ease;
    }}
    .boot-box:has(.sig) {{ border-color:{P["gold3"]}; }}
    .boot-box .bb-row {{ display:flex; justify-content:space-between; padding:0.2rem 0; font-size:0.74rem; }}
    .boot-box .bb-label {{ color:{P["t3"]}; }} .boot-box .bb-val {{ color:{P["text"]}; font-weight:500; font-variant-numeric:tabular-nums; }}
    .boot-box .bb-val.sig {{ color:{P["gold"]}; font-weight:600; }}

    /* ── Streamlit input overrides ── */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stSelectbox > div > div {{ font-family:'IBM Plex Mono',monospace !important; }}
    div[data-baseweb="select"] {{ font-family:'IBM Plex Mono',monospace !important; }}
    .stSlider {{ font-family:'IBM Plex Mono',monospace !important; }}

    /* ── Premium separator ── */
    .main hr {{
        border:none; height:1px; margin:1.2rem 0;
        background:linear-gradient(90deg,transparent 0%,{P["brd"]} 20%,{P["brd"]} 80%,transparent 100%);
    }}
</style>
""", unsafe_allow_html=True)

st.markdown(f"""
<div class="hero">
    <div class="hero-pip">Análisis Cuantitativo de Señales</div>
    <h1>Analizador de Patrones de Venta Semanal</h1>
    <p class="hero-sub">Busca momentos históricos en los que un activo tuvo muchas semanas consecutivas de caída,
    y analiza qué pasó después: ¿se recuperó? ¿Cuánto tardó? ¿Es una oportunidad de compra o una trampa?</p>
</div>
""", unsafe_allow_html=True)

# ═══ CONFIG ═══
st.markdown(f'<div class="sh-cap" style="margin:0 0 0.6rem 0"><b>① Elige un activo y define la señal de venta extrema que quieres buscar.</b> Ejemplo: "9 de últimas 10 bajistas" significa que al menos 9 de las últimas 10 semanas cerraron en negativo.</div>', unsafe_allow_html=True)

c1, c2 = st.columns([3, 4])
with c1:
    tickers_input = st.text_input("Ticker(s)", "^IXIC",
                                   help="^IXIC = NASDAQ · ^GSPC = S&P 500 · SPY, QQQ, AAPL... Puedes poner varios separados por coma para comparar")
    tickers = [t.strip() for t in tickers_input.split(",") if t.strip()]
with c2:
    sc1, sc2, sc3 = st.columns([3, 1, 1])
    with sc1:
        signal_type = st.selectbox("Señal", ["X de últimas Y bajistas","X consecutivas bajistas"],
                                    help="'X de últimas Y': al menos X semanas negativas dentro de las últimas Y (permite alguna semana positiva). 'X consecutivas': X semanas seguidas sin interrupción")
    with sc2:
        if signal_type == "X de últimas Y bajistas":
            threshold_x = st.number_input("X (mín)", 1, 52, 9, 1, help="Mínimo de semanas bajistas requeridas para que se active la señal")
        else:
            consecutive_n = st.number_input("N consec.", 2, 52, 5, 1, help="Número de semanas consecutivas bajistas requeridas")
    with sc3:
        if signal_type == "X de últimas Y bajistas":
            lookback_y = st.number_input("Y (ventana)", 2, 52, 10, 1, help="Ventana de semanas sobre la que se cuentan las bajistas")
        else:
            st.markdown("")

# Date range slider
st.markdown(f'<div class="sh-cap" style="margin:0.8rem 0 0.2rem 0"><b>② Periodo:</b> arrastra para limitar el análisis a un rango de años concreto.</div>', unsafe_allow_html=True)
date_range = st.slider("Periodo de análisis", min_value=1950, max_value=2026, value=(1970, 2026),
                        label_visibility="collapsed")

with st.expander("⚙ Opciones avanzadas"):
    st.markdown(f'<div class="sh-cap" style="margin:0 0 0.6rem 0"><b>Horizontes:</b> rango de plazos a analizar tras la señal (de 1 semana a 1 año). <b>Magnitud:</b> caída mínima semanal para contar como bajista (0% = cualquier caída, 1% = solo semanas con caída ≥1%). <b>Gap:</b> separación mínima entre señales para no contar la misma corrección dos veces.</div>', unsafe_allow_html=True)
    ac1, ac2, ac3 = st.columns(3)
    with ac1:
        DEF_H = [1,2,3,4,8,13,26,39,52]
        H_LABELS = ["1S","2S","3S","1M","2M","3M","6M","9M","1A"]
        h_range = st.select_slider("Rango de horizontes",
                                   options=H_LABELS, value=("1S","1A"))
        i_start = H_LABELS.index(h_range[0])
        i_end = H_LABELS.index(h_range[1])
        sel_h = DEF_H[i_start:i_end+1]
    with ac2:
        mag_filter = st.number_input("Magnitud mín %", 0.0, 20.0, 0.0, 0.1, help="0 = cualquier semana negativa cuenta. 0.5 = solo semanas con caída ≥0.5%. Útil para filtrar caídas triviales de -0.01%")
        gap_val = st.number_input("Gap entre señales (sem)", 0, 52, 4, 1, help="Si una corrección genera varias señales seguidas, el gap las agrupa en una sola. 4 semanas = solo cuenta la primera señal de cada episodio")
    with ac3:
        s_boot  = st.checkbox("Bootstrap (10K)", True, help="Test de permutaciones: ¿los retornos de la señal son mejores que el azar?")
        s_cross = st.checkbox("Cross-Asset", True, help="Qué hacen bonos, oro y VIX cuando se activa la señal")
        s_uw    = st.checkbox("Underwater", True, help="Gráfico de drawdown: cuánto cae y cuánto tarda en recuperar")
        cross_tickers_input = ""
        if s_cross:
            cross_tickers_input = st.text_input("Tickers cross", "^VIX, TLT, GLD, SPY", help="Activos a comparar en las fechas de señal")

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
    df["dn"] = (df["ret"] < -mag/100).astype(int)
    df["sma40"] = df["Close"].rolling(40, min_periods=40).mean()  # ~200-day MA
    return df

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

CRISIS = [
    ("1953-01","1954-01","Recesión 1953"),
    ("1957-01","1958-06","Recesión Eisenhower"),
    ("1962-01","1962-12","Flash Crash Kennedy"),
    ("1966-01","1966-12","Credit Crunch '66"),
    ("1969-06","1970-12","Recesión Nixon"),
    ("1973-01","1975-01","Crisis del Petróleo"),
    ("1977-01","1978-06","Mercado bajista '77"),
    ("1980-01","1982-12","Volcker / Recesión"),
    ("1987-08","1988-01","Black Monday"),
    ("1990-06","1991-03","Guerra del Golfo"),
    ("1997-07","1998-11","Crisis Asiática / LTCM"),
    ("2000-03","2003-03","Burbuja Dot-com"),
    ("2007-10","2009-06","Crisis Financiera Global"),
    ("2010-04","2010-08","Flash Crash / Euro"),
    ("2011-07","2011-12","Deuda US / Euro"),
    ("2015-06","2016-03","China / Petróleo"),
    ("2018-01","2018-04","Volmageddon"),
    ("2018-09","2019-01","Selloff Q4 2018"),
    ("2020-02","2020-05","COVID-19"),
    ("2022-01","2022-12","Inflación / Fed"),
    ("2025-01","2025-06","Aranceles Trump"),
    ("2025-07","2026-12","Post-aranceles"),
]

def _get_context(date):
    """Look up historical context for a signal date."""
    for start, end, label in CRISIS:
        s = pd.Timestamp(start); e = pd.Timestamp(end)
        if s <= date <= e:
            return label
    return "—"

def fwd_ret(df, sd, hs):
    """Forward returns + max loss + max DD + recovery + weeks to bottom + regime + intensity + context."""
    c = df["Close"]; mh = max(hs); rows = []
    sma = df["sma40"] if "sma40" in df.columns else None
    for d in sd:
        i = c.index.get_loc(d); p = c.iloc[i]
        r = {"date":d, "price":p}
        # Regime
        if sma is not None and pd.notna(sma.iloc[i]):
            r["regime"] = "🐂" if p >= sma.iloc[i] else "🐻"
        else:
            r["regime"] = "—"
        # Intensity: cumulative return over lookback window (10 weeks)
        lb_start = max(0, i - 10)
        r["intensity"] = (p / c.iloc[lb_start] - 1) if lb_start < i else np.nan
        # Historical context
        r["context"] = _get_context(d)
        # Forward returns
        for h in hs:
            t = i+h; r[f"{h}w"] = (c.iloc[t]/p-1) if t < len(c) else np.nan
        e = min(i+mh+1, len(c))
        if i+1 < e:
            fut = c.iloc[i:e]
            mn_val = fut.min(); mn_idx = fut.values.argmin()
            r["mloss"] = mn_val/p-1
            r["w2b"] = mn_idx
            pk = c.iloc[max(0,i-mh):i+1].max()
            r["mdd"] = mn_val/pk-1
        else:
            r["mloss"] = r["mdd"] = r["w2b"] = np.nan
        lim = min(i+mh*2, len(c)); rw = np.nan
        for fi in range(i+1, lim):
            if c.iloc[fi] >= p: rw = fi-i; break
        r["rec"] = rw
        rows.append(r)
    return pd.DataFrame(rows)

def current_drawdown(df):
    """Drawdown actual desde máximo de 52 semanas."""
    c = df["Close"]
    peak_52 = c.iloc[-52:].max() if len(c) >= 52 else c.max()
    current = c.iloc[-1]
    return (current / peak_52 - 1), peak_52, current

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
    c_arr = c.values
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
        curves[d.strftime("%Y-%m-%d")] = np.minimum.accumulate(ret)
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

def build_fwd(fdf, hs):
    cols = [("Fecha","date","dt"),("Contexto","context","txt"),("Rég","regime","txt"),("Caída Acum","intensity","pct"),("Precio","price","pr")]
    for h in hs: cols.append((HL.get(h,f"{h}S"), f"{h}w", "pct"))
    cols += [("Máx Pérdida","mloss","pct"),("Sem→Suelo","w2b","w"),("Máx DD","mdd","pct"),("Rec","rec","w")]
    hdr = "".join(f'<th>{c[0]}</th>' for c in cols)
    body = ""
    for _, row in fdf.iterrows():
        cells = ""
        for nm,k,fmt in cols:
            v = row.get(k, np.nan)
            if fmt=="dt": cells += f'<td style="text-align:left">{v.strftime("%Y-%m-%d") if pd.notna(v) else "—"}</td>'
            elif fmt=="txt": cells += f'<td style="text-align:center">{v}</td>'
            elif fmt=="pr": cells += f'<td>{v:.2f}</td>'
            elif fmt=="pct": cells += f'<td class="{_cc(v)}">{_fp(v)}</td>'
            elif fmt=="w": cells += f'<td class="muted">{"—" if pd.isna(v) else f"{int(v)}s"}</td>'
        body += f"<tr>{cells}</tr>\n"
    # Footer
    fc = ""
    for nm,k,fmt in cols:
        if fmt=="dt": fc += f'<td style="text-align:left">Resumen (N={len(fdf)})</td>'
        elif fmt=="txt": fc += "<td></td>"
        elif fmt=="pr": fc += "<td></td>"
        elif fmt=="pct":
            vs = fdf[k].dropna()
            if len(vs)>0:
                a=vs.mean(); hr=(vs>0).mean()
                fc += f'<td><span class="{"pos" if a>0 else "neg"}">{a:+.2%}</span><br><span class="muted" style="font-size:0.55rem">{hr:.0%} pos</span></td>'
            else: fc += '<td class="muted">—</td>'
        elif fmt=="w":
            vs = fdf[k].dropna()
            if len(vs)>0: fc += f'<td>{vs.median():.0f}s</td>'
            else: fc += '<td class="muted">—</td>'
    return f'<div class="tbl-wrap"><table class="ptable"><thead><tr>{hdr}</tr></thead><tbody>{body}</tbody><tfoot><tr>{fc}</tr></tfoot></table></div>'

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

def build_heat(fdf, hs):
    """Heatmap as HTML table with per-cell background color."""
    labels = [HL.get(h,f"{h}S") for h in hs]
    hdr = '<th>Señal</th>' + ''.join(f'<th>{lb}</th>' for lb in labels)
    body = ""
    for _, row in fdf.iterrows():
        date_str = row["date"].strftime("%Y-%m-%d") if pd.notna(row["date"]) else "—"
        cells = f'<td style="text-align:left">{date_str}</td>'
        for h in hs:
            v = row.get(f"{h}w", np.nan)
            if pd.isna(v):
                cells += '<td class="muted">—</td>'
            else:
                # Continuous color intensity
                a = min(abs(v) * 4, 0.55)
                if v > 0:
                    bg = f"rgba(52,200,138,{a:.2f})"
                    clr = "#fff" if a > 0.2 else P["pos"]
                else:
                    bg = f"rgba(229,85,98,{a:.2f})"
                    clr = "#fff" if a > 0.2 else P["neg"]
                cells += f'<td style="background:{bg};color:{clr};text-align:center">{v:+.1%}</td>'
        body += f"<tr>{cells}</tr>\n"
    return f'<table class="ptable"><thead><tr>{hdr}</tr></thead><tbody>{body}</tbody></table>'

def ch_boot(bd, ra, pct, hlabel):
    dist = np.array(bd[hlabel]); dist = dist[~np.isnan(dist)]; real = ra[hlabel]; pc = pct[hlabel]
    fig = go.Figure()
    fig.add_trace(go.Histogram(x=dist*100,nbinsx=80,marker_color=P["chart_bar"],opacity=0.7))
    fig.add_vline(x=real*100,line_color=P["gold"],line_width=2.5,
                  annotation_text=f"Señal: {real*100:.2f}% (P{pc:.0f})",
                  annotation_font=dict(color=P["gold"],size=11,family="IBM Plex Mono"),annotation_position="top")
    fig.add_vline(x=np.median(dist)*100,line_color=P["t3"],line_width=1,line_dash="dash")
    fig.update_layout(**_L(height=280, showlegend=False, xaxis=dict(title=f"{hlabel} Ret. Medio (%)"), yaxis=dict(title="Frecuencia")))
    return fig

def ch_uw(uw_curves):
    fig = go.Figure(); max_len = 0
    # Individual signals as filled areas
    for lb, uw in uw_curves.items():
        u = uw*100; max_len = max(max_len, len(u))
        fig.add_trace(go.Scatter(
            x=list(range(len(u))), y=u, mode="lines", name=lb,
            line=dict(width=0.8, color=P["neg"]),
            fill="tozeroy", fillcolor="rgba(229,85,98,0.08)",
            opacity=0.5,
        ))
    # Average as filled area (stronger)
    avg = [np.mean([uw_curves[k][i]*100 for k in uw_curves if i<len(uw_curves[k])]) for i in range(max_len)]
    med = [np.median([uw_curves[k][i]*100 for k in uw_curves if i<len(uw_curves[k])]) for i in range(max_len)]
    fig.add_trace(go.Scatter(
        x=list(range(len(avg))), y=avg, mode="lines", name="Media",
        line=dict(width=2.5, color=P["gold"]),
        fill="tozeroy", fillcolor="rgba(212,168,67,0.12)",
    ))
    fig.add_trace(go.Scatter(
        x=list(range(len(med))), y=med, mode="lines", name="Mediana",
        line=dict(width=2, color=P["cyan"], dash="dot"),
    ))
    # Water level
    fig.add_hline(y=0, line_color=P["blue"], line_width=1.5, annotation_text="Nivel de señal",
                  annotation_font=dict(color=P["t3"], size=9, family="IBM Plex Mono"),
                  annotation_position="top left")
    fig.update_layout(**_L(height=350, xaxis=dict(title="Semanas →"), yaxis=dict(title="Drawdown (%)")))
    return fig

# ═══════════════════════════════════════════════
# ANÁLISIS
# ═══════════════════════════════════════════════

def analyze(tk, wdf, st_type, sigs, hs, boot, cross, cross_in, uw, desc, mag):
    tw = len(wdf.dropna(subset=["ret"]))
    rar = len(sigs)/tw*100 if tw > 0 else 0
    mag_txt = f" (≥{mag:.1f}%)" if mag > 0 else ""
    dd_pct, dd_peak, dd_cur = current_drawdown(wdf)

    st.markdown(f"""<div class="cards">
        <div class="sc"><div class="sc-l">Ticker</div><div class="sc-v gd">{tk.upper()}</div></div>
        <div class="sc"><div class="sc-l">Señal</div><div class="sc-v sm">{desc}{mag_txt}</div></div>
        <div class="sc"><div class="sc-l">Histórico</div><div class="sc-v">{wdf.index[0].strftime('%Y')}–{wdf.index[-1].strftime('%Y')}</div></div>
        <div class="sc"><div class="sc-l">Señales</div><div class="sc-v">{len(sigs)}</div></div>
        <div class="sc"><div class="sc-l">Rareza</div><div class="sc-v">{rar:.2f}%</div></div>
        <div class="sc"><div class="sc-l">DD desde máx 52s</div><div class="sc-v {"neg" if dd_pct < -0.05 else ""}">{dd_pct:+.1%}</div></div>
    </div>""", unsafe_allow_html=True)

    if not sigs:
        st.warning("No se encontraron señales."); return None

    # Status bar
    if st_type == "X de últimas Y bajistas":
        cur = int(wdf["rd"].iloc[-1]) if pd.notna(wdf["rd"].iloc[-1]) else 0
        on = cur >= threshold_x; kind = f"de últimas {lookback_y}"
    else:
        cur = int(wdf["cd"].iloc[-1]) if pd.notna(wdf["cd"].iloc[-1]) else 0
        on = cur >= consecutive_n; kind = "consecutivas"
    lbl = f'<span class="on-lbl">Señal Activa</span>' if on else "Inactiva"
    st.markdown(f'<div class="stbar"><div class="dot {"on" if on else "off"}"></div>'
                f'<span class="stbar-t"><b>{cur}</b> semanas bajistas {kind} · {lbl}</span></div>', unsafe_allow_html=True)

    # 1. Precio con señales
    st.markdown('<div class="sh">Precio · Señales</div>', unsafe_allow_html=True)
    st.markdown('<div class="sh-cap">Precio semanal en escala logarítmica. Los diamantes rojos marcan cada fecha en la que se activó la señal.</div>', unsafe_allow_html=True)
    st.plotly_chart(ch_price(wdf, sigs), use_container_width=True)

    # 2. Contador (solo X de Y)
    if st_type == "X de últimas Y bajistas":
        st.markdown(f'<div class="sh">Semanas Bajistas · Últimas {lookback_y}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="sh-cap">Número de semanas con cierre negativo dentro de las últimas {lookback_y}. Las barras doradas superan el umbral de {threshold_x}.</div>', unsafe_allow_html=True)
        st.plotly_chart(ch_rolling(wdf, threshold_x), use_container_width=True)

    # 3. Tabla de retornos futuros (con max loss, weeks to bottom, max DD, recovery en footer)
    st.markdown('<div class="sh">Retornos Futuros</div>', unsafe_allow_html=True)
    st.markdown('<div class="sh-cap">Retorno del precio tras cada señal. <b>Contexto</b>: evento histórico. <b>Rég</b>: 🐂 sobre / 🐻 bajo media 40 semanas. <b>Caída Acum</b>: retorno de las 10 semanas previas (intensidad). <b>Sem→Suelo</b>: semanas hasta el mínimo. <b>Rec</b>: semanas hasta recuperar.</div>', unsafe_allow_html=True)
    fd = fwd_ret(wdf, sigs, hs)
    st.markdown(build_fwd(fd, hs), unsafe_allow_html=True)

    # 3b. Régimen bull vs bear
    if "regime" in fd.columns and len(fd) >= 2:
        bulls = fd[fd["regime"]=="🐂"]
        bears = fd[fd["regime"]=="🐻"]
        if len(bulls) > 0 and len(bears) > 0:
            st.markdown('<div class="sh">Split por Régimen · Bull vs Bear</div>', unsafe_allow_html=True)
            st.markdown('<div class="sh-cap">Señales separadas según si el precio estaba por encima (🐂) o por debajo (🐻) de la media de 40 semanas (~200 días) en el momento de la señal.</div>', unsafe_allow_html=True)
            ret_cols = [f"{h}w" for h in hs]
            hdr = '<th>Régimen</th><th>N</th>'
            for h in hs: hdr += f'<th>{HL.get(h,f"{h}S")}</th>'
            hdr += '<th>Rec Med</th>'
            body = ""
            for label, subset in [("🐂 Bull", bulls), ("🐻 Bear", bears)]:
                row = f'<td style="text-align:left">{label}</td><td>{len(subset)}</td>'
                for h in hs:
                    v = subset[f"{h}w"].dropna()
                    if len(v) > 0:
                        a = v.mean(); hit = (v>0).mean()
                        row += f'<td class="{_cc(a)}">{_fp(a)}<br><span class="muted" style="font-size:0.55rem">{hit:.0%}</span></td>'
                    else:
                        row += '<td class="muted">—</td>'
                rv = subset["rec"].dropna() if "rec" in subset.columns else pd.Series()
                row += f'<td>{rv.median():.0f}s</td>' if len(rv)>0 else '<td class="muted">—</td>'
                body += f"<tr>{row}</tr>"
            st.markdown(f'<table class="ptable"><thead><tr>{hdr}</tr></thead><tbody>{body}</tbody></table>', unsafe_allow_html=True)

    # 3c. Split por intensidad
    if "intensity" in fd.columns and len(fd) >= 4:
        med_int = fd["intensity"].median()
        intense = fd[fd["intensity"] <= med_int]  # more negative = more intense
        mild = fd[fd["intensity"] > med_int]
        if len(intense) > 0 and len(mild) > 0:
            st.markdown('<div class="sh">Split por Intensidad</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="sh-cap">Señales partidas por la mediana de caída acumulada ({med_int:+.1%}). <b>Intensa</b>: la venta previa fue más severa. <b>Suave</b>: la caída acumulada fue menor. ¿Se recuperan igual?</div>', unsafe_allow_html=True)
            hdr2 = '<th>Intensidad</th><th>N</th><th>Caída Med</th>'
            for h in hs: hdr2 += f'<th>{HL.get(h,f"{h}S")}</th>'
            hdr2 += '<th>Rec Med</th>'
            body2 = ""
            for label, subset in [("🔴 Intensa", intense), ("🟡 Suave", mild)]:
                im = subset["intensity"].median()
                row2 = f'<td style="text-align:left">{label}</td><td>{len(subset)}</td><td class="{_cc(im)}">{_fp(im)}</td>'
                for h in hs:
                    v = subset[f"{h}w"].dropna()
                    if len(v) > 0:
                        a = v.mean(); hit = (v>0).mean()
                        row2 += f'<td class="{_cc(a)}">{_fp(a)}<br><span class="muted" style="font-size:0.55rem">{hit:.0%}</span></td>'
                    else:
                        row2 += '<td class="muted">—</td>'
                rv = subset["rec"].dropna() if "rec" in subset.columns else pd.Series()
                row2 += f'<td>{rv.median():.0f}s</td>' if len(rv)>0 else '<td class="muted">—</td>'
                body2 += f"<tr>{row2}</tr>"
            st.markdown(f'<table class="ptable"><thead><tr>{hdr2}</tr></thead><tbody>{body2}</tbody></table>', unsafe_allow_html=True)

    # 4. Bootstrap
    if boot and len(sigs) >= 2:
        st.markdown('<div class="sh">Bootstrap · 10.000 Permutaciones</div>', unsafe_allow_html=True)
        st.markdown('<div class="sh-cap">¿Son los retornos de la señal distintos del azar? Se eligen al azar el mismo número de fechas 10.000 veces y se compara. Un percentil &gt;95 o &lt;5 indica que la señal es estadísticamente inusual.</div>', unsafe_allow_html=True)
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
                        <div class="bb-row"><span class="bb-label"></span><span class="bb-val" style="font-size:0.65rem">{interp}</span></div>
                    </div>""", unsafe_allow_html=True)
            best_lb = max(pct, key=lambda k: abs(pct[k]-50) if pd.notna(pct[k]) else 0)
            st.plotly_chart(ch_boot(bd, ra, pct, best_lb), use_container_width=True)

    # 5. Heatmap
    if len(sigs) > 1:
        st.markdown('<div class="sh">Mapa de Calor</div>', unsafe_allow_html=True)
        st.markdown('<div class="sh-cap">Cada fila es una señal histórica, cada columna un horizonte. Verde = retorno positivo, rojo = negativo. Intensidad proporcional a la magnitud.</div>', unsafe_allow_html=True)
        st.markdown(build_heat(fd, hs), unsafe_allow_html=True)

    # 6. Underwater
    if uw and len(sigs) > 1:
        st.markdown('<div class="sh">Curvas Underwater</div>', unsafe_allow_html=True)
        st.markdown('<div class="sh-cap">Máximo drawdown acumulado desde el precio de la señal. Muestra cuánto cae y cuánto dura el dolor antes de recuperar. La línea dorada es la media, la cyan la mediana.</div>', unsafe_allow_html=True)
        st.plotly_chart(ch_uw(underwater(wdf, sigs, max(hs))), use_container_width=True)

    # 7. Cross-asset
    if cross and cross_in:
        st.markdown('<div class="sh">Cross-Asset</div>', unsafe_allow_html=True)
        st.markdown('<div class="sh-cap">Retornos de otros activos (bonos, oro, VIX, etc.) en las mismas fechas de señal. Permite ver correlaciones y oportunidades de cobertura o rotación.</div>', unsafe_allow_html=True)
        with st.spinner("Cross-asset..."):
            ca_dfs = fetch_cross(cross_in)
        if ca_dfs:
            ca_df, kh = cross_ret(sigs, ca_dfs, hs)
            st.markdown(build_cross(ca_df, ca_dfs, kh), unsafe_allow_html=True)

    # 8. Scanner de parámetros
    if st_type == "X de últimas Y bajistas" and len(sigs) >= 1:
        st.markdown('<div class="sh">Scanner de Parámetros</div>', unsafe_allow_html=True)
        st.markdown('<div class="sh-cap">Grid search: retorno medio a 6M (o el horizonte más largo disponible) para cada combinación de X (mín bajistas) e Y (ventana). Encuentra los parámetros óptimos.</div>', unsafe_allow_html=True)
        # Reference horizon: 26w (6M) if available, otherwise max
        ref_h = 26 if 26 in hs else max(hs)
        ref_label = HL.get(ref_h, f"{ref_h}S")
        y_range = list(range(max(5, lookback_y-4), min(21, lookback_y+5)))
        x_range = list(range(max(3, threshold_x-4), min(max(y_range)+1, threshold_x+4)))
        scan_hdr = f'<th>X \\ Y</th>'
        for y in y_range: scan_hdr += f'<th>{y}</th>'
        scan_body = ""
        for x in x_range:
            row = f'<td style="text-align:left;font-weight:600">{x}</td>'
            for y in y_range:
                if x > y:
                    row += '<td class="muted">—</td>'; continue
                _, s_scan = sig_xofy(wdf, x, y, gap_val)
                if len(s_scan) == 0:
                    row += '<td class="muted">0</td>'; continue
                c = wdf["Close"]
                rets = []
                for d in s_scan:
                    idx = c.index.get_loc(d); t = idx + ref_h
                    if t < len(c): rets.append(c.iloc[t]/c.iloc[idx]-1)
                if rets:
                    avg = np.mean(rets); n = len(rets)
                    a = min(abs(avg)*4, 0.55)
                    if avg > 0:
                        bg = f"rgba(52,200,138,{a:.2f})"; clr = "#fff" if a>0.2 else P["pos"]
                    else:
                        bg = f"rgba(229,85,98,{a:.2f})"; clr = "#fff" if a>0.2 else P["neg"]
                    is_current = (x == threshold_x and y == lookback_y)
                    border = f"border:2px solid {P['gold']};" if is_current else ""
                    row += f'<td style="background:{bg};color:{clr};text-align:center;{border}">{avg:+.1%}<br><span style="font-size:0.5rem;opacity:0.7">n={n}</span></td>'
                else:
                    row += '<td class="muted">0</td>'
            scan_body += f"<tr>{row}</tr>"
        st.markdown(f'<div class="sh-cap" style="margin-bottom:0.3rem">Horizonte de referencia: <b>{ref_label}</b> · Celda bordeada en dorado = parámetros actuales</div>', unsafe_allow_html=True)
        st.markdown(f'<table class="ptable"><thead><tr>{scan_hdr}</tr></thead><tbody>{scan_body}</tbody></table>', unsafe_allow_html=True)

    csv = fd.copy(); csv["date"] = csv["date"].dt.strftime("%Y-%m-%d")
    return csv


# ═══════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════

if run:
    aw, asig, acsv = {}, {}, {}
    multi = len(tickers) > 1
    for i, tk in enumerate(tickers):
        with st.spinner(f"Cargando {tk}..."):
            w = fetch(tk)
        if w.empty: st.error(f"Sin datos para '{tk}'."); continue
        # Apply date range filter
        w = w[(w.index.year >= date_range[0]) & (w.index.year <= date_range[1])]
        if w.empty: st.error(f"Sin datos para '{tk}' en el rango {date_range[0]}–{date_range[1]}."); continue
        w = prep(w, mag_filter)
        if signal_type == "X de últimas Y bajistas":
            w, s = sig_xofy(w, threshold_x, lookback_y, gap_val)
            desc = f"{threshold_x} de {lookback_y} bajistas"
        else:
            w, s = sig_consec(w, consecutive_n, gap_val)
            desc = f"{consecutive_n} consecutivas"
        aw[tk] = w; asig[tk] = s
        if not multi:
            csv = analyze(tk, w, signal_type, s, sel_h, s_boot, s_cross, cross_tickers_input, s_uw, desc, mag_filter)
            if csv is not None: acsv[tk] = csv
        else:
            with st.expander(f"**{tk.upper()}** · {len(s)} señales", expanded=(i==0)):
                csv = analyze(tk, w, signal_type, s, sel_h, s_boot, s_cross, cross_tickers_input, s_uw, desc, mag_filter)
                if csv is not None: acsv[tk] = csv

    # Multi comparison
    if multi and len(aw) > 1:
        st.markdown('<div class="sh">Comparación Multi-Ticker</div>', unsafe_allow_html=True)
        st.markdown('<div class="sh-cap">Resumen de la misma señal aplicada a cada ticker: número de ocurrencias, rareza, retorno medio por horizonte y porcentaje de acierto.</div>', unsafe_allow_html=True)
        hdr = "<th>Ticker</th><th>N</th><th>Rareza</th>"
        for h in sel_h: hdr += f"<th>{HL.get(h,f'{h}S')}</th><th>Hit%</th>"
        body = ""
        for tk in tickers:
            if tk not in asig or not asig[tk]: continue
            f = fwd_ret(aw[tk], asig[tk], sel_h)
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
