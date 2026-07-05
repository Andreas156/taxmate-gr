
import streamlit as st
import pandas as pd
import json, math, re
from pathlib import Path
from datetime import datetime, date

APP = Path(__file__).parent
DATA = APP / "data"
EVIDENCE = APP / "evidence"
EXPORTS = APP / "exports"
CONFIG = APP / "config"
RULES_PATH = CONFIG / "tax_rules_2025.json"

for p in [DATA, EVIDENCE, EXPORTS, CONFIG]:
    p.mkdir(exist_ok=True)

st.set_page_config(
    page_title="TaxMate GR v11",
    page_icon="🧾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================
# UI CSS
# =========================
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=Space+Grotesk:wght@500;600;700&family=JetBrains+Mono:wght@500;600;700&display=swap');

:root {
  --bg0:#05070d;
  --bg1:#05070d;
  --card:rgba(19,25,40,.68);
  --card2:rgba(19,25,40,.5);
  --border:rgba(255,255,255,.10);
  --text:#f3f6fc;
  --muted:#8993ac;
  --blue:#22d3ee;
  --violet:#818cf8;
  --pink:#c084fc;
  --green:#34d399;
  --yellow:#fbbf24;
  --red:#f87171;
  --font-sans:'Inter', system-ui, -apple-system, "Segoe UI", sans-serif;
  --font-display:'Space Grotesk', var(--font-sans);
  --font-mono:'JetBrains Mono', monospace;
  --gradient-primary: linear-gradient(135deg,#22d3ee,#818cf8 55%,#c084fc);
}
html, body, [class*="css"] {
  font-family: var(--font-sans);
}
.stApp {
  color:var(--text);
  background:
    radial-gradient(1100px 620px at 12% -8%, rgba(34,211,238,.14), transparent 60%),
    radial-gradient(900px 700px at 108% 8%, rgba(167,139,250,.16), transparent 55%),
    radial-gradient(700px 500px at 50% 115%, rgba(52,211,153,.08), transparent 60%),
    repeating-linear-gradient(0deg, rgba(255,255,255,.025) 0px, rgba(255,255,255,.025) 1px, transparent 1px, transparent 42px),
    repeating-linear-gradient(90deg, rgba(255,255,255,.025) 0px, rgba(255,255,255,.025) 1px, transparent 1px, transparent 42px),
    var(--bg0);
}
[data-testid="stSidebar"] {
  background: rgba(8,11,19,.90);
  backdrop-filter: blur(20px);
  border-right:1px solid var(--border);
}
[data-testid="stSidebar"] * { color:#e5e7eb !important; }
[data-testid="stSidebar"] label[data-baseweb="radio"] {
  border-radius:12px;
  padding:.4rem .55rem;
  margin-bottom:.15rem;
  transition:background .15s ease;
}
[data-testid="stSidebar"] label[data-baseweb="radio"]:has(input:checked) {
  background:rgba(34,211,238,.10);
}
[data-testid="stSidebar"] label[data-baseweb="radio"]:has(input:checked) div {
  color:var(--blue) !important;
}
.block-container { padding-top:1.2rem; padding-bottom:2.8rem; max-width:1380px; }

.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] > div,
.stMultiSelect div[data-baseweb="select"] > div {
  background:rgba(15,20,32,.85) !important;
  color:#f3f6fc !important;
  border:1px solid var(--border) !important;
  border-radius:8px !important;
  min-height:43px !important;
}
.stTextInput input::placeholder, .stTextArea textarea::placeholder { color:var(--muted) !important; }
label, p, div, span { color:inherit; }

.stButton > button, .stDownloadButton > button {
  border-radius:9999px !important;
  border:1px solid rgba(255,255,255,.14) !important;
  background:var(--gradient-primary) !important;
  color:#04101a !important;
  font-weight:700 !important;
  box-shadow:0 14px 36px rgba(0,0,0,.35);
}
.stButton > button:hover, .stDownloadButton > button:hover {
  border-color:rgba(34,211,238,.72) !important;
  transform:translateY(-1px);
}
.stButton > button[kind="secondary"] {
  background:transparent !important;
  color:var(--text) !important;
  border:1px solid var(--border-accent, rgba(125,211,252,.35)) !important;
  font-weight:600 !important;
  box-shadow:none;
}
.hero {
  border:1px solid var(--border);
  border-radius:24px;
  padding:1.15rem 1.25rem;
  background:var(--card);
  backdrop-filter: blur(20px);
  box-shadow:0 20px 50px rgba(0,0,0,.5);
  margin-bottom:1.15rem;
  min-height:142px;
}
.banner-grid {
  display:grid;
  grid-template-columns: 1.4fr .8fr;
  gap:1rem;
  align-items:center;
}
@media (max-width: 980px) {
  .banner-grid { grid-template-columns:1fr; }
}
.brand-row {
  display:flex;
  gap:1rem;
  align-items:center;
}
.brand-mark {
  width:58px;
  height:58px;
  border-radius:18px;
  display:flex;
  align-items:center;
  justify-content:center;
  background:var(--gradient-primary);
  color:#04101a;
  font-weight:900;
  font-size:1.15rem;
  letter-spacing:-.04em;
  box-shadow:0 18px 38px rgba(34,211,238,.18);
  flex:0 0 auto;
}
.hero h1 {
  color:var(--text);
  font-family:var(--font-display);
  font-size:2.05rem;
  line-height:1.05;
  letter-spacing:-.045em;
  margin:0;
  font-weight:700;
}
.hero p {
  color:#c4cde0;
  max-width:760px;
  font-size:.96rem;
  margin:.45rem 0 0;
}
.banner-right {
  display:flex;
  justify-content:flex-end;
  gap:.55rem;
  flex-wrap:wrap;
}
.status-chip {
  display:inline-flex;
  align-items:center;
  gap:.35rem;
  padding:.46rem .70rem;
  border-radius:999px;
  border:1px solid var(--border);
  background:rgba(15,20,32,.72);
  color:#dbeafe;
  font-size:.78rem;
  font-weight:700;
}
.pill {
  display:inline-flex;
  align-items:center;
  gap:.45rem;
  padding:.38rem .68rem;
  border:1px solid var(--border);
  background:rgba(15,20,32,.70);
  color:#dbeafe;
  border-radius:999px;
  font-size:.78rem;
  font-weight:700;
  margin-bottom:.7rem;
}
.grid3 { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:1rem; }
.grid2 { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:1rem; }
@media (max-width: 980px) { .grid3,.grid2 { grid-template-columns:1fr; } }
.card {
  border:1px solid var(--border); border-radius:16px; padding:1.15rem;
  background:var(--card);
  backdrop-filter: blur(20px);
  box-shadow:0 20px 50px rgba(0,0,0,.5); margin-bottom:1rem;
}
.card h3 { margin:.1rem 0 .45rem; font-weight:700; letter-spacing:-.025em; color:var(--text); font-family:var(--font-display); }
.card p,.card li { color:#c4cde0; font-size:.93rem; }
.icon {
  width:46px; height:46px; border-radius:17px; display:flex; align-items:center; justify-content:center;
  background:var(--gradient-primary);
  color:#04101a; font-weight:900; margin-bottom:.7rem;
  box-shadow:0 14px 30px rgba(34,211,238,.18);
}
.panel {
  border:1px solid var(--border); border-radius:16px; padding:1.2rem;
  background:var(--card2); backdrop-filter: blur(20px); box-shadow:0 20px 50px rgba(0,0,0,.45); margin-bottom:1rem;
}
.section-title { color:var(--text); font-family:var(--font-display); font-size:1.5rem; font-weight:700; letter-spacing:-.04em; margin:0 0 .25rem; }
.subtle { color:var(--muted); font-size:.92rem; }
.tm-eyebrow { font-size:.8125rem; font-weight:600; letter-spacing:.18em; text-transform:uppercase; color:var(--muted); }
.metricbox {
  border:1px solid var(--border); border-radius:16px; padding:1rem;
  background:var(--card);
  backdrop-filter: blur(20px);
  box-shadow:0 14px 36px rgba(0,0,0,.4); margin-bottom:1rem;
}
.metricbox .label { color:var(--muted); font-size:.75rem; text-transform:uppercase; letter-spacing:.08em; font-weight:700; }
.metricbox .value { color:var(--text); font-family:var(--font-mono); font-size:1.52rem; font-weight:700; letter-spacing:-.02em; margin-top:.25rem; }
.metricbox .hint { color:var(--muted); font-size:.78rem; }
.stepper {
  display:flex; gap:.55rem; flex-wrap:wrap; margin:.8rem 0 1.2rem;
}
.step {
  padding:.56rem .9rem; border:1px solid var(--border); border-radius:999px;
  background:rgba(19,25,40,.5); color:#c4cde0; font-weight:700; font-size:.9rem;
}
.step.active {
  background:var(--gradient-primary);
  color:#04101a; border-color:transparent; font-weight:800;
}
.question-card {
  border:1px solid var(--border); border-radius:24px; padding:1.4rem;
  background:var(--card); backdrop-filter: blur(20px);
  box-shadow:0 24px 60px rgba(0,0,0,.5);
}
.question-card h2 { color:var(--text); font-family:var(--font-display); font-size:1.55rem; letter-spacing:-.035em; margin:.2rem 0 .35rem; }
.question-card p { color:#c4cde0; }
.risk { border:1px solid var(--border); border-radius:16px; padding:1rem 1.05rem; background:var(--card2); backdrop-filter: blur(20px); margin:.65rem 0; }
.risk.high { border-left:4px solid var(--red); background:rgba(248,113,113,.08); }
.risk.medium { border-left:4px solid var(--yellow); background:rgba(251,191,36,.08); }
.risk.low { border-left:4px solid var(--green); background:rgba(52,211,153,.08); }
.risk.info { border-left:4px solid var(--blue); background:rgba(34,211,238,.08); }
.risk b { color:var(--text); }
.risk span { color:#c4cde0; }
.docbadge {
  display:inline-block; padding:.32rem .58rem; border-radius:999px;
  border:1px solid var(--border); background:rgba(19,25,40,.6);
  color:#dbeafe; font-size:.78rem; font-weight:700; margin-right:.35rem;
}
.successline { color:var(--green); font-weight:700; }
.warnline { color:var(--yellow); font-weight:700; }
.badline { color:var(--red); font-weight:700; }
hr { border-color:var(--border); }
[data-testid="stDataFrame"] { border:1px solid var(--border); border-radius:16px; overflow:hidden; }
.streamlit-expanderHeader { color:var(--text) !important; background:rgba(19,25,40,.55) !important; border-radius:14px !important; }

.commercial-hero {
  border:1px solid var(--border);
  border-radius:24px;
  padding:1.35rem 1.45rem;
  background:var(--card); backdrop-filter: blur(20px);
  box-shadow:0 24px 60px rgba(0,0,0,.5);
  margin-bottom:1.15rem;
}
.commercial-hero-top { display:flex; justify-content:space-between; align-items:flex-start; gap:1rem; flex-wrap:wrap; }
.commercial-brand { display:flex; align-items:center; gap:1rem; }
.commercial-logo {
  width:56px; height:56px; border-radius:18px;
  background:var(--gradient-primary);
  display:flex; align-items:center; justify-content:center;
  font-weight:900; color:#04101a; letter-spacing:-.05em;
  box-shadow:0 16px 34px rgba(34,211,238,.20);
}
.commercial-hero h1 { color:var(--text); font-family:var(--font-display); font-size:2.0rem; line-height:1.04; letter-spacing:-.045em; margin:0; font-weight:700; }
.commercial-hero p { color:#c4cde0; margin:.42rem 0 0; max-width:780px; font-size:.96rem; }
.commercial-actions { display:flex; gap:.55rem; flex-wrap:wrap; justify-content:flex-end; }
.action-chip {
  display:inline-flex; align-items:center; gap:.4rem;
  border:1px solid var(--border); background:rgba(19,25,40,.6);
  padding:.48rem .72rem; border-radius:999px; color:#dbeafe; font-size:.78rem; font-weight:700;
}
.empty-state {
  border:1px dashed var(--border); border-radius:24px;
  padding:1.25rem; background:rgba(19,25,40,.4); color:#c4cde0; margin:1rem 0;
}
.empty-state h3 { color:var(--text); margin:.1rem 0 .35rem; font-size:1.15rem; }
.report-hero {
  border:1px solid var(--border); border-radius:24px; padding:1.25rem;
  background:var(--card); backdrop-filter: blur(20px);
  box-shadow:0 20px 50px rgba(0,0,0,.45); margin-bottom:1rem;
}
.report-hero h2 { color:var(--text); font-family:var(--font-display); margin:.1rem 0 .3rem; font-size:1.55rem; letter-spacing:-.04em; }
.report-hero p { color:#c4cde0; margin:.2rem 0; }
.report-summary-grid { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:.9rem; margin:1rem 0; }
@media (max-width:980px){ .report-summary-grid{grid-template-columns:1fr 1fr;} }
@media (max-width:620px){ .report-summary-grid{grid-template-columns:1fr;} }
.friendly-box {
  border:1px solid var(--border); border-radius:16px; padding:1rem;
  background:rgba(19,25,40,.5); margin:.75rem 0;
}
.friendly-box h3 { color:var(--text); margin:.05rem 0 .4rem; font-size:1.08rem; }
.friendly-box p, .friendly-box li { color:#c4cde0; font-size:.92rem; }
.status-ok { color:var(--green); font-weight:700; }
.status-warn { color:var(--yellow); font-weight:700; }
.status-bad { color:var(--red); font-weight:700; }

/* Unified Home dashboard */
.tm-header-row {
  display:flex; justify-content:space-between; align-items:flex-end; gap:1rem; flex-wrap:wrap;
  margin-bottom:1.1rem;
}
.tm-header-row h1 { color:var(--text); font-family:var(--font-display); font-size:2.1rem; letter-spacing:-.045em; margin:.3rem 0 0; font-weight:700; }
.tm-header-actions { display:flex; gap:.6rem; flex-wrap:wrap; }
.tm-kpi-grid { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:1rem; margin-bottom:1rem; }
@media (max-width:1100px){ .tm-kpi-grid{grid-template-columns:repeat(2,minmax(0,1fr));} }
@media (max-width:640px){ .tm-kpi-grid{grid-template-columns:1fr;} }
.tm-kpi-card {
  border:1px solid var(--border); border-radius:16px; padding:1.1rem;
  background:var(--card); backdrop-filter: blur(20px);
  box-shadow:0 20px 50px rgba(0,0,0,.4);
}
.tm-kpi-card.accent { border-color:rgba(34,211,238,.35); }
.tm-icon-tile { width:38px; height:38px; border-radius:12px; display:flex; align-items:center; justify-content:center; font-size:1.05rem; margin-bottom:.7rem; }
.tm-icon-tile--emerald { background:rgba(52,211,153,.15); color:var(--green); }
.tm-icon-tile--violet  { background:rgba(167,139,250,.15); color:#a78bfa; }
.tm-icon-tile--cyan    { background:rgba(34,211,238,.15); color:var(--blue); }
.tm-icon-tile--amber   { background:rgba(251,191,36,.15); color:var(--yellow); }
.tm-kpi-card .label { color:var(--muted); font-size:.74rem; text-transform:uppercase; letter-spacing:.09em; font-weight:700; }
.tm-kpi-card .value { color:var(--text); font-family:var(--font-mono); font-size:1.5rem; font-weight:700; letter-spacing:-.02em; margin-top:.2rem; }

.tm-mid-grid { display:grid; grid-template-columns:1fr 1fr 1.1fr; gap:1rem; margin-bottom:1rem; }
@media (max-width:1150px){ .tm-mid-grid{grid-template-columns:1fr;} }
.tm-mid-panel {
  border:1px solid var(--border); border-radius:16px; padding:1.15rem;
  background:var(--card2); backdrop-filter: blur(20px); box-shadow:0 20px 50px rgba(0,0,0,.4);
}
.tm-mid-panel h3 { color:var(--text); font-family:var(--font-display); margin:0 0 1rem; font-size:1.05rem; letter-spacing:-.02em; }
.tm-ring-wrap { display:flex; align-items:center; justify-content:center; padding:.5rem 0; }
.tm-stage-row {
  display:flex; justify-content:space-between; align-items:center; gap:.6rem;
  padding:.55rem 0; border-bottom:1px solid rgba(255,255,255,.06); color:#c4cde0; font-size:.9rem;
}
.tm-stage-row:last-child { border-bottom:none; }
.tm-badge-done, .tm-badge-pending {
  display:inline-flex; align-items:center; padding:.22rem .6rem; border-radius:999px; font-size:.72rem; font-weight:700;
}
.tm-badge-done { background:rgba(52,211,153,.15); color:var(--green); }
.tm-badge-pending { background:transparent; border:1px solid var(--border); color:var(--muted); }
.tm-quicknav-row {
  display:flex; justify-content:space-between; align-items:center; gap:.6rem;
  padding:.6rem .1rem; border-bottom:1px solid rgba(255,255,255,.06); color:var(--text); font-weight:600; font-size:.92rem;
}
.tm-quicknav-row:last-child { border-bottom:none; }
.tm-quicknav-row .arrow { color:var(--blue); }

.tm-bottom-grid { display:grid; grid-template-columns:1.3fr 1fr; gap:1rem; margin-bottom:1rem; }
@media (max-width:1100px){ .tm-bottom-grid{grid-template-columns:1fr;} }
.tm-income-bar { display:flex; width:100%; height:14px; border-radius:999px; overflow:hidden; background:rgba(255,255,255,.06); margin:.8rem 0 1rem; }
.tm-income-bar span { height:100%; }
.tm-checkpoint-row { display:flex; align-items:flex-start; gap:.6rem; padding:.5rem 0; color:#c4cde0; font-size:.88rem; }
.tm-checkpoint-dot { width:8px; height:8px; border-radius:50%; margin-top:.35rem; flex:0 0 auto; }

/* v14 sexy product dashboard (retained for other pages/back-compat) */
.tm-app-shell-note {
  color:var(--muted);
  font-size:.78rem;
  letter-spacing:.02em;
}
.sexy-layout {
  display:grid;
  grid-template-columns: 2.15fr .95fr;
  gap:1rem;
  margin-bottom:1rem;
}
@media (max-width:1100px){ .sexy-layout{grid-template-columns:1fr;} }
.sexy-hero {
  position:relative;
  overflow:hidden;
  min-height:230px;
  border-radius:24px;
  border:1px solid var(--border);
  background:var(--card);
  backdrop-filter: blur(20px);
  box-shadow:0 28px 70px rgba(0,0,0,.5);
  padding:1.55rem;
}
.sexy-hero:before {
  content:"";
  position:absolute;
  inset:-80px -110px auto auto;
  width:390px;
  height:390px;
  background:conic-gradient(from 180deg, rgba(34,211,238,.0), rgba(34,211,238,.26), rgba(129,140,248,.34), rgba(192,132,252,.22), rgba(34,211,238,.0));
  border-radius:50%;
  filter:blur(7px);
  opacity:.70;
}
.sexy-hero-content { position:relative; z-index:2; max-width:720px; }
.version-chip {
  display:inline-flex;
  align-items:center;
  gap:.4rem;
  border:1px solid rgba(34,211,238,.28);
  background:rgba(34,211,238,.12);
  color:#a5f3fc;
  padding:.40rem .72rem;
  border-radius:999px;
  font-size:.78rem;
  font-weight:700;
  margin-bottom:1rem;
}
.sexy-hero h1 {
  color:var(--text);
  font-family:var(--font-display);
  margin:0;
  font-size:clamp(2rem,4.3vw,3.55rem);
  line-height:1.0;
  letter-spacing:-.06em;
  font-weight:700;
}
.gradient-word {
  background:var(--gradient-primary);
  -webkit-background-clip:text;
  background-clip:text;
  color:transparent;
}
.sexy-hero p {
  color:#c4cde0;
  margin:.85rem 0 0;
  font-size:1.02rem;
  line-height:1.65;
  max-width:690px;
}
.hero-illustration {
  position:absolute;
  right:35px;
  top:40px;
  width:210px;
  height:155px;
  border-radius:32px;
  background:
    linear-gradient(135deg, rgba(129,140,248,.50), rgba(34,211,238,.28)),
    radial-gradient(circle at 35% 20%, rgba(255,255,255,.24), transparent 25%);
  box-shadow:0 30px 70px rgba(129,140,248,.35);
  transform:rotate(3deg);
  opacity:.95;
}
.hero-illustration:before {
  content:"";
  position:absolute;
  width:112px;
  height:142px;
  left:48px;
  top:-23px;
  border-radius:20px;
  background:linear-gradient(180deg, rgba(255,255,255,.22), rgba(255,255,255,.08));
  border:1px solid rgba(255,255,255,.28);
  box-shadow:0 20px 50px rgba(34,211,238,.18);
}
.hero-illustration:after {
  content:"✓";
  position:absolute;
  right:22px;
  bottom:24px;
  width:58px;
  height:58px;
  border-radius:50%;
  display:flex;
  align-items:center;
  justify-content:center;
  color:#04101a;
  font-size:2rem;
  font-weight:900;
  background:var(--gradient-primary);
  box-shadow:0 16px 36px rgba(52,211,153,.24);
}
.sexy-overview {
  border:1px solid var(--border);
  border-radius:24px;
  background:var(--card2);
  backdrop-filter: blur(20px);
  box-shadow:0 28px 70px rgba(0,0,0,.4);
  padding:1.25rem;
}
.sexy-overview h3 {
  margin:.1rem 0 .2rem;
  color:var(--text);
  font-family:var(--font-display);
  letter-spacing:-.03em;
  font-size:1.2rem;
}
.overview-flex {
  display:flex;
  gap:1rem;
  align-items:center;
  margin-top:1.15rem;
}
.ring {
  --pct: 0;
  width:112px;
  height:112px;
  border-radius:50%;
  background:
    conic-gradient(var(--blue) calc(var(--pct)*1%), rgba(129,140,248,.95) calc(var(--pct)*1%), rgba(19,25,40,.9) 0);
  display:flex;
  align-items:center;
  justify-content:center;
  box-shadow:0 0 36px rgba(34,211,238,.16);
  flex:0 0 auto;
}
.ring-inner {
  width:78px;
  height:78px;
  border-radius:50%;
  background:#05070d;
  display:flex;
  align-items:center;
  justify-content:center;
  color:var(--text);
  font-family:var(--font-mono);
  font-weight:700;
  font-size:1.45rem;
}
.sexy-metric-grid {
  display:grid;
  grid-template-columns: repeat(4, minmax(0,1fr));
  gap:1rem;
  margin:1rem 0;
}
@media (max-width:1100px){ .sexy-metric-grid{grid-template-columns:repeat(2,minmax(0,1fr));} }
@media (max-width:640px){ .sexy-metric-grid{grid-template-columns:1fr;} }
.sexy-metric {
  border:1px solid var(--border);
  border-radius:20px;
  padding:1.12rem;
  background:var(--card);
  backdrop-filter: blur(20px);
  box-shadow:0 22px 55px rgba(0,0,0,.4);
  min-height:132px;
}
.sexy-metric-top {
  display:flex;
  justify-content:space-between;
  align-items:flex-start;
  gap:.7rem;
}
.metric-icon {
  width:48px;
  height:48px;
  border-radius:16px;
  display:flex;
  align-items:center;
  justify-content:center;
  font-size:1.35rem;
  box-shadow:0 16px 36px rgba(0,0,0,.3);
}
.icon-green{background:linear-gradient(135deg,rgba(52,211,153,.85),rgba(16,185,129,.35));}
.icon-purple{background:linear-gradient(135deg,rgba(167,139,250,.88),rgba(79,70,229,.42));}
.icon-blue{background:linear-gradient(135deg,rgba(34,211,238,.88),rgba(56,189,248,.38));}
.icon-gold{background:linear-gradient(135deg,rgba(251,191,36,.92),rgba(217,119,6,.38));}
.sexy-metric .label {
  margin-top:.8rem;
  color:var(--muted);
  font-size:.74rem;
  text-transform:uppercase;
  letter-spacing:.09em;
  font-weight:700;
}
.sexy-metric .value {
  margin-top:.20rem;
  color:var(--text);
  font-family:var(--font-mono);
  font-size:1.55rem;
  font-weight:700;
  letter-spacing:-.03em;
}
.sexy-metric .hint {
  color:var(--muted);
  font-size:.80rem;
  margin-top:.18rem;
}
.trend {
  color:var(--green);
  font-weight:700;
  font-size:.82rem;
}
.dashboard-grid {
  display:grid;
  grid-template-columns:1fr 1fr .86fr;
  gap:1rem;
  margin-top:1rem;
}
@media (max-width:1200px){ .dashboard-grid{grid-template-columns:1fr;} }
.dash-panel {
  border:1px solid var(--border);
  border-radius:20px;
  padding:1.2rem;
  background:var(--card2);
  backdrop-filter: blur(20px);
  box-shadow:0 22px 55px rgba(0,0,0,.35);
  min-height:255px;
}
.dash-panel h3 {
  color:var(--text);
  font-family:var(--font-display);
  margin:0 0 1rem;
  font-size:1.13rem;
  letter-spacing:-.025em;
}
.donut-wrap {
  display:flex;
  align-items:center;
  gap:1.3rem;
}
.donut {
  width:165px;
  height:165px;
  border-radius:50%;
  background:conic-gradient(#818cf8 0 70%, var(--blue) 70% 88%, var(--green) 88% 100%);
  display:flex;
  align-items:center;
  justify-content:center;
  box-shadow:0 0 44px rgba(129,140,248,.24);
}
.donut-inner {
  width:104px;
  height:104px;
  border-radius:50%;
  background:#05070d;
  display:flex;
  align-items:center;
  justify-content:center;
  flex-direction:column;
  color:var(--text);
  font-family:var(--font-mono);
  font-weight:700;
}
.legend-row {
  display:flex;
  justify-content:space-between;
  gap:1rem;
  color:#c4cde0;
  font-size:.9rem;
  margin:.5rem 0;
}
.legend-dot {
  display:inline-block;
  width:10px;
  height:10px;
  border-radius:3px;
  margin-right:.45rem;
}
.dot1{background:#818cf8;} .dot2{background:var(--blue);} .dot3{background:var(--green);} .dot4{background:var(--yellow);}
.line-chart {
  height:178px;
  border-radius:18px;
  background:
    linear-gradient(180deg, rgba(34,211,238,.12), transparent),
    repeating-linear-gradient(to top, rgba(255,255,255,.08) 0 1px, transparent 1px 42px);
  position:relative;
  overflow:hidden;
}
.line-chart svg {
  width:100%;
  height:100%;
  position:absolute;
  inset:0;
}
.quick-action {
  border:1px solid var(--border);
  border-radius:14px;
  padding:.82rem;
  background:rgba(19,25,40,.5);
  margin:.65rem 0;
  display:flex;
  justify-content:space-between;
  align-items:center;
  color:#e5e7eb;
  font-weight:700;
}
.quick-action small {
  color:var(--muted);
  display:block;
  font-weight:500;
  margin-top:.12rem;
}
.insights-band {
  margin-top:1rem;
  border:1px solid var(--border);
  border-radius:24px;
  padding:1.12rem;
  background:
    radial-gradient(circle at 4% 60%, rgba(129,140,248,.24), transparent 22%),
    var(--card2);
  backdrop-filter: blur(20px);
  box-shadow:0 24px 60px rgba(0,0,0,.4);
}
.insight-grid {
  display:grid;
  grid-template-columns:repeat(4,minmax(0,1fr));
  gap:.85rem;
}
@media (max-width:1100px){ .insight-grid{grid-template-columns:1fr 1fr;} }
@media (max-width:640px){ .insight-grid{grid-template-columns:1fr;} }
.insight-card {
  border:1px solid var(--border);
  border-radius:16px;
  padding:.95rem;
  background:rgba(19,25,40,.5);
}
.insight-card h4 { color:var(--text); margin:.1rem 0 .35rem; font-size:.95rem; }
.insight-card p { color:#c4cde0; margin:0; font-size:.86rem; line-height:1.5; }

/* Annual cash-flow chart (Report page) */
.tm-cashflow-grid {
  display:grid;
  grid-template-columns:repeat(12, minmax(0,1fr));
  align-items:end;
  gap:.5rem;
  height:190px;
  margin:1rem 0 .5rem;
  padding:0 .25rem;
}
.tm-cashflow-col { display:flex; flex-direction:column; align-items:center; justify-content:flex-end; height:100%; gap:.35rem; }
.tm-cashflow-amount { font-family:var(--font-mono); font-size:.68rem; color:var(--text); font-weight:700; white-space:nowrap; }
.tm-cashflow-bar { width:100%; border-radius:6px 6px 2px 2px; background:rgba(34,211,238,.38); min-height:8px; }
.tm-cashflow-bar.bonus { background:var(--gradient-primary); box-shadow:0 0 18px rgba(167,139,250,.55); }
.tm-cashflow-label { font-size:.68rem; color:var(--muted); font-weight:700; letter-spacing:.03em; }


</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# =========================
# CONFIG / RULES LOADING
# =========================
DEFAULT_RULES = {
    "version": "fallback",
    "salary_tax_brackets": [
        {"up_to": 10000, "rate": 0.09},
        {"up_to": 20000, "rate": 0.22},
        {"up_to": 30000, "rate": 0.28},
        {"up_to": 40000, "rate": 0.36},
        {"up_to": None, "rate": 0.44}
    ],
    "salary_tax_reduction": {
        "base_by_dependents": {"0": 777, "1": 900, "2": 1120, "3": 1340, "4": 1580},
        "extra_per_child_after_4": 240,
        "phaseout_start": 12000,
        "phaseout_per_1000": 20
    },
    "rental_taxable_factor": 0.95,
    "rental_tax_brackets": [
        {"up_to": 12000, "rate": 0.15},
        {"up_to": 35000, "rate": 0.35},
        {"up_to": None, "rate": 0.45}
    ],
    "capital_tax_rates": {"interest": 0.15, "dividend": 0.05, "royalty": 0.20, "capital_gain": 0.15},
    "electronic_receipts": {"required_rate": 0.30, "required_cap": 20000, "penalty_rate": 0.22},
    "payroll_defaults": {"employee_contribution_rate": 13.37, "payments_per_year": 14}
}

def load_rules():
    if RULES_PATH.exists():
        try:
            return json.loads(RULES_PATH.read_text(encoding="utf-8"))
        except Exception:
            return DEFAULT_RULES
    return DEFAULT_RULES

RULES = load_rules()

PROPERTY_CODES = {
    "10": "Εκμίσθωση κατοικιών",
    "15": "Εκμίσθωση καταστημάτων",
    "16": "Εκμίσθωση γραφείων",
    "17": "Εκμίσθωση αποθηκών",
    "39": "ΚΕΝΟ",
    "60": "Βραχυχρόνια εκμίσθωση",
    "61": "Βραχυχρόνια υπεκμίσθωση",
    "64": "Ειδική περίπτωση: κατοικία που ήταν κενή",
    "65": "Ειδική περίπτωση: πρώην βραχυχρόνια",
    "66": "Ειδική περίπτωση: εξάμηνη+ μίσθωση κενής κατοικίας",
    "67": "Ειδική περίπτωση: εξάμηνη+ μίσθωση πρώην βραχυχρόνιας"
}

CAPITAL_TYPES = {
    "Τόκοι ημεδαπής": ("667", "675", "interest", "Low"),
    "Τόκοι αλλοδαπής": ("669", "683", "interest", "Medium"),
    "Μερίσματα ημεδαπής": ("291", "293", "dividend", "Medium"),
    "Μερίσματα αλλοδαπής": ("295", "683", "dividend", "High"),
    "Δικαιώματα ημεδαπής": ("671", "679", "royalty", "Medium"),
    "Δικαιώματα αλλοδαπής": ("673", "683", "royalty", "High"),
    "Υπεραξία τίτλων": ("829/865", "needs review", "capital_gain", "High"),
    "Λοιπό / αδιευκρίνιστο": ("needs review", "needs review", "unknown", "High")
}

CODEBOOK = [
    ("301", "Μισθοί, ημερομίσθια κ.λπ.", "Πίνακας 4Α", "Low", "Βεβαίωση αποδοχών"),
    ("303", "Κύριες συντάξεις", "Πίνακας 4Α", "Low", "Βεβαίωση σύνταξης"),
    ("315", "Παρακρατηθείς φόρος μισθών/συντάξεων", "Πίνακας 4Α", "Low", "Βεβαίωση αποδοχών"),
    ("049", "Δαπάνες με ηλεκτρονικά μέσα πληρωμής", "Πίνακας 7", "Medium", "Προσυμπληρωμένα/τράπεζες"),
    ("103", "Ακαθάριστα μισθώματα κατοικιών", "Πίνακας 4Δ2", "Medium", "Ε2/μισθωτήρια"),
    ("667", "Τόκοι ημεδαπής", "Πίνακας 4Δ1", "Low", "Τράπεζα"),
    ("669", "Τόκοι αλλοδαπής", "Πίνακας 4Δ1", "Medium", "Statement εξωτερικού"),
    ("675", "Φόρος τόκων ημεδαπής", "Πίνακας 4Δ1", "Low", "Τράπεζα"),
    ("683", "Φόρος αλλοδαπής", "Πίνακας 4Δ1", "High", "Foreign tax statement"),
    ("291", "Μερίσματα ημεδαπής", "Πίνακας 4Δ1", "Medium", "Βεβαίωση/statement"),
    ("295", "Μερίσματα αλλοδαπής", "Πίνακας 4Δ1", "High", "Broker/tax statement"),
    ("627", "Δαπάνες αναβάθμισης/ανακαίνισης κτιρίων", "Πίνακας 7", "High", "Τιμολόγια + ηλεκτρονική πληρωμή"),
    ("781", "Ποσά που δεν θεωρούνται εισόδημα", "Πίνακας 6", "High", "Τεκμηρίωση προέλευσης"),
    ("787", "Ανάλωση κεφαλαίου προηγούμενων ετών", "Πίνακας 6", "High", "Ανάλυση κεφαλαίου")
]

DEFAULT_CASE = {
    "case_name": "tax_case_2025",
    "tax_year": 2025,
    "profile": {"type": "Μισθωτός", "dependents": 0, "spouse": False, "foreign_income_or_assets": False, "tax_resident_abroad": False, "electronic_expenses_exempt": False},
    "salary_entries": [],
    "property_entries": [],
    "capital_entries": [],
    "deduction_entries": [],
    "manual_codes": [],
    "benefits": {"pay_type": "Μηνιαίος μισθός", "monthly_salary": 1500.0, "daily_wage": 0.0, "start_date": "2025-01-01", "end_date": "2025-12-31", "include_leave_coeff": True},
    "payroll": {"direction": "Μικτά → Καθαρά", "gross_monthly": 1500.0, "target_net": 1100.0, "payments": 14, "employee_contribution_rate": 13.37},
    "vault": [],
    "updated": ""
}

# =========================
# HELPERS
# =========================
def clone(x): return json.loads(json.dumps(x))

def safe_name(name):
    return "".join(c for c in str(name) if c.isalnum() or c in "_- ").strip().replace(" ", "_") or "case"

def safe_upload_name(name):
    p = Path(str(name)).name
    stem = safe_name(Path(p).stem)
    suffix = "".join(c for c in Path(p).suffix if c.isalnum() or c == ".")[:10]
    return f"{stem}{suffix}" or "file"

def case_path(name): return DATA / f"{safe_name(name)}.json"

def save_case(case):
    case["updated"] = datetime.now().isoformat(timespec="seconds")
    case_path(case["case_name"]).write_text(json.dumps(case, ensure_ascii=False, indent=2), encoding="utf-8")

def load_case(name):
    p = case_path(name)
    if not p.exists():
        c = clone(DEFAULT_CASE); c["case_name"] = name; return c
    raw = json.loads(p.read_text(encoding="utf-8"))
    c = clone(DEFAULT_CASE)
    for k,v in raw.items():
        if isinstance(v, dict) and isinstance(c.get(k), dict):
            c[k].update(v)
        else:
            c[k] = v
    return c

def eur(x):
    try: return float(x or 0)
    except Exception: return 0.0

def parse_date(x, fallback):
    try:
        if isinstance(x, date): return x
        return datetime.fromisoformat(str(x)).date()
    except Exception: return fallback

def bracket_tax(amount, brackets):
    rem, last, tax = eur(amount), 0, 0
    for b in brackets:
        limit = b.get("up_to")
        rate = eur(b.get("rate"))
        part = rem if limit is None else max(0, min(rem, eur(limit)-last))
        tax += part * rate
        rem -= part
        if limit is not None: last = eur(limit)
        if rem <= 0: break
    return round(tax, 2)

def salary_tax_before_reduction(income):
    return bracket_tax(income, RULES["salary_tax_brackets"])

def salary_reduction(income, dependents):
    cfg = RULES["salary_tax_reduction"]
    base_map = cfg.get("base_by_dependents", {})
    dep = int(dependents or 0)
    if str(dep) in base_map:
        base = eur(base_map[str(dep)])
    else:
        base = eur(base_map.get("4", 1580)) + max(0, dep-4) * eur(cfg.get("extra_per_child_after_4", 240))
    start = eur(cfg.get("phaseout_start", 12000))
    per_1000 = eur(cfg.get("phaseout_per_1000", 20))
    if income > start:
        base = max(0, base - math.floor((income-start)/1000)*per_1000)
    return round(base, 2)

def annual_salary_tax(income, dependents=0):
    return max(0, round(salary_tax_before_reduction(income) - salary_reduction(income, dependents), 2))

def payroll_from_gross(gross_monthly, payments, employee_rate, dependents=0):
    annual_gross = eur(gross_monthly) * int(payments)
    annual_contrib = annual_gross * eur(employee_rate) / 100
    taxable = annual_gross - annual_contrib
    annual_tax = annual_salary_tax(taxable, dependents)
    monthly_contrib = annual_contrib / int(payments) if payments else 0
    monthly_tax = annual_tax / int(payments) if payments else 0
    net = eur(gross_monthly) - monthly_contrib - monthly_tax
    return {"gross_monthly": round(eur(gross_monthly),2), "annual_gross": round(annual_gross,2), "annual_contrib": round(annual_contrib,2), "taxable": round(taxable,2), "annual_tax": round(annual_tax,2), "monthly_contrib": round(monthly_contrib,2), "monthly_tax": round(monthly_tax,2), "monthly_net": round(net,2)}

def gross_from_target_net(target, payments, employee_rate, dependents=0):
    lo, hi = 0, max(1200, eur(target)*2.8+500)
    for _ in range(70):
        mid = (lo+hi)/2
        net = payroll_from_gross(mid, payments, employee_rate, dependents)["monthly_net"]
        if net < target: lo = mid
        else: hi = mid
    r = payroll_from_gross(hi, payments, employee_rate, dependents)
    r["gross_monthly"] = round(hi, 2)
    return r

def expected_withholding_for_taxable(taxable, dependents, payments=14):
    annual = annual_salary_tax(eur(taxable), int(dependents or 0))
    return {"annual_expected_tax": annual, "per_payment": round(annual / int(payments or 14), 2)}

def days_between(a,b):
    if b < a: return 0
    return (b-a).days+1

def overlap_days(start,end,a,b):
    return max(0, days_between(max(start,a), min(end,b)))

def benefit_calc(b, year):
    start=parse_date(b.get("start_date"), date(year,1,1))
    end=parse_date(b.get("end_date"), date(year,12,31))
    coeff=1.041666 if b.get("include_leave_coeff", True) else 1.0
    monthly=eur(b.get("monthly_salary"))
    daily=eur(b.get("daily_wage"))
    pay_type=b.get("pay_type","Μηνιαίος μισθός")
    easter_days=overlap_days(start,end,date(year,1,1),date(year,4,30))
    xmas_days=overlap_days(start,end,date(year,5,1),date(year,12,31))
    total_days=overlap_days(start,end,date(year,1,1),date(year,12,31))
    easter_period=days_between(date(year,1,1),date(year,4,30))
    xmas_period=days_between(date(year,5,1),date(year,12,31))
    if pay_type=="Ημερομίσθιο":
        easter=15*daily if easter_days>=easter_period else daily*(easter_days/8)
        christmas=25*daily if xmas_days>=xmas_period else 2*daily*(xmas_days/19)
        christmas=min(christmas,25*daily)
        leave=min(13*daily,13*daily*total_days/365)
    else:
        easter=monthly/2 if easter_days>=easter_period else monthly/30*(easter_days/8)
        christmas=monthly if xmas_days>=xmas_period else (2/25)*monthly*(xmas_days/19)
        christmas=min(christmas,monthly)
        leave=min(monthly/2,monthly/2*total_days/365)
    return {"easter": round(easter*coeff,2), "christmas": round(christmas*coeff,2), "leave": round(leave,2), "total": round(easter*coeff+christmas*coeff+leave,2), "easter_days": easter_days, "christmas_days": xmas_days, "total_days": total_days}

def rental_gross(row):
    if row.get("code")=="39": return 0.0
    return round(eur(row.get("months"))*eur(row.get("monthly_rent"))*eur(row.get("ownership_pct",100))/100, 2)

def rental_tax(gross):
    return bracket_tax(eur(gross)*eur(RULES.get("rental_taxable_factor",0.95)), RULES["rental_tax_brackets"])

def receipt_calc(base_income, receipts, exempt=False):
    cfg=RULES["electronic_receipts"]
    if exempt: return {"required":0,"shortfall":0,"penalty":0}
    required=min(eur(base_income)*eur(cfg["required_rate"]), eur(cfg["required_cap"]))
    shortfall=max(0, required-eur(receipts))
    return {"required":round(required,2), "shortfall":round(shortfall,2), "penalty":round(shortfall*eur(cfg["penalty_rate"]),2)}

def capital_tax(row):
    cfg=CAPITAL_TYPES.get(row.get("type"),CAPITAL_TYPES["Λοιπό / αδιευκρίνιστο"])
    rate=eur(RULES["capital_tax_rates"].get(cfg[2],0))
    return round(eur(row.get("gross"))*rate,2)

def estimate_tax(case):
    sal=sum(eur(x.get("taxable")) for x in case["salary_entries"])
    withheld=sum(eur(x.get("withheld")) for x in case["salary_entries"])
    dep=case["profile"].get("dependents",0)
    sal_tax=annual_salary_tax(sal, dep)
    rent=sum(rental_gross(x) for x in case["property_entries"])
    renttax=rental_tax(rent)
    captax=sum(capital_tax(x) for x in case["capital_entries"])
    capwith=sum(eur(x.get("tax")) for x in case["capital_entries"])
    receipts=sum(eur(x.get("amount")) for x in case["deduction_entries"] if x.get("type")=="Ηλεκτρονικές δαπάνες")
    rec=receipt_calc(sal+rent, receipts, case["profile"].get("electronic_expenses_exempt",False))
    total=sal_tax+renttax+captax+rec["penalty"]
    withhold=withheld+capwith
    return {"salary_income":round(sal,2), "salary_tax_before_reduction":salary_tax_before_reduction(sal), "salary_reduction":salary_reduction(sal, dep), "salary_tax":round(sal_tax,2), "rental_gross":round(rent,2), "rental_tax":round(renttax,2), "capital_tax":round(captax,2), "receipt_required":rec["required"], "receipt_shortfall":rec["shortfall"], "receipt_penalty":rec["penalty"], "total_tax":round(total,2), "withheld":round(withhold,2), "payable":round(total-withhold,2)}

def ledger(case):
    rows=[]
    labels={c:d for c,d,_,_,_ in CODEBOOK}
    for e in case["salary_entries"]:
        code="303" if e.get("kind")=="Σύνταξη" else "301"
        rows.append({"Κωδικός":code,"Ποσό":round(eur(e.get("taxable")),2),"Περιγραφή":labels.get(code,""),"Πηγή":e.get("source",""),"Risk":"Low"})
        if eur(e.get("withheld")):
            rows.append({"Κωδικός":"315","Ποσό":round(eur(e.get("withheld")),2),"Περιγραφή":labels["315"],"Πηγή":e.get("source",""),"Risk":"Low"})
    rent=sum(rental_gross(x) for x in case["property_entries"] if x.get("code")=="10")
    if rent: rows.append({"Κωδικός":"103","Ποσό":round(rent,2),"Περιγραφή":labels["103"],"Πηγή":"Ε2","Risk":"Medium"})
    for e in case["capital_entries"]:
        cfg=CAPITAL_TYPES.get(e.get("type"),CAPITAL_TYPES["Λοιπό / αδιευκρίνιστο"])
        if eur(e.get("gross")):
            rows.append({"Κωδικός":cfg[0],"Ποσό":round(eur(e.get("gross")),2),"Περιγραφή":e.get("type"),"Πηγή":e.get("source",""),"Risk":cfg[3]})
        if eur(e.get("tax")):
            rows.append({"Κωδικός":cfg[1],"Ποσό":round(eur(e.get("tax")),2),"Περιγραφή":"Παρακρατηθείς/καταβληθείς φόρος","Πηγή":e.get("source",""),"Risk":cfg[3]})
    for e in case["deduction_entries"]:
        if e.get("type")=="Ηλεκτρονικές δαπάνες":
            rows.append({"Κωδικός":"049","Ποσό":round(eur(e.get("amount")),2),"Περιγραφή":labels["049"],"Πηγή":e.get("source",""),"Risk":"Medium"})
        elif e.get("type")=="Αναβάθμιση/ανακαίνιση":
            rows.append({"Κωδικός":"627","Ποσό":round(eur(e.get("amount")),2),"Περιγραφή":labels["627"],"Πηγή":e.get("source",""),"Risk":"High"})
    for e in case["manual_codes"]:
        rows.append({"Κωδικός":e.get("code",""),"Ποσό":round(eur(e.get("amount")),2),"Περιγραφή":e.get("description","Manual"),"Πηγή":e.get("source","Manual"),"Risk":e.get("risk","Medium")})
    return rows

def advisor(case):
    est=estimate_tax(case)
    out=[]
    expected=expected_withholding_for_taxable(est["salary_income"],case["profile"].get("dependents",0),14)["annual_expected_tax"]
    if not case["salary_entries"]:
        out.append(("High","Δεν υπάρχει εγγραφή μισθού/σύνταξης. Για μισθωτό/συνταξιούχο αυτό είναι βασικό."))
    if est["salary_income"] and est["withheld"] == 0:
        out.append(("Medium",f"Ο αναμενόμενος ετήσιος φόρος για το φορολογητέο εισόδημα είναι περίπου {expected:.2f} €. Μπορείς να τον εφαρμόσεις από το questionnaire ή να βάλεις τον πραγματικό από τη βεβαίωση."))
    if est["salary_income"] and est["withheld"] and abs(est["withheld"]-expected)>150:
        out.append(("Medium",f"Ο παρακρατηθείς φόρος ({est['withheld']:.2f} €) αποκλίνει από τον αναμενόμενο ({expected:.2f} €). Έλεγξε βεβαίωση/πολλαπλούς εργοδότες/αναδρομικά."))
    if est["receipt_shortfall"] > 0:
        out.append(("Medium",f"Πιθανό έλλειμμα ηλεκτρονικών δαπανών {est['receipt_shortfall']:.2f} €. Εκτιμώμενη επιβάρυνση {est['receipt_penalty']:.2f} €."))
    if case["profile"].get("foreign_income_or_assets"):
        out.append(("Medium","Έχεις δηλώσει εισόδημα/περιουσία αλλοδαπής. Θέλει έλεγχο μικτών ποσών, φόρων αλλοδαπής και σωστών κωδικών."))
    if case["profile"].get("tax_resident_abroad"):
        out.append(("High","Φορολογική κατοικία αλλοδαπής: high-risk, εκτός απλού workflow."))
    for i,e in enumerate(case["property_entries"],1):
        if e.get("code")=="39" and eur(e.get("monthly_rent"))>0:
            out.append(("High",f"Ε2 #{i}: ΚΕΝΟ με μίσθωμα > 0. Ασυνεπές."))
        if e.get("code")=="10" and not e.get("lease_no"):
            out.append(("High",f"Ε2 #{i}: εκμίσθωση κατοικίας χωρίς αριθμό μίσθωσης."))
        if e.get("code") in ["64","65","66","67"]:
            out.append(("High",f"Ε2 #{i}: ειδικός κωδικός {e.get('code')} που θέλει αυστηρή τεκμηρίωση."))
    if not out:
        out.append(("Low","Δεν εντοπίστηκε εμφανής ασυνέπεια στα καταχωρισμένα δεδομένα."))
    return out

def annual_cash_flow(case, year):
    b = case["benefits"]
    p = case["payroll"]
    if p["direction"] == "Μικτά → Καθαρά":
        payroll = payroll_from_gross(p["gross_monthly"], p["payments"], p["employee_contribution_rate"], case["profile"].get("dependents", 0))
    else:
        payroll = gross_from_target_net(p["target_net"], p["payments"], p["employee_contribution_rate"], case["profile"].get("dependents", 0))
    baseline = payroll["monthly_net"]
    benefits = benefit_calc(b, year)
    month_labels = ["ΙΑΝ","ΦΕΒ","ΜΑΡ","ΑΠΡ","ΜΑΪ","ΙΟΥΝ","ΙΟΥΛ","ΑΥΓ","ΣΕΠ","ΟΚΤ","ΝΟΕ","ΔΕΚ"]
    bonus_by_month = {3: benefits["easter"], 5: benefits["leave"], 11: benefits["christmas"]}  # Apr / Jun / Dec, 0-indexed
    values = [baseline + bonus_by_month.get(i, 0) for i in range(12)]
    return {"labels": month_labels, "values": values, "bonus_months": set(bonus_by_month), "total": sum(values)}

# OCR functions simplified but complete
def extract_file_text(path, use_ocr=False):
    suffix=path.suffix.lower()
    meta={"method":"none","error":"","ocr_used":False,"chars":0}
    text=""
    if suffix==".pdf":
        try:
            import pypdf
            reader=pypdf.PdfReader(str(path))
            meta["pages"]=len(reader.pages)
            for page in reader.pages[:40]:
                text += "\n" + (page.extract_text() or "")
            meta["method"]="pypdf text extraction"
        except Exception as e:
            meta["error"] += f"pypdf failed: {e}; "
        if use_ocr and len(text.strip())<350:
            try:
                import fitz, pytesseract
                from PIL import Image
                doc=fitz.open(str(path))
                ocr=[]
                for i,page in enumerate(doc[:10]):
                    pix=page.get_pixmap(dpi=220)
                    img_path=path.with_suffix(f".page{i}.png")
                    pix.save(str(img_path))
                    img=Image.open(img_path)
                    ocr.append(pytesseract.image_to_string(img, lang="ell+eng"))
                text += "\n".join(ocr)
                meta["method"]="OCR via Tesseract"
                meta["ocr_used"]=True
            except Exception as e:
                meta["error"] += f"OCR failed: {e}; "
    elif suffix in [".png",".jpg",".jpeg"]:
        if use_ocr:
            try:
                import pytesseract
                from PIL import Image
                text=pytesseract.image_to_string(Image.open(path),lang="ell+eng")
                meta["method"]="image OCR via Tesseract"; meta["ocr_used"]=True
            except Exception as e:
                meta["error"] += f"image OCR failed: {e}; "
        else:
            meta["error"] += "image uploaded but OCR not enabled; "
    else:
        try:
            text=path.read_text(encoding="utf-8",errors="ignore")
            meta["method"]="plain text read"
        except Exception as e:
            meta["error"] += f"text read failed: {e}; "
    meta["chars"]=len(text)
    return text,meta

def classify_doc(text,filename=""):
    t=(text or "").upper(); fn=filename.upper()
    scores={
        "Ε1 δήλωση": sum(x in t for x in ["ΔΗΛΩΣΗ ΦΟΡΟΛΟΓΙΑΣ ΕΙΣΟΔΗΜΑΤΟΣ","ΠΙΝΑΚΑΣ 4","Ε1"]) + ("E1" in fn),
        "Ε2 μισθώματα": sum(x in t for x in ["ΑΝΑΛΥΤΙΚΗ ΚΑΤΑΣΤΑΣΗ ΜΙΣΘΩΜΑΤΩΝ","Ε2","ΕΙΔΟΣ ΜΙΣΘΩΣΗΣ"]) + ("E2" in fn),
        "Εκκαθαριστικό": sum(x in t for x in ["ΕΚΚΑΘΑΡΙΣΗ ΦΟΡΟΥ","ΠΟΣΟ ΟΦΕΙΛΗΣ","ΤΑΥΤΟΤΗΤΑ ΟΦΕΙΛΗΣ","ΠΡΑΞΗ ΔΙΟΙΚΗΤΙΚΟΥ"]),
        "Μισθωτήριο / συμφωνητικό": sum(x in t for x in ["ΜΙΣΘΩΤΗΡΙΟ","ΕΚΜΙΣΘΩΤΗΣ","ΜΙΣΘΩΤΗΣ","ΜΙΣΘΩΜΑ","ΕΓΓΥΗΣΗ","ΣΥΜΦΩΝΗΤΙΚΟ"]) + ("SIMV" in fn or "ΣΥΜΒ" in fn),
        "Βεβαίωση αποδοχών": sum(x in t for x in ["ΒΕΒΑΙΩΣΗ ΑΠΟΔΟΧΩΝ","ΑΠΟΔΟΧΕΣ","ΠΑΡΑΚΡΑΤΗΘΕΙΣ ΦΟΡΟΣ","ΕΡΓΟΔΟΤΗΣ"]),
        "Statement": sum(x in t for x in ["INTEREST","DIVIDEND","STATEMENT","ΤΟΚΟΙ","ΜΕΡΙΣΜΑ","IBAN","BROKER"]),
    }
    best=max(scores,key=scores.get)
    return best if scores[best]>0 else "Άγνωστο έγγραφο"

def money_values(text):
    vals=[]
    for raw in re.findall(r"(?<!\d)(?:€\s*)?([0-9]{1,3}(?:[.\s][0-9]{3})*(?:,[0-9]{2})|[0-9]+(?:\.[0-9]{2}))(?:\s*€)?", text or ""):
        try:
            v=float(raw.replace(" ","").replace(".","").replace(",","."))
            if v>=0.01 and v not in vals: vals.append(round(v,2))
        except Exception: pass
    return vals[:40]

def dates_found(text):
    out=[]
    for x in re.findall(r"\b([0-3]?\d[\/\-.][01]?\d[\/\-.](?:20)?\d{2})\b", text or ""):
        if x not in out: out.append(x)
    return out[:30]

def afms_found(text):
    out=[]
    for x in re.findall(r"\b\d{9}\b", text or ""):
        if x not in out: out.append(x)
    return out[:25]

def extract_known_codes(text):
    labels={c:d for c,d,_,_,_ in CODEBOOK}
    suggestions=[]
    for code,raw in re.findall(r"\b(\d{3})\s*[:：]?\s*([0-9]{1,3}(?:[.\s][0-9]{3})*(?:,[0-9]{2})|[0-9]+(?:\.[0-9]{2})?)", text or ""):
        if code in labels:
            try:
                val=float(raw.replace(" ","").replace(".","").replace(",","."))
                suggestions.append({"action":"manual_code","code":code,"amount":round(val,2),"description":labels[code],"confidence":"medium","why":"Βρέθηκε pattern κωδικού με ποσό."})
            except Exception: pass
    return suggestions[:50]

def analyze_document(text,meta,filename):
    doc_type=classify_doc(text,filename)
    suggestions=extract_known_codes(text)
    if "Μισθωτήριο" in doc_type:
        amounts=money_values(text)
        dates=dates_found(text)
        afms=afms_found(text)
        rent_candidates=[v for v in amounts if 20<=v<=10000]
        if rent_candidates:
            suggestions.append({"action":"property_entry","property":"Ακίνητο από μισθωτήριο","code":"10","months":12,"monthly_rent":rent_candidates[0],"ownership_pct":100,"lease_no":"","comment":f"Πρόταση από OCR. AFM: {', '.join(afms[:3])}. Dates: {', '.join(dates[:3])}","confidence":"low","why":"Το έγγραφο μοιάζει με μισθωτήριο. Θέλει ανθρώπινο έλεγχο."})
    summary=f"Βρέθηκαν {len(suggestions)} πιθανές ενέργειες." if suggestions else ("Το αρχείο διαβάστηκε, αλλά δεν βρέθηκαν ασφαλείς φορολογικές εγγραφές." if meta.get("chars",0)>0 else "Δεν εξήχθη αναγνώσιμο κείμενο.")
    return {"doc_type":doc_type,"entities":{"afm_candidates":afms_found(text),"amount_candidates":money_values(text),"date_candidates":dates_found(text),"known_code_suggestions":extract_known_codes(text)},"suggestions":suggestions,"summary":summary}

def apply_suggestion(case,s):
    if s.get("action")=="manual_code":
        case["manual_codes"].append({"code":s.get("code",""),"amount":eur(s.get("amount")),"description":s.get("description","Imported"),"source":"Vault OCR","risk":"Medium"})
        return True
    if s.get("action")=="property_entry":
        case["property_entries"].append({"property":s.get("property","Ακίνητο"),"code":s.get("code","10"),"months":eur(s.get("months",12)),"monthly_rent":eur(s.get("monthly_rent")),"ownership_pct":eur(s.get("ownership_pct",100)),"lease_no":s.get("lease_no",""),"comment":s.get("comment","Imported from Vault")})
        return True
    return False

def demo_case():
    c=clone(DEFAULT_CASE)
    c["case_name"]=""
    c["salary_entries"].append({"kind":"Μισθός","source":"Demo employer","taxable":23000.00,"withheld":expected_withholding_for_taxable(23000,0,14)["annual_expected_tax"]})
    c["deduction_entries"].append({"type":"Ηλεκτρονικές δαπάνες","amount":10000,"source":"Demo"})
    return c

# =========================
# QUESTIONNAIRE STATE
# =========================
def init_questionnaire():
    if "q_step" not in st.session_state: st.session_state.q_step=0
    if "q" not in st.session_state:
        st.session_state.q={
            "profile_type":"Μισθωτός",
            "dependents":0,
            "spouse":False,
            "foreign":False,
            "tax_abroad":False,
            "e_receipts_exempt":False,
            "has_salary":True,
            "salary_kind":"Μισθός",
            "salary_source":"",
            "salary_taxable":0.0,
            "payments":14,
            "withholding_mode":"Χρήση υπολογισμένου φόρου",
            "actual_withheld":0.0,
            "has_property":False,
            "property_desc":"",
            "property_code":"10",
            "property_months":12.0,
            "property_rent":0.0,
            "property_pct":100.0,
            "lease_no":"",
            "has_capital":False,
            "capital_source":"",
            "capital_type":"Τόκοι ημεδαπής",
            "capital_gross":0.0,
            "capital_tax":0.0,
            "has_receipts":True,
            "receipt_amount":0.0
        }

def qnav(max_step=5):
    c1,c2,c3=st.columns([1,1,4])
    if c1.button("← Πίσω", disabled=st.session_state.q_step<=0):
        st.session_state.q_step=max(0,st.session_state.q_step-1); st.rerun()
    if c2.button("Επόμενο →", disabled=st.session_state.q_step>=max_step):
        st.session_state.q_step=min(max_step,st.session_state.q_step+1); st.rerun()

def build_entries_from_q(q):
    salary=[]
    if q["has_salary"]:
        est=expected_withholding_for_taxable(q["salary_taxable"], q["dependents"], q["payments"])
        withheld=est["annual_expected_tax"] if q["withholding_mode"]=="Χρήση υπολογισμένου φόρου" else eur(q["actual_withheld"])
        salary.append({"kind":q["salary_kind"],"source":q["salary_source"],"taxable":eur(q["salary_taxable"]),"withheld":round(withheld,2),"expected_withheld":est["annual_expected_tax"],"payments":q["payments"]})
    prop=[]
    if q["has_property"]:
        prop.append({"property":q["property_desc"],"code":q["property_code"],"months":eur(q["property_months"]),"monthly_rent":eur(q["property_rent"]),"ownership_pct":eur(q["property_pct"]),"lease_no":q["lease_no"],"comment":"Από questionnaire"})
    cap=[]
    if q["has_capital"]:
        cap.append({"source":q["capital_source"],"type":q["capital_type"],"gross":eur(q["capital_gross"]),"tax":eur(q["capital_tax"])})
    ded=[]
    if q["has_receipts"]:
        ded.append({"type":"Ηλεκτρονικές δαπάνες","amount":eur(q["receipt_amount"]),"source":"Questionnaire"})
    return salary,prop,cap,ded

# =========================
# SESSION/SIDEBAR
# =========================
def empty_case():
    c = clone(DEFAULT_CASE)
    c["case_name"] = "new_case"
    return c

if "case" not in st.session_state:
    st.session_state.case = empty_case()
case = st.session_state.case

init_questionnaire()

with st.sidebar:
    st.markdown("## 🧾 TaxMate GR")
    st.caption(f"v16 reset • Rules: {RULES.get('version','unknown')}")
    nav_options = ["🏠 Αρχική","🎁 Δώρα & Άδειες","💶 Μικτά ↔ Καθαρά","🧭 Φορολογικός Σύμβουλος","📥 Vault OCR","📘 Booklet Κωδικών","⚙️ Rules","📊 Report"]
    if "nav_page" not in st.session_state:
        st.session_state.nav_page = "🏠 Αρχική"
    page = st.radio(
        "Πλοήγηση",
        nav_options,
        index=nav_options.index(st.session_state.nav_page) if st.session_state.nav_page in nav_options else 0,
        label_visibility="collapsed",
        key="nav_page"
    )
    st.divider()
    case["case_name"]=st.text_input("Φάκελος",case.get("case_name","tax_case_2025"))
    case["tax_year"]=st.number_input("Έτος",2020,2035,int(case.get("tax_year",2025)))
    c1,c2=st.columns(2)
    if c1.button("Save",use_container_width=True): save_case(case); st.success("OK")
    if c2.button("Demo",use_container_width=True): st.session_state.case=demo_case(); st.rerun()
    saved=sorted([p.stem for p in DATA.glob("*.json")])
    if saved:
        selected=st.selectbox("Άνοιγμα",saved)
        if st.button("Open",use_container_width=True):
            st.session_state.case=load_case(selected); st.rerun()


def has_user_data(case):
    return any([
        case.get("salary_entries"),
        case.get("property_entries"),
        case.get("capital_entries"),
        case.get("deduction_entries"),
        case.get("manual_codes"),
        case.get("vault")
    ])

def friendly_money(v):
    return f"{eur(v):,.2f} €"

def report_status(case):
    findings = advisor(case)
    high = sum(1 for level, _ in findings if level == "High")
    medium = sum(1 for level, _ in findings if level == "Medium")
    if high:
        return "Χρειάζεται έλεγχο", "status-bad", f"Υπάρχουν {high} σοβαρά σημεία που πρέπει να δεις πριν προχωρήσεις."
    if medium:
        return "Σχεδόν εντάξει", "status-warn", f"Υπάρχουν {medium} σημεία προσοχής. Δεν είναι απαραίτητα λάθη, αλλά θέλουν έλεγχο."
    return "Καθαρή εικόνα", "status-ok", "Δεν εντοπίστηκε εμφανής ασυνέπεια στα στοιχεία που έχεις καταχωρίσει."


def dashboard_progress(case):
    checks = [
        bool(case.get("salary_entries")),
        bool(case.get("deduction_entries")),
        bool(case.get("property_entries")) or not case.get("profile", {}).get("has_property", False),
        bool(case.get("capital_entries")) or not case.get("profile", {}).get("foreign_income_or_assets", False),
        bool(case.get("manual_codes")) or bool(case.get("vault")) or True
    ]
    return int(sum(checks) / len(checks) * 100)

def income_breakdown(case):
    salary = sum(eur(x.get("taxable")) for x in case.get("salary_entries", []))
    rent = sum(rental_gross(x) for x in case.get("property_entries", []))
    capital = sum(eur(x.get("gross")) for x in case.get("capital_entries", []))
    other = sum(eur(x.get("amount")) for x in case.get("manual_codes", []))
    total = salary + rent + capital + other
    return {"salary": salary, "rent": rent, "capital": capital, "other": other, "total": total}

def go_to(page_name):
    st.session_state.nav_page = page_name
    st.rerun()

# =========================
# PAGES
# =========================
if page=="🏠 Αρχική":
    est = estimate_tax(case)
    br = income_breakdown(case)
    progress = dashboard_progress(case)
    result_label = "Πληρωτέο" if est["payable"] > 0 else ("Επιστροφή" if est["payable"] < 0 else "Ισορροπία")

    st.markdown(f"""
    <div class="tm-eyebrow">TAXMATE GR · {case.get('case_name','')}</div>
    """, unsafe_allow_html=True)
    hcol1, hcol2 = st.columns([2.2, 1])
    with hcol1:
        st.markdown('<h1 style="margin-top:.1rem;">Αρχική</h1>', unsafe_allow_html=True)
    with hcol2:
        bcol1, bcol2 = st.columns(2)
        if bcol1.button("Φόρτωσε demo", type="secondary", use_container_width=True):
            st.session_state.case = demo_case(); st.rerun()
        if bcol2.button("Ξεκίνα τον Σύμβουλο", type="primary", use_container_width=True):
            go_to("🧭 Φορολογικός Σύμβουλος")

    if not has_user_data(case):
        st.markdown("""
        <div class="empty-state">
          <h3>Καθαρή εκκίνηση.</h3>
          <p>Δεν υπάρχουν demo ποσά. Πήγαινε στον <b>Φορολογικό Σύμβουλο</b> για questionnaire ή πάτα <b>Φόρτωσε demo</b> παραπάνω.</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown(f"""
    <div class="tm-kpi-grid">
      <div class="tm-kpi-card">
        <div class="tm-icon-tile tm-icon-tile--emerald">💼</div>
        <div class="label">Συνολικά εισοδήματα</div>
        <div class="value">{br['total']:,.2f} €</div>
      </div>
      <div class="tm-kpi-card">
        <div class="tm-icon-tile tm-icon-tile--violet">🧮</div>
        <div class="label">Εκτιμώμενος φόρος</div>
        <div class="value">{est['total_tax']:,.2f} €</div>
      </div>
      <div class="tm-kpi-card">
        <div class="tm-icon-tile tm-icon-tile--cyan">🧾</div>
        <div class="label">Παρακρατήσεις</div>
        <div class="value">{est['withheld']:,.2f} €</div>
      </div>
      <div class="tm-kpi-card accent">
        <div class="tm-icon-tile tm-icon-tile--amber">🎯</div>
        <div class="label">Αποτέλεσμα · {result_label}</div>
        <div class="value">{est['payable']:,.2f} €</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    stages = [
        ("Μισθός / Σύνταξη", bool(case.get("salary_entries"))),
        ("Ακίνητα", bool(case.get("property_entries"))),
        ("Κεφάλαιο", bool(case.get("capital_entries"))),
        ("Ηλεκτρονικές δαπάνες", bool(case.get("deduction_entries"))),
        ("Έγγραφα (Vault)", bool(case.get("vault"))),
    ]
    stage_rows = "".join(
        f'<div class="tm-stage-row"><span>{label}</span><span class="{"tm-badge-done" if done else "tm-badge-pending"}">{"Έγινε" if done else "Εκκρεμεί"}</span></div>'
        for label, done in stages
    )
    mid1, mid2, mid3 = st.columns([1, 1, 1.1])
    with mid1:
        st.markdown(f"""
        <div class="tm-mid-panel">
          <h3>Πρόοδος φακέλου</h3>
          <div class="tm-ring-wrap">
            <div class="ring" style="--pct:{progress};"><div class="ring-inner">{progress}%</div></div>
          </div>
        </div>
        """, unsafe_allow_html=True)
    with mid2:
        st.markdown(f"""
        <div class="tm-mid-panel">
          <h3>Στάδια φακέλου</h3>
          {stage_rows}
        </div>
        """, unsafe_allow_html=True)
    with mid3:
        st.markdown('<div class="tm-mid-panel"><h3>Γρήγορη πλοήγηση</h3>', unsafe_allow_html=True)
        for icon, label, target in [
            ("💶", "Μικτά ↔ Καθαρά", "💶 Μικτά ↔ Καθαρά"),
            ("🎁", "Δώρα & Άδειες", "🎁 Δώρα & Άδειες"),
            ("🧭", "Φορολογικός Σύμβουλος", "🧭 Φορολογικός Σύμβουλος"),
            ("📥", "Vault OCR", "📥 Vault OCR"),
        ]:
            navcol1, navcol2 = st.columns([0.82, 0.18])
            navcol1.markdown(f'<div class="tm-quicknav-row">{icon} {label}</div>', unsafe_allow_html=True)
            if navcol2.button("→", key=f"qnav_{target}", use_container_width=True):
                go_to(target)
        st.markdown('</div>', unsafe_allow_html=True)

    total = br['total'] or 1
    seg_salary = br['salary']/total*100
    seg_rent = br['rent']/total*100
    seg_capital = br['capital']/total*100
    seg_other = br['other']/total*100
    top_findings = advisor(case)[:3]
    dot_color = {"High": "var(--red)", "Medium": "var(--yellow)", "Low": "var(--green)", "Info": "var(--blue)"}
    findings_rows = "".join(
        f'<div class="tm-checkpoint-row"><span class="tm-checkpoint-dot" style="background:{dot_color.get(lvl,"var(--blue)")};"></span><span>{msg}</span></div>'
        for lvl, msg in top_findings
    )
    bot1, bot2 = st.columns([1.3, 1])
    with bot1:
        st.markdown(f"""
        <div class="tm-mid-panel">
          <h3>Κατανομή εισοδήματος</h3>
          <div class="tm-income-bar">
            <span style="width:{seg_salary}%;background:var(--green);"></span>
            <span style="width:{seg_rent}%;background:var(--blue);"></span>
            <span style="width:{seg_capital}%;background:var(--yellow);"></span>
            <span style="width:{seg_other}%;background:#818cf8;"></span>
          </div>
          <div class="legend-row"><span><span class="legend-dot dot3"></span>Μισθοί / σύνταξη</span><b>{br['salary']:,.2f} €</b></div>
          <div class="legend-row"><span><span class="legend-dot dot2"></span>Ενοίκια</span><b>{br['rent']:,.2f} €</b></div>
          <div class="legend-row"><span><span class="legend-dot" style="background:var(--yellow);"></span>Κεφάλαιο</span><b>{br['capital']:,.2f} €</b></div>
          <div class="legend-row"><span><span class="legend-dot dot1"></span>Manual / λοιπά</span><b>{br['other']:,.2f} €</b></div>
        </div>
        """, unsafe_allow_html=True)
    with bot2:
        st.markdown(f"""
        <div class="tm-mid-panel">
          <h3>Σημεία ελέγχου</h3>
          {findings_rows if top_findings else '<div class="subtle">Δεν υπάρχουν ακόμη ευρήματα.</div>'}
        </div>
        """, unsafe_allow_html=True)

elif page=="🎁 Δώρα & Άδειες":
    st.markdown('<div class="panel"><div class="section-title">Δώρα & Επίδομα Αδείας</div><div class="subtle">Ξεχωριστός μισθολογικός calculator. Δεν διπλομετράμε ποσά στη δήλωση.</div></div>',unsafe_allow_html=True)
    b=case["benefits"]
    c1,c2,c3=st.columns(3)
    b["pay_type"]=c1.radio("Τρόπος αμοιβής",["Μηνιαίος μισθός","Ημερομίσθιο"],index=["Μηνιαίος μισθός","Ημερομίσθιο"].index(b.get("pay_type","Μηνιαίος μισθός")))
    b["monthly_salary"]=c2.number_input("Μικτός μηνιαίος μισθός",0.0,value=eur(b.get("monthly_salary")),step=50.0)
    b["daily_wage"]=c3.number_input("Μικτό ημερομίσθιο",0.0,value=eur(b.get("daily_wage")),step=5.0)
    c4,c5,c6=st.columns(3)
    b["start_date"]=c4.date_input("Έναρξη",parse_date(b.get("start_date"),date(case["tax_year"],1,1))).isoformat()
    b["end_date"]=c5.date_input("Λήξη / 31-12",parse_date(b.get("end_date"),date(case["tax_year"],12,31))).isoformat()
    b["include_leave_coeff"]=c6.checkbox("Προσαύξηση συντελεστή αδείας στα δώρα",value=b.get("include_leave_coeff",True))
    res=benefit_calc(b,case["tax_year"])
    cols=st.columns(4)
    for col,(lab,key) in zip(cols,[("Δώρο Πάσχα","easter"),("Δώρο Χριστουγέννων","christmas"),("Επίδομα αδείας","leave"),("Σύνολο","total")]):
        col.markdown(f'<div class="metricbox"><div class="label">{lab}</div><div class="value">{res[key]:,.2f} €</div><div class="hint">εκτίμηση</div></div>',unsafe_allow_html=True)

elif page=="💶 Μικτά ↔ Καθαρά":
    st.markdown('<div class="panel"><div class="section-title">Μικτά ↔ Καθαρά</div><div class="subtle">Payroll calculator με editable εισφορές και κανόνες φόρου.</div></div>',unsafe_allow_html=True)
    p=case["payroll"]
    c1,c2,c3,c4=st.columns(4)
    p["direction"]=c1.radio("Κατεύθυνση",["Μικτά → Καθαρά","Καθαρά → Μικτά"],index=["Μικτά → Καθαρά","Καθαρά → Μικτά"].index(p.get("direction","Μικτά → Καθαρά")))
    p["payments"]=c2.selectbox("Πληρωμές/έτος",[12,14],index=[12,14].index(int(p.get("payments",14))))
    p["employee_contribution_rate"]=c3.number_input("Εισφορά εργαζομένου %",0.0,40.0,value=eur(p.get("employee_contribution_rate",RULES["payroll_defaults"]["employee_contribution_rate"])),step=.01)
    case["profile"]["dependents"]=c4.number_input("Εξαρτώμενα",0,10,int(case["profile"].get("dependents",0)))
    if p["direction"]=="Μικτά → Καθαρά":
        p["gross_monthly"]=st.number_input("Μικτός μηνιαίος",0.0,value=eur(p.get("gross_monthly")),step=50.0)
        r=payroll_from_gross(p["gross_monthly"],p["payments"],p["employee_contribution_rate"],case["profile"].get("dependents",0))
    else:
        p["target_net"]=st.number_input("Στόχος καθαρού μηνιαίου",0.0,value=eur(p.get("target_net")),step=50.0)
        r=gross_from_target_net(p["target_net"],p["payments"],p["employee_contribution_rate"],case["profile"].get("dependents",0))
    cols=st.columns(4)
    for col,(lab,val) in zip(cols,[("Μικτά/μήνα",r["gross_monthly"]),("Εισφορές/μήνα",r["monthly_contrib"]),("Φόρος/μήνα",r["monthly_tax"]),("Καθαρά/μήνα",r["monthly_net"])]):
        col.markdown(f'<div class="metricbox"><div class="label">{lab}</div><div class="value">{val:,.2f} €</div><div class="hint">εκτίμηση</div></div>',unsafe_allow_html=True)
    st.dataframe(pd.DataFrame([{"Γραμμή":"Ετήσια μικτά","Ποσό":r["annual_gross"]},{"Γραμμή":"Ετήσιες εισφορές","Ποσό":r["annual_contrib"]},{"Γραμμή":"Φορολογητέο μετά εισφορές","Ποσό":r["taxable"]},{"Γραμμή":"Ετήσιος φόρος","Ποσό":r["annual_tax"]}]),use_container_width=True)

elif page=="🧭 Φορολογικός Σύμβουλος":
    st.markdown('<div class="panel"><div class="section-title">Φορολογικός Σύμβουλος</div><div class="subtle">Πραγματικό questionnaire wizard. Υπολογίζει τον αναμενόμενο παρακρατηθέντα φόρο με τους κανόνες του config.</div></div>',unsafe_allow_html=True)
    mode=st.segmented_control("Λειτουργία",["Questionnaire Wizard","Εγγραφές","Advisor"],default="Questionnaire Wizard")
    if mode=="Questionnaire Wizard":
        q=st.session_state.q
        labels=["1. Προφίλ","2. Εισόδημα","3. Φόρος","4. Ακίνητα/κεφάλαιο","5. Δαπάνες","6. Preview"]
        st.progress((st.session_state.q_step+1)/len(labels))
        st.markdown('<div class="stepper">' + "".join([f'<div class="step {"active" if i==st.session_state.q_step else ""}">{lab}</div>' for i,lab in enumerate(labels)]) + '</div>', unsafe_allow_html=True)
        st.markdown('<div class="question-card">', unsafe_allow_html=True)
        s=st.session_state.q_step
        if s==0:
            st.markdown("<h2>Ποιο είναι το φορολογικό σου προφίλ;</h2><p>Αυτά επηρεάζουν μειώσεις φόρου, warnings και απαιτούμενες δαπάνες.</p>", unsafe_allow_html=True)
            c1,c2,c3=st.columns(3)
            q["profile_type"]=c1.radio("Προφίλ",["Μισθωτός","Συνταξιούχος","Μισθωτός και συνταξιούχος"],index=["Μισθωτός","Συνταξιούχος","Μισθωτός και συνταξιούχος"].index(q["profile_type"]))
            q["dependents"]=c2.number_input("Πόσα εξαρτώμενα μέλη έχεις;",0,10,int(q["dependents"]))
            q["spouse"]=c3.checkbox("Έγγαμος/ΜΣΣ",value=q["spouse"])
            c4,c5,c6=st.columns(3)
            q["foreign"]=c4.checkbox("Έχεις εισόδημα/περιουσία αλλοδαπής;",value=q["foreign"])
            q["tax_abroad"]=c5.checkbox("Είσαι φορολογικός κάτοικος αλλοδαπής;",value=q["tax_abroad"])
            q["e_receipts_exempt"]=c6.checkbox("Εξαιρείσαι από ηλεκτρονικές δαπάνες;",value=q["e_receipts_exempt"])
        elif s==1:
            st.markdown("<h2>Έχεις μισθό ή σύνταξη;</h2><p>Βάλε το φορολογητέο ποσό. Δεν χρειάζεται να θυμάσαι τον φόρο· θα υπολογιστεί στο επόμενο βήμα.</p>", unsafe_allow_html=True)
            q["has_salary"]=st.checkbox("Ναι, έχω μισθό/σύνταξη",value=q["has_salary"])
            if q["has_salary"]:
                c1,c2,c3=st.columns(3)
                q["salary_kind"]=c1.selectbox("Τύπος",["Μισθός","Σύνταξη","Άλλο"],index=["Μισθός","Σύνταξη","Άλλο"].index(q["salary_kind"]) if q["salary_kind"] in ["Μισθός","Σύνταξη","Άλλο"] else 0)
                q["salary_source"]=c2.text_input("Πηγή/εργοδότης",q["salary_source"])
                q["salary_taxable"]=c3.number_input("Ετήσιο φορολογητέο ποσό",0.0,value=eur(q["salary_taxable"]),step=100.0)
                q["payments"]=st.selectbox("Πληρωμές/έτος για υπολογισμό παρακράτησης", [12,14], index=[12,14].index(int(q["payments"])))
        elif s==2:
            st.markdown("<h2>Υπολογισμός παρακρατηθέντα φόρου</h2><p>Η εφαρμογή υπολογίζει τον αναμενόμενο φόρο με βάση τους κανόνες του tax_rules_2025.json. Μπορείς να τον χρησιμοποιήσεις ή να βάλεις τον πραγματικό από τη βεβαίωση.</p>", unsafe_allow_html=True)
            est=expected_withholding_for_taxable(q["salary_taxable"],q["dependents"],q["payments"])
            cols=st.columns(3)
            cols[0].markdown(f'<div class="metricbox"><div class="label">Ετήσιος αναμενόμενος φόρος</div><div class="value">{est["annual_expected_tax"]:,.2f} €</div><div class="hint">με κανόνες config</div></div>', unsafe_allow_html=True)
            cols[1].markdown(f'<div class="metricbox"><div class="label">Ανά πληρωμή</div><div class="value">{est["per_payment"]:,.2f} €</div><div class="hint">{q["payments"]} πληρωμές</div></div>', unsafe_allow_html=True)
            cols[2].markdown(f'<div class="metricbox"><div class="label">Μείωση φόρου</div><div class="value">{salary_reduction(q["salary_taxable"],q["dependents"]):,.2f} €</div><div class="hint">άρθρο/κανόνας config</div></div>', unsafe_allow_html=True)
            q["withholding_mode"]=st.radio("Τι να χρησιμοποιηθεί στη δήλωση;",["Χρήση υπολογισμένου φόρου","Θα βάλω πραγματικό ποσό από βεβαίωση"],index=["Χρήση υπολογισμένου φόρου","Θα βάλω πραγματικό ποσό από βεβαίωση"].index(q["withholding_mode"]))
            if q["withholding_mode"]=="Θα βάλω πραγματικό ποσό από βεβαίωση":
                q["actual_withheld"]=st.number_input("Πραγματικός παρακρατηθείς φόρος από βεβαίωση",0.0,value=eur(q["actual_withheld"]),step=50.0)
        elif s==3:
            st.markdown("<h2>Ακίνητα και εισοδήματα κεφαλαίου</h2><p>Απάντησε μόνο όσα ισχύουν. Οι ειδικές περιπτώσεις θα βγουν ως risk flags.</p>", unsafe_allow_html=True)
            q["has_property"]=st.checkbox("Έχω ακίνητο/μισθώματα για Ε2",value=q["has_property"])
            if q["has_property"]:
                c1,c2,c3,c4=st.columns(4)
                q["property_desc"]=c1.text_input("Περιγραφή ακινήτου",q["property_desc"])
                q["property_code"]=c2.selectbox("Κωδικός Ε2",list(PROPERTY_CODES.keys()),format_func=lambda x:f"{x} - {PROPERTY_CODES[x]}",index=list(PROPERTY_CODES.keys()).index(q["property_code"]))
                q["property_months"]=c3.number_input("Μήνες",0.0,12.0,value=eur(q["property_months"]),step=.5)
                q["property_rent"]=c4.number_input("Μίσθωμα/μήνα",0.0,value=eur(q["property_rent"]),step=10.0)
                c5,c6=st.columns(2)
                q["property_pct"]=c5.number_input("% ιδιοκτησίας",0.0,100.0,value=eur(q["property_pct"]),step=1.0)
                q["lease_no"]=c6.text_input("Αριθμός δήλωσης μίσθωσης",q["lease_no"])
            q["has_capital"]=st.checkbox("Έχω τόκους/μερίσματα/εισόδημα κεφαλαίου",value=q["has_capital"])
            if q["has_capital"]:
                c1,c2,c3,c4=st.columns(4)
                q["capital_source"]=c1.text_input("Πηγή",q["capital_source"])
                q["capital_type"]=c2.selectbox("Τύπος",list(CAPITAL_TYPES.keys()),index=list(CAPITAL_TYPES.keys()).index(q["capital_type"]))
                q["capital_gross"]=c3.number_input("Μικτό ποσό",0.0,value=eur(q["capital_gross"]),step=.01)
                q["capital_tax"]=c4.number_input("Φόρος",0.0,value=eur(q["capital_tax"]),step=.01)
        elif s==4:
            st.markdown("<h2>Ηλεκτρονικές δαπάνες</h2><p>Το app υπολογίζει ενδεικτικά required amount και πιθανή επιβάρυνση αν λείπουν.</p>", unsafe_allow_html=True)
            q["has_receipts"]=st.checkbox("Έχω ηλεκτρονικές δαπάνες",value=q["has_receipts"])
            if q["has_receipts"]:
                q["receipt_amount"]=st.number_input("Ποσό ηλεκτρονικών δαπανών",0.0,value=eur(q["receipt_amount"]),step=100.0)
            base=eur(q["salary_taxable"]) + (eur(q["property_rent"])*eur(q["property_months"]) if q["has_property"] and q["property_code"]!="39" else 0)
            rec=receipt_calc(base,q["receipt_amount"],q["e_receipts_exempt"])
            cols=st.columns(3)
            cols[0].metric("Εκτιμώμενο απαιτούμενο", f"{rec['required']:.2f} €")
            cols[1].metric("Έλλειμμα", f"{rec['shortfall']:.2f} €")
            cols[2].metric("Πιθανή επιβάρυνση", f"{rec['penalty']:.2f} €")
        else:
            st.markdown("<h2>Preview πριν εφαρμοστεί στον φάκελο</h2><p>Εδώ βλέπεις τι θα δημιουργηθεί. Δεν γράφουμε τίποτα χωρίς να το δεις.</p>", unsafe_allow_html=True)
            sal,prop,cap,ded=build_entries_from_q(q)
            st.write("Μισθός/σύνταξη"); st.dataframe(pd.DataFrame(sal),use_container_width=True)
            st.write("Ακίνητα"); st.dataframe(pd.DataFrame(prop),use_container_width=True)
            st.write("Κεφάλαιο"); st.dataframe(pd.DataFrame(cap),use_container_width=True)
            st.write("Δαπάνες"); st.dataframe(pd.DataFrame(ded),use_container_width=True)
            if st.button("Εφαρμογή questionnaire στον φάκελο",use_container_width=True):
                case["profile"].update({"type":q["profile_type"],"dependents":q["dependents"],"spouse":q["spouse"],"foreign_income_or_assets":q["foreign"],"tax_resident_abroad":q["tax_abroad"],"electronic_expenses_exempt":q["e_receipts_exempt"]})
                case["salary_entries"].extend(sal); case["property_entries"].extend(prop); case["capital_entries"].extend(cap); case["deduction_entries"].extend(ded)
                st.success("Το questionnaire εφαρμόστηκε. Δες Εγγραφές / Report.")
        st.markdown("</div>", unsafe_allow_html=True)
        qnav(max_step=5)
        if st.button("Reset questionnaire"):
            del st.session_state.q; st.session_state.q_step=0; st.rerun()

    elif mode=="Εγγραφές":
        st.info("Οι εγγραφές διατηρούνται από το questionnaire. Μπορείς να τις διορθώσεις από εδώ.")
        sub=st.radio("Κατηγορία",["Μισθός/Σύνταξη","Ακίνητα","Κεφάλαιο","Δαπάνες","Manual"],horizontal=True)
        if sub=="Μισθός/Σύνταξη":
            for i,e in enumerate(case["salary_entries"]):
                with st.expander(f"Μισθός/Σύνταξη #{i+1}",expanded=True):
                    c1,c2,c3,c4=st.columns(4)
                    e["kind"]=c1.selectbox("Τύπος",["Μισθός","Σύνταξη","Άλλο"],key=f"sk{i}",index=["Μισθός","Σύνταξη","Άλλο"].index(e.get("kind","Μισθός")) if e.get("kind","Μισθός") in ["Μισθός","Σύνταξη","Άλλο"] else 0)
                    e["source"]=c2.text_input("Πηγή",e.get("source",""),key=f"ss{i}")
                    e["taxable"]=c3.number_input("Φορολογητέο",0.0,value=eur(e.get("taxable")),step=100.0,key=f"st{i}")
                    estw=expected_withholding_for_taxable(e["taxable"],case["profile"].get("dependents",0),e.get("payments",14))
                    e["withheld"]=c4.number_input(f"Παρακρ. φόρος (εκτ. {estw['annual_expected_tax']:.2f})",0.0,value=eur(e.get("withheld")),step=50.0,key=f"sw{i}")
            if st.button("Προσθήκη μισθού/σύνταξης"): case["salary_entries"].append({"kind":"Μισθός","source":"","taxable":0.0,"withheld":0.0,"payments":14}); st.rerun()
        elif sub=="Ακίνητα":
            for i,e in enumerate(case["property_entries"]):
                with st.expander(f"Ακίνητο #{i+1}",expanded=True):
                    c1,c2,c3,c4=st.columns(4)
                    e["property"]=c1.text_input("Περιγραφή",e.get("property",""),key=f"pr{i}")
                    e["code"]=c2.selectbox("Κωδικός",list(PROPERTY_CODES.keys()),format_func=lambda x:f"{x} - {PROPERTY_CODES[x]}",key=f"pc{i}",index=list(PROPERTY_CODES.keys()).index(e.get("code","10")) if e.get("code","10") in PROPERTY_CODES else 0)
                    e["months"]=c3.number_input("Μήνες",0.0,12.0,value=eur(e.get("months")),step=.5,key=f"pm{i}")
                    e["monthly_rent"]=c4.number_input("Μίσθωμα/μήνα",0.0,value=eur(e.get("monthly_rent")),step=10.0,key=f"pn{i}")
                    c5,c6,c7=st.columns(3)
                    e["ownership_pct"]=c5.number_input("% ιδιοκτησίας",0.0,100.0,value=eur(e.get("ownership_pct",100)),key=f"po{i}")
                    e["lease_no"]=c6.text_input("Αρ. μίσθωσης",e.get("lease_no",""),key=f"pl{i}")
                    e["comment"]=c7.text_input("Σχόλιο",e.get("comment",""),key=f"pcom{i}")
                    st.caption(f"Υπολογιζόμενο εισόδημα: {rental_gross(e):.2f} €")
            if st.button("Προσθήκη ακινήτου"): case["property_entries"].append({"property":"","code":"10","months":1,"monthly_rent":0.0,"ownership_pct":100,"lease_no":"","comment":""}); st.rerun()
        elif sub=="Κεφάλαιο":
            for i,e in enumerate(case["capital_entries"]):
                with st.expander(f"Κεφάλαιο #{i+1}",expanded=True):
                    c1,c2,c3,c4=st.columns(4)
                    e["source"]=c1.text_input("Πηγή",e.get("source",""),key=f"cs{i}")
                    e["type"]=c2.selectbox("Τύπος",list(CAPITAL_TYPES.keys()),key=f"ct{i}",index=list(CAPITAL_TYPES.keys()).index(e.get("type","Τόκοι ημεδαπής")) if e.get("type","Τόκοι ημεδαπής") in CAPITAL_TYPES else 0)
                    e["gross"]=c3.number_input("Μικτό ποσό",0.0,value=eur(e.get("gross")),step=.01,key=f"cg{i}")
                    e["tax"]=c4.number_input("Φόρος",0.0,value=eur(e.get("tax")),step=.01,key=f"cx{i}")
                    cfg=CAPITAL_TYPES[e["type"]]
                    st.caption(f"Πρόταση: {cfg[0]} / {cfg[1]} • risk {cfg[3]}")
            if st.button("Προσθήκη κεφαλαίου"): case["capital_entries"].append({"source":"","type":"Τόκοι ημεδαπής","gross":0.0,"tax":0.0}); st.rerun()
        elif sub=="Δαπάνες":
            for i,e in enumerate(case["deduction_entries"]):
                with st.expander(f"Δαπάνη #{i+1}",expanded=True):
                    opts=["Ηλεκτρονικές δαπάνες","Ιατρικές","Δωρεές","Αναβάθμιση/ανακαίνιση","Άλλο"]
                    c1,c2,c3=st.columns(3)
                    e["type"]=c1.selectbox("Τύπος",opts,key=f"dt{i}",index=opts.index(e.get("type","Ηλεκτρονικές δαπάνες")) if e.get("type","Ηλεκτρονικές δαπάνες") in opts else 0)
                    e["amount"]=c2.number_input("Ποσό",0.0,value=eur(e.get("amount")),step=50.0,key=f"da{i}")
                    e["source"]=c3.text_input("Πηγή",e.get("source",""),key=f"ds{i}")
            if st.button("Προσθήκη δαπάνης"): case["deduction_entries"].append({"type":"Ηλεκτρονικές δαπάνες","amount":0.0,"source":""}); st.rerun()
        else:
            for i,e in enumerate(case["manual_codes"]):
                with st.expander(f"Manual #{i+1}",expanded=True):
                    c1,c2,c3,c4=st.columns(4)
                    e["code"]=c1.text_input("Κωδικός",e.get("code",""),key=f"mc{i}")
                    e["amount"]=c2.number_input("Ποσό",0.0,value=eur(e.get("amount")),step=.01,key=f"ma{i}")
                    e["description"]=c3.text_input("Περιγραφή",e.get("description",""),key=f"md{i}")
                    e["risk"]=c4.selectbox("Risk",["Low","Medium","High"],key=f"mr{i}",index=["Low","Medium","High"].index(e.get("risk","Medium")) if e.get("risk","Medium") in ["Low","Medium","High"] else 1)
                    e["source"]=st.text_input("Πηγή",e.get("source","Manual"),key=f"ms{i}")
            if st.button("Προσθήκη manual"): case["manual_codes"].append({"code":"","amount":0.0,"description":"","source":"Manual","risk":"Medium"}); st.rerun()
    else:
        for lvl,msg in advisor(case):
            cls={"High":"high","Medium":"medium","Low":"low","Info":"info"}.get(lvl,"info")
            st.markdown(f'<div class="risk {cls}"><b>{lvl}</b><br><span>{msg}</span></div>',unsafe_allow_html=True)

elif page=="📥 Vault OCR":
    st.markdown('<div class="panel"><div class="section-title">Vault OCR & Document Intelligence</div><div class="subtle">Status, τύπος εγγράφου, entities, preview και προτεινόμενες ενέργειες.</div></div>',unsafe_allow_html=True)
    use_ocr=st.checkbox("Χρήση OCR όπου χρειάζεται",False)
    uploaded=st.file_uploader("Αρχεία",type=["pdf","txt","html","htm","csv","png","jpg","jpeg"],accept_multiple_files=True)
    if uploaded:
        folder=EVIDENCE/safe_name(case["case_name"]); folder.mkdir(exist_ok=True)
        for f in uploaded:
            path=folder/safe_upload_name(f.name); path.write_bytes(f.getbuffer())
            text,meta=extract_file_text(path,use_ocr)
            analysis=analyze_document(text,meta,f.name)
            case["vault"].append({"file":f.name,"path":str(path.relative_to(APP)),"uploaded":datetime.now().isoformat(timespec="seconds"),"meta":meta,"analysis":analysis,"text_preview":text[:2500]})
        st.success("Ανάλυση ολοκληρώθηκε.")
    if not case["vault"]: st.info("Δεν υπάρχουν ακόμη έγγραφα στο Vault.")
    for i,doc in enumerate(case["vault"]):
        meta=doc.get("meta",{}); an=doc.get("analysis",{})
        with st.expander(f"{doc.get('file')} • {an.get('doc_type','Άγνωστο')} • {meta.get('chars',0)} chars",expanded=True):
            st.markdown(f'<span class="successline">Extraction:</span> {meta.get("method","unknown")} • OCR: {meta.get("ocr_used",False)} • chars: {meta.get("chars",0)}',unsafe_allow_html=True)
            if meta.get("error"): st.markdown(f'<span class="warnline">Messages:</span> {meta.get("error")}',unsafe_allow_html=True)
            st.markdown(f'<span class="docbadge">{an.get("doc_type","Άγνωστο")}</span> <span class="subtle">{an.get("summary","")}</span>',unsafe_allow_html=True)
            ent=an.get("entities",{})
            c1,c2,c3=st.columns(3)
            c1.metric("ΑΦΜ candidates",len(ent.get("afm_candidates",[])))
            c2.metric("Ποσά",len(ent.get("amount_candidates",[])))
            c3.metric("Ημερομηνίες",len(ent.get("date_candidates",[])))
            with st.popover("Entities"):
                st.json(ent)
            with st.popover("Text preview"):
                st.text(doc.get("text_preview","") or "Δεν υπάρχει preview.")
            suggestions=an.get("suggestions",[])
            st.markdown("#### Προτεινόμενες ενέργειες")
            if not suggestions:
                st.warning("Δεν βρέθηκαν ασφαλείς προτάσεις. Το έγγραφο αποθηκεύτηκε ως evidence.")
            for j,s in enumerate(suggestions):
                st.json(s)
                if st.button(f"Εφαρμογή πρότασης {i+1}.{j+1}",key=f"apply{i}_{j}"):
                    if apply_suggestion(case,s):
                        st.success("Η πρόταση εφαρμόστηκε."); st.rerun()

elif page=="📘 Booklet Κωδικών":
    st.markdown('<div class="panel"><div class="section-title">Booklet Κωδικών</div><div class="subtle">Βασικό booklet φυσικών προσώπων. Επεκτείνεται ανά φορολογικό έτος.</div></div>',unsafe_allow_html=True)
    q=st.text_input("Αναζήτηση","")
    rows=[{"Κωδικός":c,"Περιγραφή":d,"Πίνακας":t,"Risk":r,"Τεκμήριο":ev} for c,d,t,r,ev in CODEBOOK]
    if q: rows=[r for r in rows if q.lower() in json.dumps(r,ensure_ascii=False).lower()]
    st.dataframe(pd.DataFrame(rows),use_container_width=True)

elif page=="⚙️ Rules":
    st.markdown('<div class="panel"><div class="section-title">Tax Rules</div><div class="subtle">Οι κανόνες είναι εξωτερικοί και επεξεργάσιμοι στο config/tax_rules_2025.json. Όταν αλλάζει νομοθεσία, ενημερώνεις αυτό το αρχείο.</div></div>',unsafe_allow_html=True)
    st.json(RULES)
    st.download_button("Κατέβασμα rules JSON",json.dumps(RULES,ensure_ascii=False,indent=2).encode("utf-8"),file_name="tax_rules_2025.json",mime="application/json")

elif page=="📊 Report":
    est=estimate_tax(case); led=ledger(case)
    title, status_cls, explanation = report_status(case)
    st.markdown(f"""
    <div class="report-hero">
      <h2>Η εικόνα της δήλωσής σου</h2>
      <p>Αυτό είναι το απλό report. Δεν χρειάζεται να ξέρεις κωδικούς για να καταλάβεις τι συμβαίνει.</p>
      <p class="{status_cls}">{title}</p>
      <p>{explanation}</p>
    </div>
    """, unsafe_allow_html=True)

    if not has_user_data(case):
        st.markdown("""
        <div class="empty-state">
          <h3>Δεν υπάρχουν ακόμη στοιχεία.</h3>
          <p>Πήγαινε στον Φορολογικό Σύμβουλο και συμπλήρωσε το questionnaire ή φόρτωσε ένα demo από το sidebar.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="report-summary-grid">
          <div class="metricbox"><div class="label">Εισόδημα μισθού/σύνταξης</div><div class="value">{est['salary_income']:,.2f} €</div><div class="hint">από τις εγγραφές σου</div></div>
          <div class="metricbox"><div class="label">Εκτιμώμενος φόρος</div><div class="value">{est['total_tax']:,.2f} €</div><div class="hint">με τους κανόνες της εφαρμογής</div></div>
          <div class="metricbox"><div class="label">Παρακρατήσεις</div><div class="value">{est['withheld']:,.2f} €</div><div class="hint">φόροι που έχουν ήδη κρατηθεί</div></div>
          <div class="metricbox"><div class="label">Αποτέλεσμα</div><div class="value">{est['payable']:,.2f} €</div><div class="hint">θετικό = πιθανό πληρωτέο</div></div>
        </div>
        """, unsafe_allow_html=True)

        cf = annual_cash_flow(case, case["tax_year"])
        cf_max = max(cf["values"]) or 1
        cf_cols = "".join(
            f'''<div class="tm-cashflow-col">
                  <div class="tm-cashflow-amount">{f"{v:,.0f} €" if i in cf["bonus_months"] else ""}</div>
                  <div class="tm-cashflow-bar {"bonus" if i in cf["bonus_months"] else ""}" style="height:{max(10, v/cf_max*100):.0f}%;"></div>
                  <div class="tm-cashflow-label">{lab}</div>
                </div>'''
            for i, (lab, v) in enumerate(zip(cf["labels"], cf["values"]))
        )
        st.markdown(f"""
        <div class="tm-mid-panel">
          <h3>Ετήσια ροή καθαρού εισοδήματος</h3>
          <div class="tm-cashflow-grid">{cf_cols}</div>
          <div class="subtle">Ενδεικτική ροή: μηνιαίος καθαρός μισθός από το «Μικτά ↔ Καθαρά» + τα ποσά Δώρου Πάσχα, αδείας και Χριστουγέννων στον μήνα καταβολής τους. Δεν αντικαθιστά τη μισθοδοσία σου.</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="friendly-box"><h3>Τι σημαίνουν αυτά;</h3>', unsafe_allow_html=True)
        if est["payable"] > 0:
            st.markdown(f"<p>Με τα στοιχεία που έχεις βάλει, η εφαρμογή εκτιμά πιθανό πληρωτέο περίπου <b>{friendly_money(est['payable'])}</b>. Αυτό δεν είναι επίσημη εκκαθάριση ΑΑΔΕ, αλλά ένδειξη.</p>", unsafe_allow_html=True)
        elif est["payable"] < 0:
            st.markdown(f"<p>Με τα στοιχεία που έχεις βάλει, φαίνεται πιθανή επιστροφή περίπου <b>{friendly_money(abs(est['payable']))}</b>. Έλεγξε ότι οι παρακρατήσεις είναι σωστές.</p>", unsafe_allow_html=True)
        else:
            st.markdown("<p>Με τα στοιχεία που έχεις βάλει, ο φόρος και οι παρακρατήσεις ισορροπούν περίπου στο μηδέν.</p>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="friendly-box"><h3>Τι να κοιτάξεις τώρα;</h3><ul>', unsafe_allow_html=True)
        if not case.get("deduction_entries"):
            st.markdown("<li>Συμπλήρωσε ηλεκτρονικές δαπάνες, αν δεν είσαι εξαιρούμενος.</li>", unsafe_allow_html=True)
        if case.get("property_entries"):
            st.markdown("<li>Έλεγξε ότι κάθε περίοδος ακινήτου έχει σωστό κωδικό, μήνες και μίσθωμα.</li>", unsafe_allow_html=True)
        if case.get("capital_entries"):
            st.markdown("<li>Έλεγξε αν τόκοι/μερίσματα είναι ημεδαπής ή αλλοδαπής και αν έχεις φόρο αλλοδαπής.</li>", unsafe_allow_html=True)
        st.markdown("<li>Σύγκρινε τα ποσά με βεβαίωση αποδοχών, Ε2 και προσυμπληρωμένα ΑΑΔΕ.</li>", unsafe_allow_html=True)
        st.markdown("</ul></div>", unsafe_allow_html=True)

        st.markdown("### Σημεία ελέγχου")
        for lvl,msg in advisor(case):
            risk_cls={"High":"high","Medium":"medium","Low":"low","Info":"info"}.get(lvl,"info")
            label={"High":"Σοβαρό","Medium":"Προσοχή","Low":"ΟΚ","Info":"Πληροφορία"}.get(lvl,lvl)
            st.markdown(f'<div class="risk {risk_cls}"><b>{label}</b><br><span>{msg}</span></div>',unsafe_allow_html=True)

        with st.expander("Advanced details: κωδικοί και τεχνικοί υπολογισμοί"):
            st.write("Κωδικοί που προκύπτουν από τις εγγραφές")
            st.dataframe(pd.DataFrame(led),use_container_width=True)
            st.write("Αναλυτική εκτίμηση")
            st.dataframe(pd.DataFrame([est]).T.rename(columns={0:"Ποσό"}),use_container_width=True)

    report={"case":case,"estimate":est,"ledger":led,"advisor":advisor(case),"rules_version":RULES.get("version")}
    st.download_button("Κατέβασμα JSON report",json.dumps(report,ensure_ascii=False,indent=2).encode("utf-8"),file_name=f"{safe_name(case['case_name'])}_report.json",mime="application/json")
    if st.button("Αποθήκευση φακέλου"):
        save_case(case); st.success("Αποθηκεύτηκε.")
