import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="Zippto Night Owl 🦉 | Live Ops & Unit Economics",
    page_icon="🦉",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# --- GEN-Z QUICK-COMMERCE MAXIMALIST THEME ---
st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600;700&display=swap');

        /* Main Canvas */
        .stApp {
            background: radial-gradient(circle at 12% 8%, rgba(139, 92, 246, 0.22), transparent 36%),
                        radial-gradient(circle at 88% 12%, rgba(255, 46, 147, 0.16), transparent 32%),
                        radial-gradient(circle at 50% 90%, rgba(0, 245, 160, 0.10), transparent 40%),
                        #0B0D17;
            color: #F8FAFC;
            font-family: 'Inter', sans-serif;
        }
        .block-container {
            padding-top: 1.4rem;
            padding-bottom: 2.5rem;
            max-width: 1400px;
        }

        h1, h2, h3, h4 {
            font-family: 'Space Grotesk', sans-serif !important;
            letter-spacing: -0.02em;
        }

        /* Hero Banner */
        .hero-box {
            background: linear-gradient(125deg, #1B1035 0%, #2D124D 48%, #3B0B3F 100%);
            border: 2px solid #8B5CF6;
            box-shadow: 0 0 32px rgba(139, 92, 246, 0.28), 6px 6px 0px #FF2E93;
            border-radius: 18px;
            padding: 22px 28px;
            margin-bottom: 20px;
        }
        .brand-pill {
            display: inline-block;
            background: rgba(0, 245, 160, 0.15);
            color: #00F5A0;
            border: 1px solid #00F5A0;
            border-radius: 999px;
            padding: 4px 12px;
            font-size: 0.75rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            margin-bottom: 10px;
        }
        .hero-title {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 2.25rem;
            font-weight: 700;
            margin: 0;
            background: linear-gradient(90deg, #FFFFFF 0%, #E9D5FF 45%, #FF77B7 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .hero-sub {
            color: #CBD5E1;
            font-size: 0.96rem;
            margin-top: 6px;
            margin-bottom: 12px;
        }
        .tag-row {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
        }
        .hero-tag {
            background: rgba(255, 255, 255, 0.08);
            border: 1px solid rgba(255, 255, 255, 0.18);
            border-radius: 999px;
            padding: 4px 12px;
            font-size: 0.78rem;
            color: #E2E8F0;
            font-weight: 600;
        }

        /* Custom Maximalist KPI Cards */
        .kpi-card {
            background: rgba(22, 27, 46, 0.85);
            backdrop-filter: blur(12px);
            border: 1px solid rgba(148, 163, 184, 0.25);
            border-top: 4px solid var(--accent, #8B5CF6);
            border-radius: 14px;
            padding: 15px 16px;
            box-shadow: 0 8px 20px rgba(0, 0, 0, 0.35);
            transition: transform 0.15s ease;
            height: 100%;
        }
        .kpi-top {
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 0.76rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #94A3B8;
            margin-bottom: 6px;
        }
        .kpi-icon {
            font-size: 1.25rem;
        }
        .kpi-val {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 1.72rem;
            font-weight: 700;
            color: #FFFFFF;
            line-height: 1.15;
        }
        .kpi-delta {
            display: inline-block;
            margin-top: 7px;
            font-size: 0.73rem;
            font-weight: 600;
            padding: 2px 8px;
            border-radius: 999px;
            background: rgba(255, 255, 255, 0.08);
            color: var(--delta-color, #CBD5E1);
        }

        /* Section Containers */
        .section-head {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 1.18rem;
            font-weight: 700;
            color: #F8FAFC;
            margin: 14px 0 8px 0;
            display: flex;
            align-items: center;
            gap: 8px;
        }

        /* Decision / Verdict Cards */
        .verdict-grid {
            display: flex;
            flex-direction: column;
            gap: 12px;
            margin-top: 6px;
        }
        .verdict-card {
            background: rgba(22, 27, 46, 0.92);
            border: 1px solid rgba(148, 163, 184, 0.25);
            border-left: 5px solid var(--v-color, #00F5A0);
            border-radius: 12px;
            padding: 14px 16px;
        }
        .verdict-badge {
            display: inline-block;
            font-size: 0.7rem;
            font-weight: 800;
            letter-spacing: 0.07em;
            text-transform: uppercase;
            padding: 2px 9px;
            border-radius: 999px;
            margin-bottom: 6px;
            color: #0B0D17;
            background: var(--v-color, #00F5A0);
        }
        .verdict-title {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 1.0rem;
            font-weight: 700;
            color: #FFFFFF;
            margin: 0 0 4px 0;
        }
        .verdict-desc {
            font-size: 0.86rem;
            color: #CBD5E1;
            margin: 0;
            line-height: 1.45;
        }

        /* City Status Chips */
        .city-strip {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            margin-top: 10px;
        }
        .city-chip {
            flex: 1;
            min-width: 150px;
            background: rgba(22, 27, 46, 0.9);
            border: 1px solid rgba(255, 255, 255, 0.14);
            border-radius: 12px;
            padding: 10px 12px;
            font-size: 0.82rem;
        }

        /* Streamlit Tabs Styling */
        .stTabs [data-baseweb="tab-list"] {
            gap: 10px;
            background: transparent;
            border-bottom: 1px solid rgba(255, 255, 255, 0.12);
            padding-bottom: 6px;
        }
        .stTabs [data-baseweb="tab"] {
            background: rgba(22, 27, 46, 0.8);
            border: 1px solid rgba(148, 163, 184, 0.25);
            border-radius: 10px;
            padding: 8px 18px;
            color: #CBD5E1;
            font-family: 'Space Grotesk', sans-serif;
            font-weight: 600;
        }
        .stTabs [aria-selected="true"] {
            background: linear-gradient(90deg, #8B5CF6, #FF2E93) !important;
            border-color: transparent !important;
            color: #FFFFFF !important;
            box-shadow: 0 0 16px rgba(255, 46, 147, 0.35);
        }

        /* Selectbox label */
        div[data-testid="stSelectbox"] label p {
            color: #E2E8F0 !important;
            font-weight: 600 !important;
            font-size: 0.85rem !important;
        }

        /* Footer */
        .footer-bar {
            margin-top: 24px;
            padding: 14px 18px;
            border-radius: 12px;
            background: rgba(22, 27, 46, 0.65);
            border: 1px solid rgba(255, 255, 255, 0.1);
            display: flex;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 8px;
            font-size: 0.82rem;
            color: #94A3B8;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- HELPER FOR MAXIMALIST KPI CARDS ---
def render_kpi(col, title: str, value: str, icon: str, accent: str, delta: str, delta_color: str = "#E2E8F0"):
    col.markdown(
        f"""
        <div class="kpi-card" style="--accent: {accent}; --delta-color: {delta_color};">
            <div class="kpi-top">
                <span>{title}</span>
                <span class="kpi-icon">{icon}</span>
            </div>
            <div class="kpi-val">{value}</div>
            <div class="kpi-delta">{delta}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# --- VERIFIED DATA ---
city_df = pd.DataFrame(
    [
        {"city": "Bengaluru", "post_launch_gmv_m": 32.1, "actual_orders_sn": 45, "breakeven_orders_sn": 47, "night_cm_order": -1.77, "status": "🟢 Hold Pricing"},
        {"city": "Mumbai", "post_launch_gmv_m": 29.2, "actual_orders_sn": 40, "breakeven_orders_sn": 48, "night_cm_order": -9.41, "status": "🟡 Hold & Grow"},
        {"city": "Gurugram", "post_launch_gmv_m": 17.0, "actual_orders_sn": 23, "breakeven_orders_sn": 48, "night_cm_order": -50.65, "status": "🔴 Consolidate 4→2"},
        {"city": "Hyderabad", "post_launch_gmv_m": 16.8, "actual_orders_sn": 23, "breakeven_orders_sn": 46, "night_cm_order": -52.14, "status": "🔴 Consolidate 4→2"},
    ]
)

summary_df = pd.DataFrame(
    [
        {
            "Shift Window": "☀️ Day (is_night = 0)",
            "Post-Launch Orders": "144,383",
            "AOV (GMV)": "₹575",
            "On-Time %": "66.58%",
            "Refund Rate": "1.81%",
            "Var CM / Order": "₹97.17",
        },
        {
            "Shift Window": "🌙 Night (is_night = 1)",
            "Post-Launch Orders": "29,343",
            "AOV (GMV)": "₹475",
            "On-Time %": "80.31%",
            "Refund Rate": "2.72%",
            "Var CM / Order": "₹48.71",
        },
        {
            "Shift Window": "⚡ Blended Total",
            "Post-Launch Orders": "173,726",
            "AOV (GMV)": "₹558",
            "On-Time %": "68.90%",
            "Refund Rate": "1.94%",
            "Var CM / Order": "₹88.99",
        },
    ]
)

ab_df = pd.DataFrame(
    [
        {"experiment_group": "🎁 Free Delivery", "night_orders_per_user": 0.75},
        {"experiment_group": "⚖️ Control", "night_orders_per_user": 0.65},
    ]
)

@st.cache_data
def load_hourly_data(selected_city: str):
    """Loads hourly demand & SLA directly from processed CSV if available."""
    csv_path = Path(__file__).resolve().parent / "data" / "processed" / "orders_clean_delivered.csv"
    if not csv_path.exists():
        return None
    df = pd.read_csv(csv_path, usecols=lambda c: c in {"is_since_launch", "order_hour", "on_time", "city"})
    if "is_since_launch" in df.columns:
        df = df[df["is_since_launch"] == 1]
    if selected_city != "All" and "city" in df.columns:
        df = df[df["city"] == selected_city]
    if not {"order_hour", "on_time"}.issubset(df.columns) or df.empty:
        return None
    hourly = (
        df.groupby("order_hour", as_index=False)
        .agg(orders=("on_time", "count"), on_time_pct=("on_time", lambda s: s.mean() * 100))
        .sort_values("order_hour")
    )
    return hourly

# --- HERO HEADER ---
st.markdown(
    """
    <div class="hero-box">
        <div class="brand-pill">⚡ Zippto Night Ops Intelligence · Live Case Study</div>
        <div class="hero-title">🦉 Zippto Night Owl — Unit Economics & A/B Lab</div>
        <div class="hero-sub">Late-night dark store profitability, SLA velocity, and the real truth behind free-delivery promos.</div>
        <div class="tag-row">
            <span class="hero-tag">📦 316,981 Delivered Orders</span>
            <span class="hero-tag">🗓️ Sep 28 – Nov 22, 2026</span>
            <span class="hero-tag">🏪 28 Dark Stores (16 Night)</span>
            <span class="hero-tag">🧪 42,000-User A/B Test</span>
            <span class="hero-tag">💰 ₹515K / Cycle Savings Identified</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- TOP FILTER BAR ---
f_col1, f_col2 = st.columns([3.5, 1.2])
with f_col1:
    st.markdown(
        "<div style='padding-top:10px; color:#94A3B8; font-size:0.88rem;'>"
        "💡 <b>CFO TL;DR:</b> Night ops beat day SLA (<b>80.31%</b> vs 66.58%) but lose <b>−₹21.52/order</b>. "
        "Consolidate Gurugram &amp; Hyderabad (4→2 hubs) &amp; reject blanket free delivery.</div>",
        unsafe_allow_html=True,
    )
with f_col2:
    selected_city = st.selectbox("🏙️ Focus City", ["All", "Bengaluru", "Mumbai", "Gurugram", "Hyderabad"])

filtered_city_df = city_df if selected_city == "All" else city_df[city_df["city"] == selected_city]

# --- DARK PLOTLY LAYOUT DEFAULTS ---
DARK_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(18, 22, 39, 0.72)",
    font=dict(color="#E2E8F0", family="Inter, sans-serif"),
    margin=dict(l=14, r=28, t=22, b=20),
)

# --- TABS ---
tab1, tab2 = st.tabs(["⚡ Executive Overview", "🔥 City Break-Even & 🧪 A/B Verdict"])

with tab1:
    # KPI Row
    k1, k2, k3, k4, k5, k6 = st.columns(6)
    render_kpi(k1, "Delivered Orders", "317K", "📦", "#8B5CF6", "16-week total", "#C4B5FD")
    render_kpi(k2, "On-Time SLA", "68.90%", "⏱️", "#00F5A0", "Night hits 80.31% 🚀", "#00F5A0")
    render_kpi(k3, "Post-Launch", "174K", "🔥", "#38BDF8", "173,726 exact orders", "#7DD3FC")
    render_kpi(k4, "Night CM / Order", "−₹21.52", "💸", "#FF2E93", "After fixed store cost", "#FF77B7")
    render_kpi(k5, "Night Share", "16.89%", "🌙", "#FFB800", "29,343 night orders", "#FCD34D")
    render_kpi(
        k6,
        "Net GMV",
        f"₹{filtered_city_df['post_launch_gmv_m'].sum():.1f}M",
        "💎",
        "#A855F7",
        f"Scope: {selected_city}",
        "#D8B4FE",
    )

    st.markdown("")
    left_col, right_col = st.columns([1.05, 1])

    with left_col:
        st.markdown('<div class="section-head">⚔️ Day vs. Night Showdown (Post-Launch)</div>', unsafe_allow_html=True)
        st.dataframe(summary_df, use_container_width=True, hide_index=True)

        st.markdown('<div class="section-head">🏙️ Net GMV (Post-Launch) by City</div>', unsafe_allow_html=True)
        gmv_sorted = filtered_city_df.sort_values("post_launch_gmv_m", ascending=True)
        fig_gmv = go.Figure(
            go.Bar(
                x=gmv_sorted["post_launch_gmv_m"],
                y=gmv_sorted["city"],
                orientation="h",
                text=gmv_sorted["post_launch_gmv_m"].apply(lambda x: f"₹{x:.1f}M"),
                textposition="outside",
                cliponaxis=False,
                marker=dict(
                    color=["#FF2E93", "#8B5CF6", "#38BDF8", "#00F5A0"][-len(gmv_sorted):],
                    line=dict(color="rgba(255,255,255,0.2)", width=1),
                ),
            )
        )
        fig_gmv.update_layout(
            **DARK_LAYOUT,
            height=300,
            xaxis=dict(title="Net GMV (₹ Millions)", gridcolor="rgba(148,163,184,0.12)", range=[0, 40]),
            yaxis=dict(title=""),
        )
        st.plotly_chart(fig_gmv, use_container_width=True)

    with right_col:
        st.markdown('<div class="section-head">📈 Hourly Orders vs. On-Time SLA %</div>', unsafe_allow_html=True)
        hourly_df = load_hourly_data(selected_city)
        if hourly_df is not None:
            fig_hourly = go.Figure()
            bar_colors = ["#FF2E93" if h < 4 else "#8B5CF6" for h in hourly_df["order_hour"]]
            fig_hourly.add_trace(
                go.Bar(
                    x=hourly_df["order_hour"],
                    y=hourly_df["orders"],
                    name="Post-Launch Orders",
                    marker=dict(color=bar_colors, opacity=0.9),
                    yaxis="y1",
                )
            )
            fig_hourly.add_trace(
                go.Scatter(
                    x=hourly_df["order_hour"],
                    y=hourly_df["on_time_pct"],
                    name="On-Time %",
                    mode="lines+markers",
                    line=dict(color="#00F5A0", width=3),
                    marker=dict(size=7, color="#00F5A0"),
                    yaxis="y2",
                )
            )
            fig_hourly.update_layout(
                **DARK_LAYOUT,
                height=465,
                xaxis=dict(title="Order Hour (IST) · Pink = Night (00–03)", dtick=2, gridcolor="rgba(148,163,184,0.12)"),
                yaxis=dict(title="Post-Launch Orders", gridcolor="rgba(148,163,184,0.12)"),
                yaxis2=dict(title="On-Time %", overlaying="y", side="right", ticksuffix="%", range=[55, 92], showgrid=False),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            )
            st.plotly_chart(fig_hourly, use_container_width=True)
        else:
            st.info("📂 Hourly chart loads live from `data/processed/orders_clean_delivered.csv`. All KPIs and city charts above are active.")

    # Quick City Status Strip
    st.markdown('<div class="section-head">🗺️ City Vibe Check</div>', unsafe_allow_html=True)
    chip_html = '<div class="city-strip">'
    for _, row in filtered_city_df.iterrows():
        chip_html += (
            f'<div class="city-chip">'
            f'<div style="font-weight:700; color:#FFF;">{row["city"]}</div>'
            f'<div style="color:#94A3B8; margin:2px 0;">{row["actual_orders_sn"]} / {row["breakeven_orders_sn"]} orders/night</div>'
            f'<div style="font-weight:600; color:#E2E8F0;">{row["status"]}</div>'
            f'</div>'
        )
    chip_html += '</div>'
    st.markdown(chip_html, unsafe_allow_html=True)

with tab2:
    c1, c2, c3, c4 = st.columns(4)
    render_kpi(c1, "Night Orders", "29,343", "🌙", "#8B5CF6", "Post-launch night vol", "#C4B5FD")
    render_kpi(c2, "Fixed Store Cost", "₹2.06M", "🏪", "#FF2E93", "₹2,300 / store-night", "#FF77B7")
    render_kpi(c3, "Actual / Store-Night", "33", "📉", "#FFB800", "Network average", "#FCD34D")
    render_kpi(c4, "Break-Even Target", "47", "🎯", "#00F5A0", "Gap: −14 orders/night", "#00F5A0")

    st.markdown("")
    mid_col, side_col = st.columns([1.22, 1])

    with mid_col:
        st.markdown('<div class="section-head">💸 Night CM / Order by City</div>', unsafe_allow_html=True)
        cm_plot_df = filtered_city_df.sort_values("night_cm_order", ascending=True).copy()
        cm_colors = ["#FF2E93" if v < -20 else "#00F5A0" if v > -5 else "#FFB800" for v in cm_plot_df["night_cm_order"]]
        fig_cm = go.Figure(
            go.Bar(
                x=cm_plot_df["night_cm_order"],
                y=cm_plot_df["city"],
                orientation="h",
                marker_color=cm_colors,
                text=[f"₹{v:.2f}" for v in cm_plot_df["night_cm_order"]],
                textposition="outside",
                cliponaxis=False,
            )
        )
        fig_cm.update_layout(
            **DARK_LAYOUT,
            height=260,
            xaxis=dict(title="Net Night Contribution Margin / Order (₹)", range=[-66, 6], gridcolor="rgba(148,163,184,0.12)"),
            yaxis=dict(title=""),
        )
        st.plotly_chart(fig_cm, use_container_width=True)

        st.markdown('<div class="section-head">🎯 Actual vs. Break-Even Orders / Store-Night</div>', unsafe_allow_html=True)
        be_melt = filtered_city_df.melt(
            id_vars="city",
            value_vars=["actual_orders_sn", "breakeven_orders_sn"],
            var_name="Metric",
            value_name="Orders",
        )
        be_melt["Metric"] = be_melt["Metric"].map(
            {
                "actual_orders_sn": "Actual Orders / Store-Night",
                "breakeven_orders_sn": "Break-Even Target",
            }
        )
        fig_be = px.bar(
            be_melt,
            x="city",
            y="Orders",
            color="Metric",
            barmode="group",
            text="Orders",
            color_discrete_map={
                "Actual Orders / Store-Night": "#FF2E93",
                "Break-Even Target": "#8B5CF6",
            },
            labels={"city": "", "Orders": "Orders / Store-Night"},
        )
        fig_be.update_traces(textposition="outside", cliponaxis=False)
        fig_be.update_layout(
            **DARK_LAYOUT,
            height=300,
            yaxis=dict(range=[0, 58], gridcolor="rgba(148,163,184,0.12)"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, title=""),
        )
        st.plotly_chart(fig_be, use_container_width=True)

    with side_col:
        st.markdown('<div class="section-head">🧪 Free-Delivery A/B Test (42K Users)</div>', unsafe_allow_html=True)
        fig_ab = px.bar(
            ab_df,
            x="experiment_group",
            y="night_orders_per_user",
            text="night_orders_per_user",
            color="experiment_group",
            color_discrete_map={"🎁 Free Delivery": "#00F5A0", "⚖️ Control": "#64748B"},
            labels={"experiment_group": "", "night_orders_per_user": "Night Orders / Assigned User"},
        )
        fig_ab.update_traces(textposition="outside", width=0.45)
        fig_ab.update_layout(
            **DARK_LAYOUT,
            height=290,
            showlegend=False,
            yaxis=dict(range=[0, 0.94], gridcolor="rgba(148,163,184,0.12)"),
        )
        st.plotly_chart(fig_ab, use_container_width=True)

        st.markdown('<div class="section-head">🚀 Executive Verdict</div>', unsafe_allow_html=True)
        st.markdown(
            """
            <div class="verdict-grid">
                <div class="verdict-card" style="--v-color: #FF2E93;">
                    <div class="verdict-badge">Action 01 · Cut Burn</div>
                    <div class="verdict-title">🏭 Consolidate Gurugram &amp; Hyderabad (4 → 2 hubs)</div>
                    <div class="verdict-desc">Running at ~50% break-even volume. Cutting duplicate night hubs saves <b>~₹515K per 8-week cycle</b>.</div>
                </div>
                <div class="verdict-card" style="--v-color: #00F5A0;">
                    <div class="verdict-badge">Action 02 · Hold &amp; Scale</div>
                    <div class="verdict-title">📍 Keep Pricing in Bengaluru &amp; Mumbai</div>
                    <div class="verdict-desc">Bengaluru (<b>−₹1.77/order</b>) is literally <b>1.6 orders/store-night</b> away from profitability without discounting.</div>
                </div>
                <div class="verdict-card" style="--v-color: #FFB800;">
                    <div class="verdict-badge">Action 03 · Kill Promo</div>
                    <div class="verdict-title">🛑 Reject Blanket Free Delivery</div>
                    <div class="verdict-desc">Drove <b>+14.85% order lift</b> (0.75 vs. 0.65), but destroyed <b>−₹12.48 variable CM/user</b>. Only test min-cart offers.</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

# --- FOOTER ---
st.markdown(
    """
    <div class="footer-bar">
        <span>🦉 <b>Zippto Night Owl</b> · Built by Riya Nigam</span>
        <span>🐍 Python (pandas, SQLAlchemy) · 🐬 MySQL 8.0 · 📊 Power BI · ⚡ Streamlit</span>
    </div>
    """,
    unsafe_allow_html=True,
)