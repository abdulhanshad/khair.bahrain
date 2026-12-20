"""ONE CSS block for the whole app."""
import streamlit as st

CSS = """
<style>
  :root {
    --canvas:#060D1F; --surface:#0B1730; --surface-2:#122142; --surface-3:#1A2C54;
    --ink:#E4ECF7; --muted:#7B92B5; --border:#1A2B4D;
    --primary:#C4123A; --primary-bright:#F43F5E;
    --success:#34D399; --success-soft:#0A2E22;
    --danger:#F87171; --danger-soft:#2E1414;
    --warn:#FBBF24; --warn-soft:#2E2510;
    --shadow-sm: 0 1px 2px rgba(2,8,24,.6);
    --shadow-md: 0 4px 14px rgba(2,8,24,.6), 0 1px 2px rgba(2,8,24,.5);
    --shadow-lg: 0 16px 48px rgba(2,8,24,.8), 0 4px 10px rgba(2,8,24,.6);
    --glow: 0 0 24px rgba(244,63,94,.35);
    --ease: cubic-bezier(.2,.8,.2,1);
    --grid: rgba(100,140,220,.05);
  }
  [data-testid="stAppViewContainer"] { background: var(--canvas) !important; color: var(--ink); }
  [data-testid="stAppViewContainer"] > .main { background: transparent !important; }
  [data-testid="stHeader"], [data-testid="stToolbar"] { display: none !important; }
  [data-testid="stSidebar"] { display: none !important; }
  [data-testid="stSidebarCollapsedControl"] { display: none !important; }
  .block-container, section.main > div { padding-top: 1.5rem !important; padding-bottom: 2rem !important; max-width: 1280px !important; }
  [data-testid="stAppViewContainer"]::before {
    content: ""; position: fixed; inset: 0; z-index: 0; pointer-events: none;
    background-image: linear-gradient(var(--grid) 1px, transparent 1px),
      linear-gradient(90deg, var(--grid) 1px, transparent 1px);
    background-size: 48px 48px;
    mask-image: radial-gradient(ellipse 80% 60% at 50% 0%, #000 40%, transparent 100%);
  }
  [data-testid="stAppViewContainer"]::after {
    content: ""; position: fixed; top: -300px; left: 50%; transform: translateX(-50%);
    width: 900px; height: 700px; z-index: 0; pointer-events: none;
    background: radial-gradient(ellipse at center, rgba(30,80,180,.35) 0%, transparent 60%),
      radial-gradient(ellipse at center, rgba(244,63,94,.15) 0%, transparent 60%);
    opacity: .8; animation: breathe 8s ease-in-out infinite;
  }
  @keyframes breathe { 0%,100% { opacity:.6; } 50% { opacity:.95; } }
  @keyframes fadeUp { from { opacity:0; transform:translateY(12px); } to { opacity:1; transform:translateY(0); } }

  .stButton > button {
    background: var(--surface) !important; color: var(--ink) !important;
    border: 1px solid var(--border) !important; border-radius: 9px !important;
    font-weight: 500 !important; font-size: 13px !important;
    padding: 8px 14px !important; transition: all .2s var(--ease) !important;
  }
  .stButton > button:hover { border-color: var(--primary-bright) !important; color: var(--primary-bright) !important; transform: translateY(-1px); }
  .stButton > button[kind="primary"] {
    background: linear-gradient(135deg, var(--primary-bright), var(--primary)) !important;
    color: #fff !important; border-color: var(--primary) !important;
    box-shadow: var(--glow) !important;
  }
  .stButton > button[kind="primary"]:hover { filter: brightness(1.12); }
  .stDownloadButton > button {
    background: var(--surface) !important; color: var(--ink) !important;
    border: 1px solid var(--border) !important; border-radius: 9px !important;
  }
  .stDownloadButton > button:hover { border-color: var(--primary-bright) !important; color: var(--primary-bright) !important; }
  .stLinkButton a {
    background: var(--surface) !important; color: var(--ink) !important;
    border: 1px solid var(--border) !important; border-radius: 9px !important;
    padding: 8px 14px !important;
  }
  .stLinkButton a:hover { border-color: var(--primary-bright) !important; color: var(--primary-bright) !important; }
  .stTextInput input, .stTextArea textarea, .stNumberInput input, .stSelectbox [data-baseweb="select"] > div {
    background: var(--surface-2) !important; color: var(--ink) !important; border-color: var(--border) !important;
  }

  .khair-hero {
    display: flex; align-items: center; gap: 20px;
    padding: 12px 28px; border-bottom: 1px solid var(--border);
    background: color-mix(in srgb, var(--canvas) 78%, transparent);
    backdrop-filter: blur(16px) saturate(140%);
    margin: -1.5rem -2rem 24px;
  }
  .khair-brand { display: flex; align-items: center; gap: 10px; font-weight: 700; font-size: 17px; }
  .khair-brand-mark {
    display: inline-grid; place-items: center; width: 32px; height: 32px;
    border-radius: 9px; background: linear-gradient(135deg, var(--primary-bright), var(--primary));
    color: #fff; font-weight: 800; font-size: 14px; box-shadow: var(--glow);
  }
  .khair-brand .ar { font-size: 12px; color: var(--muted); font-weight: 500; margin-left: 2px; }
  .khair-nav { display: flex; gap: 2px; margin-left: 8px; }
  .khair-nav a { padding: 8px 13px; border-radius: 8px; font-size: 13.5px; font-weight: 500; color: var(--muted); text-decoration: none; }
  .khair-nav a.active { color: var(--primary-bright); font-weight: 600; }
  .khair-nav a:hover { color: var(--ink); }

  .khair-eyebrow {
    font-size: 11px; font-weight: 600; letter-spacing: .14em; text-transform: uppercase;
    color: var(--primary-bright); margin-bottom: 6px;
    display: inline-flex; align-items: center; gap: 6px;
  }
  .khair-eyebrow::before { content: ""; width: 16px; height: 1px; background: var(--primary-bright); box-shadow: var(--glow); }
  .khair-h1 { margin: 0; font-size: 26px; font-weight: 700; letter-spacing: -.6px; color: var(--ink); }
  .khair-sub { margin: 6px 0 0; color: var(--muted); font-size: 13.5px; }

  .khair-kpi {
    background: var(--surface); border: 1px solid var(--border); border-radius: 16px;
    padding: 18px 18px 16px; box-shadow: var(--shadow-sm);
    animation: fadeUp .5s var(--ease) both;
    transition: transform .25s var(--ease), box-shadow .25s var(--ease), border-color .25s var(--ease);
  }
  .khair-kpi:hover { transform: translateY(-3px); box-shadow: var(--shadow-lg); border-color: color-mix(in srgb, var(--primary-bright) 35%, var(--border)); }
  .khair-kpi.primary {
    background: radial-gradient(ellipse at top right, rgba(244,63,94,.4), transparent 65%),
                linear-gradient(135deg, #0A1528 0%, #2A0E1A 100%);
    border-color: rgba(244,63,94,.55); box-shadow: var(--glow), var(--shadow-md);
  }
  .khair-kpi .head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px; }
  .khair-kpi .label { font-size: 11px; font-weight: 600; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); }
  .khair-kpi.primary .label { color: rgba(244,63,94,.85); }
  .khair-kpi .ic { width: 28px; height: 28px; border-radius: 8px; display: grid; place-items: center; font-size: 13px; background: var(--surface-2); color: var(--muted); }
  .khair-kpi.primary .ic { background: rgba(244,63,94,.25); color: var(--primary-bright); }
  .khair-kpi .value { font-size: 28px; font-weight: 700; letter-spacing: -.7px; line-height: 1.1; font-variant-numeric: tabular-nums; display: flex; align-items: baseline; gap: 5px; }
  .khair-kpi .value .cur { font-size: 12px; font-weight: 600; color: var(--muted); }
  .khair-kpi.primary .value .cur { color: rgba(244,63,94,.8); }
  .khair-kpi .hint { font-size: 12px; color: var(--muted); margin-top: 8px; }

  .khair-card {
    background: var(--surface); border: 1px solid var(--border); border-radius: 16px;
    padding: 20px; box-shadow: var(--shadow-sm);
    animation: fadeUp .5s var(--ease) both;
  }
  .khair-card h3 { margin: 0 0 4px; font-size: 15px; font-weight: 650; color: var(--ink); }
  .khair-card .sub { color: var(--muted); font-size: 12.5px; margin-bottom: 16px; }

  .khair-ring-wrap { display: flex; align-items: center; gap: 22px; }
  .khair-ring {
    width: 120px; height: 120px; border-radius: 50%; flex-shrink: 0; position: relative;
    background: conic-gradient(var(--primary-bright) var(--p, 0%), var(--surface-2) 0);
    filter: drop-shadow(0 0 16px rgba(244,63,94,.4));
  }
  .khair-ring::before { content:""; position: absolute; inset: 10px; border-radius: 50%; background: var(--surface); }
  .khair-ring span { position: absolute; inset: 0; display: grid; place-items: center; font-size: 24px; font-weight: 700; letter-spacing: -.5px; font-variant-numeric: tabular-nums; }
  .khair-ring-info .big { font-size: 16px; font-weight: 650; margin-bottom: 4px; }
  .khair-ring-info .small { font-size: 12.5px; color: var(--muted); margin-bottom: 10px; }
  .khair-bar { height: 8px; border-radius: 99px; background: var(--surface-2); overflow: hidden; }
  .khair-bar > div { height: 100%; border-radius: inherit; background: linear-gradient(90deg, var(--primary), var(--primary-bright)); box-shadow: 0 0 10px var(--primary-bright); }

  .khair-row {
    display: grid; grid-template-columns: 30px 1fr auto auto; gap: 12px; align-items: center;
    padding: 11px 14px; border-radius: 10px; background: var(--surface-2);
    border: 1px solid transparent; margin-bottom: 8px; font-size: 13.5px;
    animation: fadeUp .4s var(--ease) both;
    transition: background .2s var(--ease), transform .2s var(--ease), border-color .2s var(--ease);
  }
  .khair-row:hover { background: color-mix(in srgb, var(--primary-bright) 12%, var(--surface-2)); border-color: color-mix(in srgb, var(--primary-bright) 30%, transparent); transform: translateX(3px); }
  .khair-row .rank { width: 24px; height: 24px; border-radius: 7px; background: var(--surface); display: grid; place-items: center; font-size: 11.5px; font-weight: 700; color: var(--muted); }
  .khair-row.top .rank { background: rgba(244,63,94,.2); color: var(--primary-bright); }
  .khair-row .name { font-weight: 600; }
  .khair-row .months { font-size: 11.5px; color: var(--muted); margin-top: 1px; }
  .khair-badge { font-size: 11px; font-weight: 700; padding: 3px 9px; border-radius: 999px; }
  .khair-badge.danger { background: var(--danger-soft); color: var(--danger); }
  .khair-badge.warn { background: var(--warn-soft); color: var(--warn); }
  .khair-badge.ok { background: var(--success-soft); color: var(--success); }
  .khair-amount { font-weight: 700; font-variant-numeric: tabular-nums; }

  .khair-gold-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 14px; }
  .khair-gold-item { background: var(--surface-2); border-radius: 10px; padding: 13px; border: 1px solid transparent; transition: all .2s var(--ease); }
  .khair-gold-item:hover { transform: translateY(-2px); border-color: rgba(244,63,94,.25); }
  .khair-gold-item .g-label { font-size: 11px; font-weight: 600; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); }
  .khair-gold-item .g-value { font-size: 18px; font-weight: 700; margin-top: 5px; }
  .khair-gold-item .g-sub { font-size: 11.5px; color: var(--muted); margin-top: 2px; }
  .khair-gold-total { display: flex; align-items: baseline; justify-content: space-between; padding-top: 12px; border-top: 1px solid var(--border); }
  .khair-gold-total .label { font-size: 11.5px; font-weight: 600; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); }
  .khair-gold-total .value { font-size: 18px; font-weight: 700; }
  .khair-gold-total .delta { font-size: 12.5px; font-weight: 700; color: var(--success); margin-right: 10px; }
</style>
"""


def inject_theme() -> None:
    st.html(CSS)