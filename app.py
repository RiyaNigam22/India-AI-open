"""
Zippto Night Owl Analytics (Streamlit)
"""

import json
from pathlib import Path
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🦉",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Remove default Streamlit chrome so the full-bleed editorial dashboard owns the viewport
st.markdown(
    """
    <style>
      #MainMenu, footer, header, [data-testid="stToolbar"],
      [data-testid="stDecoration"], [data-testid="stStatusWidget"] {
        display: none !important;
        visibility: hidden !important;
      }
      html, body, .stApp {
        background-color: #F7F6F3 !important;
        margin: 0 !important;
        padding: 0 !important;
      }
      .block-container {
        padding: 0 !important;
        max-width: 100% !important;
      }
      iframe {
        border: none !important;
        display: block !important;
        width: 100% !important;
        height: 100vh !important;
        height: 100dvh !important;
      }
      [data-testid="stVerticalBlock"] { gap: 0 !important; }
    </style>
    """,
    unsafe_allow_html=True,
)

# Exact verified snapshot from zippto-web/public/data.json
DATA = {
    "brief": {"orders": 340249, "riders": 240},
    "meta": {
        "delivered": 316981,
        "postLaunch": 173726,
        "customers": 42000,
        "stores": 28,
        "nightStores": 16,
        "fixedPerStoreNight": 2300,
        "nightsPerCycle": 56,
        "breakeven": 47,
        "nightCm": -21.52,
    },
    "windows": {
        "All": {"orders": 173726, "aov": 558, "onTime": 68.90, "refund": 1.94, "cm": 88.99},
        "Day": {"orders": 144383, "aov": 575, "onTime": 66.58, "refund": 1.81, "cm": 97.17},
        "Night": {"orders": 29343, "aov": 475, "onTime": 80.31, "refund": 2.72, "cm": 48.71},
    },
    "cities": [
        {"city": "Bengaluru", "gmv": 32.1, "actual": 45, "breakeven": 47, "cm": -1.77, "action": "Hold pricing"},
        {"city": "Mumbai", "gmv": 29.2, "actual": 40, "breakeven": 48, "cm": -9.41, "action": "Hold and grow"},
        {"city": "Gurugram", "gmv": 17.0, "actual": 23, "breakeven": 48, "cm": -50.65, "action": "Consolidate 4 to 2"},
        {"city": "Hyderabad", "gmv": 16.8, "actual": 23, "breakeven": 46, "cm": -52.14, "action": "Consolidate 4 to 2"},
    ],
    "ab": {"control": 0.65, "treatment": 0.75, "lift": 14.85, "cmPerUser": -12.48},
}


def load_hourly_data():
    """Hourly orders and on-time rate from the processed CSV, or None if it is absent."""
    path = Path(__file__).resolve().parent / "data" / "processed" / "orders_clean_delivered.csv"
    if not path.exists():
        return None
    df = pd.read_csv(path, usecols=lambda c: c in {"is_since_launch", "order_hour", "on_time", "city"})
    if "is_since_launch" in df.columns:
        df = df[df["is_since_launch"] == 1]
    if not {"order_hour", "on_time"}.issubset(df.columns) or df.empty:
        return None

    def hourly(d):
        g = d.groupby("order_hour")["on_time"].agg(["count", "mean"]).sort_index()
        return [{"hour": int(h), "orders": int(r["count"]), "onTime": round(float(r["mean"]) * 100, 2)} for h, r in g.iterrows()]

    out = {"All": hourly(df)}
    if "city" in df.columns:
        out.update({c: hourly(d) for c, d in df.groupby("city")})
    return out


HOURLY = load_hourly_data()
DATA_JSON = json.dumps(DATA)
HOURLY_JSON = json.dumps(HOURLY)

STORY_CITIES = "".join(
    f'<div><span>{c["city"]}</span><b>{c["actual"]}/{c["breakeven"]}</b></div>' for c in DATA["cities"]
)

HTML_TEMPLATE = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Zippto Night Owl Analytics</title>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600&family=Newsreader:opsz,wght@6..72,500&display=swap" rel="stylesheet" />
<style>
  :root {{
    --canvas: #F7F6F3;
    --card: #FFFFFF;
    --line: #E5E2DC;
    --ink: #141413;
    --muted: #6B6862;
    --accent: #0F3D3E;
    --gold: #C89B3C;
    --risk: #A63D40;
    --font-sans: 'Instrument Sans', system-ui, -apple-system, sans-serif;
    --font-serif: 'Newsreader', Georgia, serif;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: var(--canvas);
    color: var(--ink);
    font-family: var(--font-sans);
    -webkit-font-smoothing: antialiased;
  }}
  .wrap {{
    max-width: 72rem;
    margin: 0 auto;
    padding: 24px 16px 128px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }}
  .card {{
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 14px;
    padding: 20px;
    min-width: 0;
  }}
  .marble {{
    background-color: #FFFFFF;
    background-image:
      linear-gradient(112deg, transparent 41%, rgba(107,104,98,0.09) 41.4%, transparent 43%),
      linear-gradient(64deg, transparent 62%, rgba(200,155,60,0.10) 62.3%, transparent 63.5%),
      radial-gradient(ellipse 60% 40% at 25% 30%, rgba(229,226,220,0.55), transparent),
      radial-gradient(ellipse 50% 70% at 85% 70%, rgba(229,226,220,0.50), transparent);
  }}
  h1, h2, h3, p, ul, ol {{ margin: 0; }}
  .serif {{ font-family: var(--font-serif); font-weight: 500; }}

  /* Split Hero */
  .hero {{
    border-radius: 24px;
    padding: 28px;
    display: grid;
    grid-template-columns: 1fr;
    gap: 28px;
    align-items: center;
  }}
  @media (min-width: 960px) {{
    .hero {{
      padding: 40px;
      grid-template-columns: 1.4fr 1fr;
    }}
  }}
  h1.title {{
    font-size: clamp(2.25rem, 5vw, 3.75rem);
    line-height: 1.0;
    letter-spacing: -0.02em;
  }}
  .subtitle {{
    margin-top: 16px;
    font-size: 1.125rem;
    max-width: 36rem;
    color: var(--muted);
    line-height: 1.45;
  }}
  .status-row {{
    margin-top: 24px;
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    font-size: 0.75rem;
  }}
  .status-badge {{
    display: inline-flex;
    align-items: center;
    border-radius: 9999px;
    border: 1px solid var(--line);
    background: var(--card);
    padding: 6px 12px;
  }}
  .dot {{
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 9999px;
    background: var(--accent);
    margin-right: 8px;
    animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
  }}
  @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.4; }} }}

  .hero-split {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    border-radius: 16px;
    overflow: hidden;
    border: 1px solid var(--line);
  }}
  .hero-stat {{
    padding: 20px;
    color: #FFFFFF;
  }}
  .hero-stat.accent-bg {{ background: var(--accent); }}
  .hero-stat.risk-bg {{ background: var(--risk); }}
  .hero-stat-label {{ font-size: 0.875rem; opacity: 0.92; }}
  .hero-stat-val {{
    font-family: var(--font-serif);
    font-size: clamp(2.1rem, 3.5vw, 3rem);
    line-height: 1.05;
    margin: 8px 0;
    font-variant-numeric: tabular-nums;
  }}
  .hero-stat-note {{ font-size: 0.75rem; opacity: 0.88; line-height: 1.35; }}

  /* Sticky filter bar */
  .filters {{
    position: sticky;
    top: 8px;
    z-index: 15;
    display: flex;
    flex-wrap: wrap;
    gap: 10px 24px;
    align-items: center;
    border-radius: 16px;
    border: 1px solid var(--line);
    background: rgba(255, 255, 255, 0.92);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    padding: 12px 16px;
  }}
  .filters:empty {{ display: none; }}
  .filter-group {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
  }}
  .filter-label {{ font-size: 0.875rem; color: var(--muted); margin-right: 4px; }}
  .pill {{
    border-radius: 9999px;
    border: 1px solid var(--line);
    background: var(--card);
    color: var(--ink);
    padding: 5px 12px;
    font-size: 0.875rem;
    font-family: inherit;
    cursor: pointer;
    transition: all 0.15s ease;
  }}
  .pill:hover {{ border-color: var(--accent); }}
  .pill.active {{
    background: var(--accent);
    border-color: var(--accent);
    color: #FFFFFF;
  }}

  /* Hairline KPI strip */
  .kpi-strip {{
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 1px;
    background: var(--line);
    border: 1px solid var(--line);
    border-radius: 16px;
    overflow: hidden;
  }}
  @media (min-width: 768px) {{
    .kpi-strip {{ grid-template-columns: repeat(5, minmax(0, 1fr)); }}
  }}
  .kpi-cell {{
    background: var(--card);
    padding: 20px;
  }}
  .kpi-cell:last-child {{ grid-column: span 2 / span 2; }}
  @media (min-width: 768px) {{
    .kpi-cell:last-child {{ grid-column: span 1 / span 1; }}
  }}
  .kpi-label {{ font-size: 0.875rem; color: var(--muted); }}
  .kpi-val {{
    font-family: var(--font-serif);
    font-size: 2.25rem;
    line-height: 1.1;
    margin: 4px 0;
    font-variant-numeric: tabular-nums;
  }}
  .kpi-note {{ font-size: 0.75rem; color: var(--muted); }}

  /* Verdict Card (Stop / Consolidate / Hold) */
  .verdict {{
    border-color: var(--gold);
    padding: 28px;
  }}
  .verdict-kicker {{ font-size: 0.875rem; color: var(--muted); }}
  .verdict-title {{ font-family: var(--font-serif); font-size: 1.875rem; margin-top: 4px; }}
  .verdict-grid {{
    display: grid;
    grid-template-columns: 1fr;
    gap: 24px;
    margin-top: 20px;
  }}
  @media (min-width: 768px) {{
    .verdict-grid {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }}
  }}
  .verdict-col {{
    border-top: 2px solid var(--line);
    padding-top: 12px;
  }}
  .verdict-action {{ font-family: var(--font-serif); font-size: 1.25rem; }}
  .verdict-sub {{ font-weight: 500; margin-top: 2px; }}
  .verdict-desc {{ font-size: 0.875rem; color: var(--muted); margin-top: 4px; line-height: 1.45; }}
  .verdict-foot {{ margin-top: 20px; font-size: 0.875rem; color: var(--muted); }}

  /* City Break-even Meters */
  .meters-grid {{
    display: grid;
    grid-template-columns: 1fr;
    gap: 12px;
  }}
  @media (min-width: 640px) {{ .meters-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
  @media (min-width: 1024px) {{ .meters-grid {{ grid-template-columns: repeat(4, minmax(0, 1fr)); }} }}
  .meter-pct {{ font-family: var(--font-serif); font-size: 2.25rem; margin: 4px 0; font-variant-numeric: tabular-nums; }}
  .meter-track {{ height: 8px; border-radius: 9999px; background: var(--line); margin: 12px 0; overflow: hidden; }}
  .meter-fill {{ height: 8px; border-radius: 9999px; transition: width 0.7s ease; }}

  .grid-2 {{ display: grid; grid-template-columns: 1fr; gap: 16px; }}
  @media (min-width: 900px) {{ .grid-2 {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
  .grid-5 {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }}
  @media (min-width: 768px) {{ .grid-5 {{ grid-template-columns: repeat(5, minmax(0, 1fr)); }} }}

  .panel-title {{ font-family: var(--font-serif); font-size: 1.25rem; font-weight: 500; }}
  .panel-note {{ font-size: 0.875rem; color: var(--muted); margin: 4px 0 12px; }}
  .chart-box {{ position: relative; width: 100%; height: 260px; }}
  .chart-box.tall {{ height: 320px; }}
  .table-wrap {{ overflow-x: auto; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.875rem; font-variant-numeric: tabular-nums; }}
  th {{ text-align: left; font-weight: 500; color: var(--muted); padding: 8px 16px 8px 0; }}
  td {{ padding: 9px 16px 9px 0; border-top: 1px solid var(--line); }}
  tbody tr:hover {{ background: var(--canvas); }}
  .accent {{ color: var(--accent); }}
  .gold {{ color: var(--gold); }}
  .risk {{ color: var(--risk); }}
  .muted {{ color: var(--muted); }}
  .steps {{ list-style: none; padding: 0; }}
  .step-num {{ font-family: var(--font-serif); font-size: 1.5rem; color: var(--gold); display: block; margin-bottom: 4px; }}
  .check-row {{ display: flex; align-items: center; gap: 8px; font-size: 0.875rem; padding: 5px 0; }}
  .placeholder-box {{
    font-size: 0.875rem;
    border: 1px dashed var(--line);
    border-radius: 8px;
    padding: 24px;
    color: var(--muted);
  }}
  code {{
    background: var(--canvas);
    border: 1px solid var(--line);
    border-radius: 4px;
    padding: 1px 5px;
    font-size: 0.82rem;
    color: var(--ink);
  }}
  .arm-card {{ border-top: 4px solid var(--muted); }}
  .arm-card.treatment {{ border-top-color: var(--gold); }}
  .arm-big {{ font-family: var(--font-serif); font-size: 3rem; margin: 4px 0; font-variant-numeric: tabular-nums; }}
  footer.byline {{ font-size: 0.875rem; color: var(--muted); }}

  #boot {{ position: fixed; inset: 0; z-index: 100; background: var(--canvas); overflow: hidden; }}

  /* Hero */
  .hero {{ position: relative; overflow: hidden; border-top: 4px solid var(--accent); box-shadow: 0 18px 40px rgba(20,20,19,0.07); }}
  .answer {{ font-family: var(--font-serif); font-size: clamp(1.5rem, 3vw, 2.25rem); margin-top: 20px; }}
  .result {{ background: var(--accent); color: #FFFFFF; border-radius: 18px; padding: 22px; }}
  .bar-row {{ display: grid; grid-template-columns: 76px 1fr 40px; gap: 10px; align-items: center; font-size: 0.8rem; margin-top: 10px; }}
  .bar {{ height: 10px; border-radius: 9px; transform-origin: left; animation: grow 1s 0.7s both ease-out; }}
  @keyframes grow {{ from {{ transform: scaleX(0); }} }}
  .margin-box {{ background: #FFFFFF; color: var(--risk); border-radius: 12px; padding: 12px 14px; margin-top: 18px; display: flex; justify-content: space-between; align-items: center; gap: 12px; font-size: 0.8rem; }}
  .facts {{ grid-column: 1 / -1; display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px; border-top: 1px solid var(--line); padding-top: 20px; }}
  @media (min-width: 768px) {{ .facts {{ grid-template-columns: repeat(4, 1fr); }} }}
  .facts b {{ display: block; font-family: var(--font-serif); font-weight: 500; font-size: 2rem; }}
  .facts span {{ font-size: 0.8rem; color: var(--muted); }}

  /* Scroll story: only transform and opacity change while scrolling */
  #story {{ height: 300vh; }}
  .stage {{ position: sticky; top: 0; height: 100vh; overflow: hidden; }}
  .stack-fit {{ position: absolute; left: 0; right: 0; top: 24px; margin: 0 auto; width: min(36rem, calc(100% - 24px)); transform-origin: top center; }}
  .stack {{ position: relative; display: flex; flex-direction: column; gap: 10px; perspective: 900px; }}
  .layer {{ position: relative; background: var(--card); border: 1px solid var(--line); border-radius: 14px; padding: 14px 18px; will-change: transform, opacity; }}
  .layer h3 {{ margin: 0; font-family: var(--font-serif); font-weight: 500; font-size: 1.5rem; }}
  .layer p {{ font-size: .8rem; color: var(--muted); }}
  .parcel {{ z-index: 5; padding-top: 28px; }}
  .lid {{ position: absolute; left: -1px; right: -1px; top: -1px; height: 16px; border-radius: 14px 14px 0 0; background: var(--accent); transform-origin: top; }}
  .lid::after {{ content: ""; position: absolute; left: 50%; top: 0; width: 44px; height: 16px; margin-left: -22px; background: var(--gold); }}
  .lift {{ z-index: 4; border-left: 6px solid var(--accent); }}
  .lift h3 {{ color: var(--accent); }}
  .lift p b {{ color: var(--gold); }}
  .margin {{ z-index: 3; border-left: 6px solid var(--risk); }}
  .margin h3 {{ color: var(--risk); }}
  .town {{ z-index: 2; }}
  .town-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-top: 4px; }}
  .town-grid span {{ display: block; font-size: .72rem; color: var(--muted); }}
  .town-grid b {{ font-family: var(--font-serif); font-weight: 500; font-size: 1.35rem; }}
  .final {{ z-index: 1; border-color: var(--gold); }}
  .final ul {{ margin: 6px 0 10px; padding-left: 18px; font-size: .875rem; line-height: 1.6; }}
  .jump {{ border: 0; border-radius: 999px; background: var(--accent); color: #FFFFFF; padding: 9px 16px; font: inherit; font-size: .875rem; cursor: pointer; }}
  .frame {{ position: absolute; inset: -9px -9px 31px; border: 2px solid var(--gold); border-radius: 20px; opacity: 0; pointer-events: none; }}
  @media (max-width: 520px) {{ .town-grid {{ grid-template-columns: repeat(2, 1fr); }} }}
  @media (prefers-reduced-motion: reduce) {{
    #story {{ height: auto; }}
    .stage {{ position: static; height: auto; overflow: visible; }}
    .stack-fit {{ position: static; }}
    .frame {{ display: none; }}
  }}

  /* Skeleton shimmer */
  .sk {{
    border-radius: 14px;
    border: 1px solid var(--line);
    background: linear-gradient(90deg, #fff 30%, #E5E2DC 50%, #fff 70%) 0 0 / 300% 100%;
    animation: sh 1.2s linear infinite;
  }}
  @keyframes sh {{ to {{ background-position: -300% 0; }} }}

  /* Plain-English Help Tooltips */
  .tip-wrap {{
    display: inline-block;
    vertical-align: middle;
    margin-left: 6px;
  }}
  .tip-btn {{
    width: 16px;
    height: 16px;
    border-radius: 9999px;
    border: 1px solid var(--muted);
    background: transparent;
    color: var(--muted);
    font-size: 10px;
    line-height: 1;
    padding: 0;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-family: var(--font-sans);
    cursor: help;
    transition: border-color 0.15s ease, color 0.15s ease;
  }}
  .tip-btn:hover, .tip-btn:focus-visible {{
    border-color: var(--accent);
    color: var(--accent);
    outline: none;
  }}
  #globalTooltip {{
    position: fixed;
    z-index: 9999;
    width: 240px;
    border-radius: 8px;
    background: var(--ink);
    color: var(--card);
    padding: 12px;
    text-align: left;
    font-size: 12px;
    font-family: var(--font-sans);
    font-weight: 400;
    line-height: 1.5;
    box-shadow: 0 10px 25px rgba(20, 20, 19, 0.22);
    pointer-events: none;
    display: none;
  }}

  /* Floating Pill Navigation */
  .nav-pill {{
    position: fixed;
    bottom: 18px;
    left: 50%;
    transform: translateX(-50%);
    z-index: 50;
    background: rgba(255, 255, 255, 0.88);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid var(--line);
    box-shadow: 0 10px 28px rgba(20, 20, 19, 0.12);
    width: min(18rem, 92vw);
    border-radius: 26px;
    overflow: hidden;
    transition: width 0.25s ease, border-radius 0.25s ease;
  }}
  .nav-pill.open {{
    width: min(20rem, 92vw);
    border-radius: 18px;
  }}
  .nav-menu {{
    display: grid;
    grid-template-rows: 0fr;
    transition: grid-template-rows 0.25s ease;
  }}
  .nav-pill.open .nav-menu {{ grid-template-rows: 1fr; }}
  .nav-menu-inner {{ overflow: hidden; }}
  .nav-links {{ padding: 8px; display: flex; flex-direction: column; gap: 2px; }}
  .nav-item {{
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 9px 12px;
    border-radius: 12px;
    font-size: 0.875rem;
    color: var(--ink);
    background: transparent;
    border: none;
    width: 100%;
    text-align: left;
    cursor: pointer;
    font-family: inherit;
  }}
  .nav-item:hover {{ background: var(--canvas); }}
  .nav-item.active {{ background: var(--accent); color: #FFFFFF; }}
  .nav-toggle {{
    width: 100%;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 18px;
    background: transparent;
    border: none;
    font-family: inherit;
    font-size: 0.875rem;
    font-weight: 500;
    color: var(--ink);
    cursor: pointer;
  }}
  .nav-toggle-left {{ display: inline-flex; align-items: center; gap: 8px; }}
  @media (prefers-reduced-motion: reduce) {{
    * {{ animation: none !important; transition: none !important; }}
  }}
</style>
</head>
<body>
<div id="boot" role="status" aria-label="Loading dashboard"><div class="wrap">
  <div class="sk" style="height:360px"></div><div class="sk" style="height:58px"></div>
  <div class="grid-5"><div class="sk" style="height:112px"></div><div class="sk" style="height:112px"></div><div class="sk" style="height:112px"></div><div class="sk" style="height:112px"></div><div class="sk" style="height:112px"></div></div>
  <div class="grid-2"><div class="sk" style="height:300px"></div><div class="sk" style="height:300px"></div></div>
</div></div>
<div class="wrap">
  <header class="card marble hero">
    <div>
      <div class="status-row" style="margin:0 0 20px">
        <span class="status-badge"><i class="dot"></i>Verified Snapshot &middot; 340,249 Orders</span>
        <span class="status-badge"><i class="dot"></i>Control vs. Treatment Active</span>
        <span class="status-badge"><i class="dot"></i>Figures Reconciled</span>
      </div>
      <h1 class="serif title">Zippto Night Owl Analytics</h1>
      <p class="subtitle">Did free night-owl delivery drive profitable order lift without breaking rider SLAs?</p>
      <p class="answer"><span style="color:var(--accent)">More orders.</span> <span style="color:var(--risk)">Less margin.</span></p>
    </div>
    <div class="result">
      <p style="font-size:.875rem">Night order lift with free delivery</p>
      <p class="hero-stat-val" style="font-size:3.5rem">+{DATA['ab']['lift']}%</p>
      <div class="bar-row"><span>Control</span><div class="bar" style="width:{DATA['ab']['control']/DATA['ab']['treatment']*100:.0f}%;background:#E5E2DC"></div><span>{DATA['ab']['control']}</span></div>
      <div class="bar-row"><span>Treatment</span><div class="bar" style="background:var(--gold)"></div><span>{DATA['ab']['treatment']}</span></div>
      <p style="font-size:.75rem;margin-top:8px">Night orders per assigned user</p>
      <div class="margin-box"><span>Variable margin per user</span><b class="serif" style="font-size:1.75rem">&minus;&#8377;{abs(DATA['ab']['cmPerUser']):.2f}</b></div>
    </div>
    <div class="facts">
      <div><b>{DATA['brief']['orders']:,}</b><span>orders ({DATA['meta']['delivered']:,} delivered)</span></div>
      <div><b>{DATA['meta']['customers']:,}</b><span>customers in the A/B test</span></div>
      <div><b>{DATA['meta']['stores']}</b><span>dark stores, {DATA['meta']['nightStores']} run at night</span></div>
      <div><b>{DATA['brief']['riders']}</b><span>riders</span></div>
    </div>
  </header>

  <section id="story" aria-label="The night owl story in five steps">
    <div class="stage">
      <div class="stack-fit">
        <div class="stack">
          <div class="frame" aria-hidden="true"></div>
          <div class="layer parcel">
            <div class="lid" aria-hidden="true"></div>
            <h3>Night Owl Order</h3>
            <p>{DATA['brief']['orders']:,} orders &middot; {DATA['meta']['customers']:,} customers</p>
          </div>
          <div class="layer lift">
            <h3>+{DATA['ab']['lift']}% night order lift</h3>
            <p><b>{DATA['ab']['treatment']} treatment</b> vs. {DATA['ab']['control']} control orders per user</p>
          </div>
          <div class="layer margin">
            <h3>&minus;&#8377;{abs(DATA['ab']['cmPerUser']):.2f} variable margin / user</h3>
            <p>&minus;&#8377;{abs(DATA['meta']['nightCm']):.2f} night CM / order after &#8377;{DATA['meta']['fixedPerStoreNight']:,} fixed cost per store-night</p>
          </div>
          <div class="layer town">
            <p>Orders per store-night: actual / break-even</p>
            <div class="town-grid">{STORY_CITIES}</div>
          </div>
          <div class="layer final">
            <h3>CFO Verdict</h3>
            <ul>
              <li>Stop blanket free delivery</li>
              <li>Consolidate Gurugram &amp; Hyderabad 4&rarr;2</li>
              <li>Hold Bengaluru &amp; Mumbai</li>
            </ul>
            <button type="button" id="jumpBtn" class="jump">Jump to dashboard &darr;</button>
          </div>
        </div>
      </div>
    </div>
  </section>

  <div id="filters" class="filters"></div>
  <main id="main" style="display:flex;flex-direction:column;gap:16px;"></main>
  <footer class="byline">Built by Riya Nigam</footer>
</div>

<nav id="navPill" class="nav-pill" aria-label="Sections">
  <div class="nav-menu">
    <div class="nav-menu-inner">
      <div id="navLinks" class="nav-links"></div>
    </div>
  </div>
  <button id="navToggle" class="nav-toggle" aria-expanded="false">
    <span class="nav-toggle-left" id="navCurrent"></span>
    <span aria-hidden="true">&#9776;</span>
  </button>
</nav>

<div id="globalTooltip" role="tooltip"></div>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.4/dist/chart.umd.min.js"></script>
<script>
const DATA = {DATA_JSON};
const HOURLY = {HOURLY_JSON};
const C = {{ ink: '#141413', muted: '#6B6862', line: '#E5E2DC', accent: '#0F3D3E', gold: '#C89B3C', risk: '#A63D40' }};

const PAGES = [
  ['overview', 'Executive Overview', '&#9635;'],
  ['experiment', 'A/B Experiment Results', '&#9879;'],
  ['cities', 'City & Store Performance', '&#8962;'],
  ['riders', 'Rider Operations', '&#9881;'],
  ['method', 'Methodology & SQL Pipeline', '&#8644;'],
];

let state = {{ tab: 'overview', city: 'All', arm: 'Both', win: 'All', open: false }};
let charts = [];

const n = v => Number(v).toLocaleString('en-IN');
const rs = v => `${{v < 0 ? '−' : ''}}₹${{Math.abs(v).toFixed(2)}}`;

// Plain-English meanings. Edit the text here; the key must match the label on screen.
const HELP = {{
  'Orders': 'How many orders were placed.',
  'Customers': 'People who took part in the free delivery test.',
  'Dark stores': 'Small warehouses that only pack online orders. No walk-in shoppers.',
  'Riders': 'People who deliver the orders.',
  'Night order lift': 'How many more night orders people placed when delivery was free.',
  'Post-launch orders': 'Orders placed after night delivery started.',
  'Average order value': 'What a typical order is worth.',
  'AOV': 'Average order value: what a typical order is worth.',
  'On-time rate': 'Out of every 100 orders, how many arrived on time.',
  'On-time': 'Out of every 100 orders, how many arrived on time.',
  'Refund rate': 'How often money was given back to the customer.',
  'Refunds': 'How often money was given back to the customer.',
  'Variable CM/order': 'Money left from one order after the costs that come with that order.',
  'Night CM/order': 'Money made or lost on one night order, after also paying to keep the store open.',
  'Fixed store cost': 'Cost of keeping stores open at night, even if nobody orders.',
  'Orders per store-night': 'Orders one store handles in one night.',
  'Break-even target': 'Orders needed each night so the store loses no money.',
  'Break-even': 'Orders needed each night so the store loses no money.',
  'GMV': 'Total value of the goods customers ordered.',
  'Post-launch net GMV': 'Total value of goods ordered after night delivery started.',
  'Night contribution margin per order': 'Below zero means each night order loses money.',
  'Actual vs. break-even': 'Orders each store gets, compared with the orders it needs.',
  'Unit economics: treatment minus control': 'Did free delivery earn more or less money per person?',
  'How much confidence?': 'Whether the result could have happened by chance.',
}};

const tipEl = document.getElementById('globalTooltip');
const hideTip = () => {{ tipEl.style.display = 'none'; tipEl.textContent = ''; }};
const showTip = btn => {{
  const term = btn.dataset.term;
  if (!HELP[term]) return;
  const r = btn.getBoundingClientRect();
  tipEl.textContent = HELP[term];
  tipEl.style.display = 'block';
  tipEl.style.top = (r.bottom + 8) + 'px';
  tipEl.style.left = Math.max(8, Math.min(r.left - 100, window.innerWidth - 248)) + 'px';
}};
const tip = term => HELP[term]
  ? `<span class="tip-wrap"><button type="button" class="tip-btn" data-term="${{term.replace(/"/g, '&quot;')}}" aria-label="What does ${{term.replace(/"/g, '&quot;')}} mean?" aria-describedby="globalTooltip">?</button></span>`
  : '';

document.addEventListener('mouseover', e => {{ const b = e.target.closest('.tip-btn'); if (b) showTip(b); }});
document.addEventListener('mouseout', e => {{ if (e.target.closest('.tip-btn')) hideTip(); }});
document.addEventListener('focusin', e => {{ const b = e.target.closest('.tip-btn'); if (b) showTip(b); }});
document.addEventListener('focusout', e => {{ if (e.target.closest('.tip-btn')) hideTip(); }});
document.addEventListener('click', e => {{
  const b = e.target.closest('.tip-btn');
  if (b) {{ showTip(b); }} else {{ hideTip(); }}
}});
document.addEventListener('keydown', e => {{ if (e.key === 'Escape') hideTip(); }});
window.addEventListener('scroll', hideTip, true);

// Lightweight Chart.js plugin to draw value labels above vertical bars
const barLabelPlugin = {{
  id: 'barLabelPlugin',
  afterDatasetsDraw(chart) {{
    if (!chart.options.plugins?.barLabels?.enabled) return;
    const {{ ctx }} = chart;
    ctx.save();
    ctx.fillStyle = C.ink;
    ctx.font = '500 12px "Instrument Sans", sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'bottom';
    chart.data.datasets.forEach((dataset, i) => {{
      const meta = chart.getDatasetMeta(i);
      if (meta.hidden) return;
      meta.data.forEach((bar, idx) => {{
        const val = dataset.data[idx];
        ctx.fillText(String(val), bar.x, bar.y - 6);
      }});
    }});
    ctx.restore();
  }},
}};
if (window.Chart) Chart.register(barLabelPlugin);

function destroyCharts() {{
  charts.forEach(ch => ch.destroy());
  charts = [];
}}

function renderNav() {{
  const pill = document.getElementById('navPill');
  const toggle = document.getElementById('navToggle');
  pill.classList.toggle('open', state.open);
  toggle.setAttribute('aria-expanded', String(state.open));

  const links = document.getElementById('navLinks');
  links.innerHTML = PAGES.map(([id, label, icon]) =>
    `<button class="nav-item ${{id === state.tab ? 'active' : ''}}" data-tab="${{id}}"><span>${{icon}}</span><span>${{label}}</span></button>`
  ).join('');
  links.querySelectorAll('button').forEach(btn => {{
    btn.onclick = () => {{
      state.tab = btn.dataset.tab;
      state.open = false;
      window.scrollTo({{ top: 0, behavior: 'smooth' }});
      triggerRender();
    }};
  }});

  const cur = PAGES.find(p => p[0] === state.tab);
  document.getElementById('navCurrent').innerHTML = `<span>${{cur[2]}}</span><span>${{cur[1]}}</span>`;
}}

function renderFilters() {{
  const el = document.getElementById('filters');
  if (state.tab === 'method') {{ el.innerHTML = ''; return; }}
  let html = '';
  const group = (label, key, opts) => {{
    html += `<div class="filter-group"><span class="filter-label">${{label}}</span>` +
      opts.map(o => `<button class="pill ${{state[key] === o ? 'active' : ''}}" data-k="${{key}}" data-v="${{o}}">${{o}}</button>`).join('') +
      `</div>`;
  }};
  if (state.tab !== 'experiment') group('City', 'city', ['All', 'Bengaluru', 'Mumbai', 'Gurugram', 'Hyderabad']);
  if (['overview', 'experiment'].includes(state.tab)) group('Arm', 'arm', ['Both', 'Control', 'Treatment']);
  if (['overview', 'riders'].includes(state.tab)) group('Time window', 'win', ['All', 'Day', 'Night']);
  el.innerHTML = html;
  el.querySelectorAll('button').forEach(b => {{
    b.onclick = () => {{ state[b.dataset.k] = b.dataset.v; triggerRender(); }};
  }});
}}

function kpiStrip(items) {{
  return `<div class="kpi-strip">` + items.map(([l, v, note, color]) =>
    `<div class="kpi-cell"><p class="kpi-label">${{l}}${{tip(l)}}</p><p class="kpi-val" style="color:${{color || C.ink}}">${{v}}</p><p class="kpi-note">${{note}}</p></div>`
  ).join('') + `</div>`;
}}

function metersHtml(cities) {{
  return `<div class="meters-grid">` + cities.map(c => {{
    const pct = Math.round(c.actual / c.breakeven * 100);
    const col = pct > 90 ? C.accent : pct > 75 ? C.gold : C.risk;
    return `<div class="card">
      <h2 style="font-size:1rem;font-weight:500;">${{c.city}}</h2>
      <p class="meter-pct" style="color:${{col}}">${{pct}}%</p>
      <p class="kpi-note">of break-even: ${{c.actual}} of ${{c.breakeven}} orders per store-night</p>
      <div class="meter-track"><div class="meter-fill" style="width:${{pct}}%;background:${{col}}"></div></div>
      <p style="font-size:0.875rem;">${{c.action}}</p>
    </div>`;
  }}).join('') + `</div>`;
}}

function tableHtml(head, rows) {{
  return `<div class="table-wrap"><table><thead><tr>${{head.map(h => `<th>${{h}}${{tip(h)}}</th>`).join('')}}</tr></thead>` +
    `<tbody>${{rows.map(r => `<tr>${{r.map(c => `<td>${{c}}</td>`).join('')}}</tr>`).join('')}}</tbody></table></div>`;
}}

function makeChart(id, config) {{
  const canvas = document.getElementById(id);
  if (!canvas) return;
  if (!window.Chart) {{ canvas.parentElement.textContent = 'Chart library could not load. Refresh to try again.'; return; }}
  charts.push(new Chart(canvas, config));
}}

function skeletonHtml() {{
  return `<div role="status" aria-label="Loading" style="display:flex;flex-direction:column;gap:16px;">
    ${{state.tab !== 'method' ? '<div class="grid-5">' + '<div class="sk" style="height:112px"></div>'.repeat(5) + '</div>' : ''}}
    <div class="grid-2"><div class="sk" style="height:300px"></div><div class="sk" style="height:300px"></div></div>
    <div class="sk" style="height:180px"></div>
  </div>`;
}}

function renderBody() {{
  destroyCharts();
  const main = document.getElementById('main');
  const {{ meta: m, windows, ab, brief, cities }} = DATA;
  const w = windows[state.win];
  const shown = state.city === 'All' ? cities : cities.filter(c => c.city === state.city);
  const gmv = shown.reduce((s, c) => s + c.gmv, 0);
  const arms = [
    {{ arm: 'Control', v: ab.control, fill: C.muted }},
    {{ arm: 'Treatment', v: ab.treatment, fill: C.gold }},
  ].filter(a => state.arm === 'Both' || a.arm === state.arm);


  const windowKpis = kpiStrip([
    ['Post-launch orders', n(w.orders), `${{state.win}} hours`],
    ['Average order value', `₹${{w.aov}}`, `${{state.win}} hours`],
    ['On-time rate', `${{w.onTime}}%`, `${{state.win}} hours`, C.accent],
    ['Refund rate', `${{w.refund}}%`, `${{state.win}} hours`],
    ['Variable CM/order', rs(w.cm), 'Before fixed store cost'],
  ]);

  const commonOpts = {{
    responsive: true,
    maintainAspectRatio: false,
    plugins: {{
      legend: {{ labels: {{ color: C.ink, font: {{ family: 'Instrument Sans' }} }} }},
      tooltip: {{
        backgroundColor: '#FFFFFF',
        titleColor: C.ink,
        bodyColor: C.ink,
        borderColor: C.line,
        borderWidth: 1,
        padding: 10,
      }},
    }},
    scales: {{
      x: {{ ticks: {{ color: C.muted }}, grid: {{ display: false }}, border: {{ color: C.line }} }},
      y: {{ ticks: {{ color: C.muted }}, grid: {{ color: C.line }}, border: {{ color: C.line }} }},
    }},
  }};

  if (state.tab === 'overview') {{
    main.innerHTML = `
      <aside class="card marble verdict">
        <p class="verdict-kicker">CFO / Recruiter Verdict</p>
        <h2 class="verdict-title">Don’t roll out blanket free delivery.</h2>
        <div class="verdict-grid">
          <div class="verdict-col" style="border-color:${{C.risk}}">
            <h3 class="verdict-action" style="color:${{C.risk}}">Stop</h3>
            <p class="verdict-sub">Blanket free delivery</p>
            <p class="verdict-desc">Margin moved ${{rs(ab.cmPerUser)}} per user. Test only minimum-cart offers.</p>
          </div>
          <div class="verdict-col" style="border-color:${{C.gold}}">
            <h3 class="verdict-action" style="color:${{C.gold}}">Consolidate</h3>
            <p class="verdict-sub">Gurugram and Hyderabad</p>
            <p class="verdict-desc">4 to 2 night hubs each saves about ₹${{n(4 * m.fixedPerStoreNight * m.nightsPerCycle)}} per 8-week cycle.</p>
          </div>
          <div class="verdict-col" style="border-color:${{C.accent}}">
            <h3 class="verdict-action" style="color:${{C.accent}}">Hold</h3>
            <p class="verdict-sub">Bengaluru and Mumbai pricing</p>
            <p class="verdict-desc">Closest to break-even without discounting.</p>
          </div>
        </div>
        <p class="verdict-foot">Rider SLA was not measured by experiment arm. Overall on-time: night ${{windows.Night.onTime}}%, day ${{windows.Day.onTime}}%.</p>
      </aside>
      ${{windowKpis}}
      <div class="grid-2">
        <section class="card">
          <h2 class="panel-title">Post-launch net GMV${{tip('Post-launch net GMV')}}</h2>
          <p class="panel-note">₹${{gmv.toFixed(1)}}M in ${{state.city === 'All' ? 'all four cities' : state.city}}.</p>
          <div class="chart-box"><canvas id="cGmv"></canvas></div>
        </section>
        <section class="card">
          <h2 class="panel-title">Night orders per assigned user</h2>
          <p class="panel-note">Network-wide. The source has no city or time split for the experiment.</p>
          <div class="chart-box"><canvas id="cAb"></canvas></div>
        </section>
      </div>`;
    makeChart('cGmv', {{
      type: 'bar',
      data: {{ labels: shown.map(c => c.city), datasets: [{{ label: 'GMV (₹M)', data: shown.map(c => c.gmv), backgroundColor: C.accent, maxBarThickness: 56, borderRadius: {{ topLeft: 8, topRight: 8 }} }}] }},
      options: {{
        ...commonOpts,
        layout: {{ padding: {{ top: 20 }} }},
        plugins: {{ ...commonOpts.plugins, legend: {{ display: false }}, barLabels: {{ enabled: true }} }},
        scales: {{ ...commonOpts.scales, y: {{ ...commonOpts.scales.y, min: 0, max: 35, ticks: {{ color: C.muted, callback: v => v + 'M' }} }} }},
      }},
    }});
    makeChart('cAb', {{
      type: 'bar',
      data: {{ labels: arms.map(a => a.arm), datasets: [{{ label: 'Orders per user', data: arms.map(a => a.v), backgroundColor: arms.map(a => a.fill), maxBarThickness: 90, borderRadius: {{ topLeft: 8, topRight: 8 }} }}] }},
      options: {{
        ...commonOpts,
        layout: {{ padding: {{ top: 20 }} }},
        plugins: {{ ...commonOpts.plugins, legend: {{ display: false }}, barLabels: {{ enabled: true }} }},
        scales: {{ ...commonOpts.scales, y: {{ ...commonOpts.scales.y, min: 0, max: 0.9 }} }},
      }},
    }});
  }}

  if (state.tab === 'experiment') {{
    main.innerHTML = `
      <div class="grid-2">
        ${{arms.map(a => `<div class="card arm-card ${{a.arm === 'Treatment' ? 'treatment' : ''}}">
          <h2 style="font-size:1rem;font-weight:500;">${{a.arm}}${{a.arm === 'Treatment' ? ': free delivery' : ''}}</h2>
          <p class="arm-big">${{a.v}}</p>
          <p class="muted" style="font-size:0.875rem;">night orders per assigned user</p>
        </div>`).join('')}}
      </div>
      <div class="grid-2">
        <section class="card">
          <h2 class="panel-title">Night orders per assigned user</h2>
          <p class="panel-note">Network-wide. The source has no city or time split for the experiment.</p>
          <div class="chart-box"><canvas id="cAb2"></canvas></div>
        </section>
        <section class="card">
          <h2 class="panel-title">Unit economics: treatment minus control${{tip('Unit economics: treatment minus control')}}</h2>
          <p class="panel-note">Variable contribution margin per user, in ₹.</p>
          <div class="chart-box"><canvas id="cCmUser"></canvas></div>
        </section>
      </div>
      <section class="card">
        <h2 class="panel-title">How much confidence?${{tip('How much confidence?')}}</h2>
        <p style="font-size:0.875rem;max-width:42rem;margin-top:6px;line-height:1.55;">The source code reports the lift but no p-value, confidence interval, per-arm sample sizes or variance. This dashboard therefore makes no significance claim. To add one, compute night orders per user for every assigned user (including zeros), then run Welch’s t-test or a bootstrap on the difference.</p>
      </section>`;
    makeChart('cAb2', {{
      type: 'bar',
      data: {{ labels: arms.map(a => a.arm), datasets: [{{ label: 'Orders per user', data: arms.map(a => a.v), backgroundColor: arms.map(a => a.fill), maxBarThickness: 90, borderRadius: {{ topLeft: 8, topRight: 8 }} }}] }},
      options: {{
        ...commonOpts,
        layout: {{ padding: {{ top: 20 }} }},
        plugins: {{ ...commonOpts.plugins, legend: {{ display: false }}, barLabels: {{ enabled: true }} }},
        scales: {{ ...commonOpts.scales, y: {{ ...commonOpts.scales.y, min: 0, max: 0.9 }} }},
      }},
    }});
    makeChart('cCmUser', {{
      type: 'bar',
      data: {{ labels: ['CM per user'], datasets: [{{ label: 'Change (₹)', data: [ab.cmPerUser], backgroundColor: C.risk, maxBarThickness: 90, borderRadius: 8 }}] }},
      options: {{ ...commonOpts, plugins: {{ ...commonOpts.plugins, legend: {{ display: false }} }}, scales: {{ ...commonOpts.scales, y: {{ ...commonOpts.scales.y, min: -15, max: 5 }} }} }},
    }});
  }}

  if (state.tab === 'cities') {{
    main.innerHTML = `
      ${{metersHtml(shown)}}
      ${{kpiStrip([
        ['Night orders', n(windows.Night.orders), 'Network, post-launch'],
        ['Fixed store cost', `₹${{(m.nightStores * m.nightsPerCycle * m.fixedPerStoreNight / 1e6).toFixed(2)}}M`, '₹2,300 per store-night'],
        ['Orders per store-night', Math.round(windows.Night.orders / m.nightStores / m.nightsPerCycle), 'Network average'],
        ['Break-even target', m.breakeven, 'Network'],
        ['Night CM/order', rs(m.nightCm), 'After fixed cost', C.risk],
      ])}}
      <div class="grid-2">
        <section class="card">
          <h2 class="panel-title">Night contribution margin per order${{tip('Night contribution margin per order')}}</h2>
          <p class="panel-note">After fixed store cost, by city.</p>
          <div class="chart-box"><canvas id="cCityCm"></canvas></div>
        </section>
        <section class="card">
          <h2 class="panel-title">Actual vs. break-even${{tip('Actual vs. break-even')}}</h2>
          <p class="panel-note">Orders per store-night.</p>
          <div class="chart-box"><canvas id="cCityBe"></canvas></div>
        </section>
      </div>
      <section class="card">
        <h2 class="panel-title">City scorecard</h2>
        <p class="panel-note">Orders are per store-night.</p>
        ${{tableHtml(
          ['City', 'GMV', 'Actual', 'Break-even', 'Night CM/order', 'Recommended action'],
          shown.map(c => [c.city, `₹${{c.gmv}}M`, c.actual, c.breakeven, `<span class="risk">${{rs(c.cm)}}</span>`, c.action])
        )}}
      </section>`;
    makeChart('cCityCm', {{
      type: 'bar',
      data: {{ labels: shown.map(c => c.city), datasets: [{{ label: '₹ per order', data: shown.map(c => c.cm), backgroundColor: C.risk, maxBarThickness: 24, borderRadius: 6 }}] }},
      options: {{ ...commonOpts, indexAxis: 'y', plugins: {{ ...commonOpts.plugins, legend: {{ display: false }} }}, scales: {{ x: {{ min: -60, max: 0, ticks: {{ color: C.muted }}, grid: {{ color: C.line }} }}, y: {{ ticks: {{ color: C.muted }}, grid: {{ display: false }} }} }} }},
    }});
    makeChart('cCityBe', {{
      type: 'bar',
      data: {{
        labels: shown.map(c => c.city),
        datasets: [
          {{ label: 'Actual', data: shown.map(c => c.actual), backgroundColor: C.accent, borderRadius: {{ topLeft: 6, topRight: 6 }} }},
          {{ label: 'Break-even', data: shown.map(c => c.breakeven), backgroundColor: C.gold, borderRadius: {{ topLeft: 6, topRight: 6 }} }},
        ],
      }},
      options: {{ ...commonOpts, scales: {{ ...commonOpts.scales, y: {{ ...commonOpts.scales.y, min: 0, max: 55 }} }} }},
    }});
  }}

  if (state.tab === 'riders') {{
    const hourlyRows = HOURLY && HOURLY[state.city]
      ? HOURLY[state.city].filter(h => state.win === 'All' || (state.win === 'Night') === (h.hour < 4))
      : null;
    main.innerHTML = `
      ${{windowKpis}}
      <section class="card">
        <h2 class="panel-title">Day vs. night, post-launch</h2>
        <p class="panel-note">Network-wide.</p>
        ${{tableHtml(
          ['Window', 'Orders', 'AOV', 'On-time', 'Refunds', 'Variable CM/order'],
          Object.entries(windows).filter(([k]) => state.win === 'All' || k === state.win)
            .map(([k, v]) => [k === 'All' ? 'Blended' : k, n(v.orders), `₹${{v.aov}}`, `${{v.onTime}}%`, `${{v.refund}}%`, rs(v.cm)])
        )}}
      </section>
      <section class="card">
        <h2 class="panel-title">Hourly orders and on-time rate</h2>
        <p class="panel-note">Post-launch, ${{state.city === 'All' ? 'all cities' : state.city}}.</p>
        ${{hourlyRows
          ? '<div class="chart-box tall"><canvas id="cHourly"></canvas></div>'
          : '<div class="placeholder-box">Hourly data isn’t connected yet. Add <code>data/processed/orders_clean_delivered.csv</code> to your repository, then reboot the app.</div>'}}
      </section>
      <p class="muted" style="font-size:0.875rem;">The project has ${{brief.riders}} riders, but the source code holds no rider-level data, so no per-rider metrics are shown.</p>`;
    if (hourlyRows) {{
      makeChart('cHourly', {{
        type: 'bar',
        data: {{
          labels: hourlyRows.map(h => h.hour),
          datasets: [
            {{ label: 'Orders', data: hourlyRows.map(h => h.orders), backgroundColor: C.accent, yAxisID: 'y', borderRadius: 3 }},
            {{ label: 'On-time %', data: hourlyRows.map(h => h.onTime), type: 'line', borderColor: C.gold, backgroundColor: C.gold, borderWidth: 3, tension: 0.25, yAxisID: 'y1' }},
          ],
        }},
        options: {{
          ...commonOpts,
          scales: {{
            x: commonOpts.scales.x,
            y: {{ position: 'left', ticks: {{ color: C.muted }}, grid: {{ color: C.line }} }},
            y1: {{ position: 'right', ticks: {{ color: C.muted, callback: v => v + '%' }}, grid: {{ drawOnChartArea: false }} }},
          }},
        }},
      }});
    }}
  }}

  if (state.tab === 'method') {{
    const near = (a, b, t) => Math.abs(a - b) <= t;
    const {{ Day: d, Night: g, All: a }} = windows;
    const checks = [
      ['Day + night orders equal post-launch total', d.orders + g.orders === a.orders],
      ['Blended AOV matches the order-weighted mean', near((d.aov * d.orders + g.aov * g.orders) / a.orders, a.aov, 0.5)],
      ['Night CM equals variable CM minus fixed cost per order', near(g.cm - m.nightStores * m.nightsPerCycle * m.fixedPerStoreNight / g.orders, m.nightCm, 0.01)],
    ];
    const steps = [
      ['Clean', 'Raw data prepared into orders_clean_delivered.csv'],
      ['Store', 'MySQL database zippto_night_owl'],
      ['Query', 'Python, pandas and SQLAlchemy'],
      ['Analyse', 'Day/night economics, break-even and the A/B test'],
      ['Present', 'This Streamlit app (matching the React/Vite design)'],
    ];
    main.innerHTML = `
      <ol class="grid-5 steps">${{steps.map(([t, s], i) => `<li class="card"><span class="step-num">${{i + 1}}</span><h2 style="font-size:1rem;font-weight:500;">${{t}}</h2><p class="muted" style="font-size:0.875rem;margin-top:4px;">${{s}}</p></li>`).join('')}}</ol>
      <section class="card">
        <h2 class="panel-title">Reconciliation checks</h2>
        <p class="panel-note">Computed in your browser from the verified data snapshot.</p>
        ${{checks.map(([t, ok]) => `<p class="check-row"><span class="${{ok ? 'accent' : 'risk'}}" style="font-weight:700;">${{ok ? '✓' : '✕'}}</span>${{t}}</p>`).join('')}}
      </section>
      <section class="card">
        <h2 class="panel-title">What this dashboard reads</h2>
        <p style="font-size:0.875rem;max-width:42rem;margin-top:6px;line-height:1.55;">A static verified snapshot transcribed from the original Streamlit figures. It does not query MySQL live. Orders (${{n(brief.orders)}}) and riders (${{brief.riders}}) come from the project summary; the Streamlit source reports ${{n(m.delivered)}} delivered orders.</p>
      </section>`;
  }}
}}

// Scroll story
const story = document.getElementById('story');
const fit = story.querySelector('.stack-fit');
const layers = [...story.querySelectorAll('.layer')];
const lid = story.querySelector('.lid');
const frame = story.querySelector('.frame');
const reduce = matchMedia('(prefers-reduced-motion: reduce)');
const ease = (p, from, to) => {{
  const t = Math.min(1, Math.max(0, (p - from) / (to - from)));
  return t * t * (3 - 2 * t);
}};
let ticking = false;

function drawStory() {{
  ticking = false;
  if (story.hidden) return;
  if (reduce.matches) {{
    [fit, lid, ...layers].forEach(el => {{ el.style.transform = ''; el.style.opacity = ''; }});
    layers[4].inert = false;
    return;
  }}
  const box = story.getBoundingClientRect();
  const p = Math.min(1, Math.max(0, -box.top / (box.height - innerHeight)));
  const drop = ease(p, 0, 0.16);
  const tight = ease(p, 0.86, 0.95);
  const beats = [drop, ease(p, 0.2, 0.34), ease(p, 0.4, 0.54), ease(p, 0.6, 0.74), ease(p, 0.78, 0.88)];

  layers[0].style.transform = `translateY(${{(1 - drop) * -20}}px) rotate(${{(1 - drop) * -8}}deg)`;
  layers[0].style.opacity = 0.45 + 0.55 * drop;
  lid.style.transform = `rotateX(${{ease(p, 0.18, 0.28) * (1 - tight) * 70}}deg)`;

  let shown = layers[0].offsetHeight;
  layers.forEach((el, i) => {{
    if (!i) return;
    const t = beats[i];
    el.style.opacity = t;
    el.style.transform = `translateY(${{(1 - t) * -36 - tight * i * 10}}px) rotate(${{(1 - t) * 3}}deg)`;
    shown += (el.offsetTop + el.offsetHeight - shown) * t;
  }});
  shown -= tight * 40;
  frame.style.opacity = tight;
  layers[4].inert = beats[4] < 0.9;

  // Keep the growing stack centred, shrinking it on short screens (room left for the nav pill)
  const room = innerHeight - 110;
  const full = fit.offsetHeight;
  const scale = Math.min(1, room / full);
  const y = Math.max(0, (room - shown * scale) / 2);
  fit.style.transform = `translateY(${{y}}px) scale(${{scale}})`;
}}

function queueStory() {{
  if (!ticking) {{ ticking = true; requestAnimationFrame(drawStory); }}
}}
window.addEventListener('scroll', queueStory, {{ passive: true }});
window.addEventListener('resize', queueStory);
reduce.addEventListener('change', queueStory);
if (document.fonts) document.fonts.ready.then(queueStory);

document.getElementById('jumpBtn').addEventListener('click', () => {{
  const top = document.getElementById('filters').getBoundingClientRect().top + window.scrollY - 8;
  window.scrollTo({{ top, behavior: reduce.matches ? 'auto' : 'smooth' }});
}});

let timer = null;
function triggerRender() {{
  hideTip();
  story.hidden = state.tab !== 'overview';
  queueStory();
  renderNav();
  renderFilters();
  clearTimeout(timer);
  destroyCharts();
  document.getElementById('main').innerHTML = skeletonHtml();
  timer = setTimeout(renderBody, 320);
}}

const pillEl = document.getElementById('navPill');
pillEl.addEventListener('mouseenter', () => {{ state.open = true; renderNav(); }});
pillEl.addEventListener('mouseleave', () => {{ state.open = false; renderNav(); }});
document.getElementById('navToggle').addEventListener('click', () => {{ state.open = matchMedia('(hover: hover)').matches ? true : !state.open; renderNav(); }});
document.addEventListener('keydown', e => {{ if (e.key === 'Escape') {{ state.open = false; renderNav(); }} }});

triggerRender();
setTimeout(() => document.getElementById('boot').remove(), 700);
</script>
</body>
</html>
"""

if hasattr(st, "iframe"):
    st.iframe(HTML_TEMPLATE, height=900)
else:  # older Streamlit versions
    components.html(HTML_TEMPLATE, height=900, scrolling=True)