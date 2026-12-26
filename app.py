import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="Zippto Night Owl — Analytics Dashboard",
    page_icon="🦉",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# --- MINIMALIST STYLING ---
st.markdown(
    """
    <style>
        .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }
        div[data-testid="stMetric"] {
            background-color: #ffffff;
            border: 1px solid #e5e7eb;
            border-radius: 8px;
            padding: 12px 16px;
        }
        div[data-testid="stMetricLabel"] { color: #6b7280; font-size: 0.85rem; }
        div[data-testid="stMetricValue"] { color: #1f2937; font-size: 1.55rem; font-weight: 700; }
        .decision-card {
            background-color: #ffffff;
            border: 1px solid #e5e7eb;
            border-left: 4px solid #2E86AB;
            border-radius: 8px;
            padding: 16px 20px;
            margin-top: 6px;
        }
        .decision-card h4 { margin: 0 0 10px 0; color: #1f2937; }
        .decision-card ul { margin: 0; padding-left: 18px; color: #374151; line-height: 1.65; }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- VERIFIED DATA ---
city_df = pd.DataFrame(
    [
        {"city": "Bengaluru", "post_launch_gmv_m": 32.1, "actual_orders_sn": 45, "breakeven_orders_sn": 47, "night_cm_order": -1.77},
        {"city": "Mumbai", "post_launch_gmv_m": 29.2, "actual_orders_sn": 40, "breakeven_orders_sn": 48, "night_cm_order": -9.41},
        {"city": "Gurugram", "post_launch_gmv_m": 17.0, "actual_orders_sn": 23, "breakeven_orders_sn": 48, "night_cm_order": -50.65},
        {"city": "Hyderabad", "post_launch_gmv_m": 16.8, "actual_orders_sn": 23, "breakeven_orders_sn": 46, "night_cm_order": -52.14},
    ]
)

summary_df = pd.DataFrame(
    [
        {
            "Night (0=Day, 1=Night)": "0 (Day)",
            "Post-Launch Orders": "144,383",
            "AOV (GMV)": "₹575",
            "On-Time %": "66.58%",
            "Refund Rate %": "1.81%",
            "Avg Variable CM / Order": "₹97.17",
        },
        {
            "Night (0=Day, 1=Night)": "1 (Night)",
            "Post-Launch Orders": "29,343",
            "AOV (GMV)": "₹475",
            "On-Time %": "80.31%",
            "Refund Rate %": "2.72%",
            "Avg Variable CM / Order": "₹48.71",
        },
        {
            "Night (0=Day, 1=Night)": "Total / Blended",
            "Post-Launch Orders": "173,726",
            "AOV (GMV)": "₹558",
            "On-Time %": "68.90%",
            "Refund Rate %": "1.94%",
            "Avg Variable CM / Order": "₹88.99",
        },
    ]
)

ab_df = pd.DataFrame(
    [
        {"experiment_group": "free_delivery", "night_orders_per_user": 0.75, "color": "#27AE60"},
        {"experiment_group": "control", "night_orders_per_user": 0.65, "color": "#7F8C8D"},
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
    hourly["period"] = hourly["order_hour"].apply(lambda h: "Night (00:00–03:59)" if h < 4 else "Day (06:00–23:59)")
    return hourly

# --- HEADER & FILTER ---
col_title, col_filter = st.columns([4, 1])
with col_title:
    st.title("Zippto Night Owl — Executive Dashboard")
    st.caption("Sep 28 – Nov 22, 2026 | 316,981 Delivered Orders · 28 Dark Stores (16 Night-Enabled) · 42,000-User A/B Test")
with col_filter:
    selected_city = st.selectbox("Filter by City", ["All", "Bengaluru", "Mumbai", "Gurugram", "Hyderabad"])

filtered_city_df = city_df if selected_city == "All" else city_df[city_df["city"] == selected_city]

# --- TABS ---
tab1, tab2 = st.tabs(["Executive Overview", "City Break-Even & A/B Test"])

with tab1:
    # KPI Row
    k1, k2, k3, k4, k5, k6 = st.columns(6)
    k1.metric("Delivered Orders", "317K")
    k2.metric("On-Time %", "68.90%")
    k3.metric("Post-Launch Orders", "174K")
    k4.metric("Night CM / Order", "-₹21.52")
    k5.metric("Night Order Share", "16.89%")
    k6.metric("Net GMV (Post-Launch)", f"₹{filtered_city_df['post_launch_gmv_m'].sum():.1f}M")

    st.markdown("")
    left_col, right_col = st.columns([1.05, 1])

    with left_col:
        st.subheader("Day vs. Night Performance (Post-Launch)")
        st.dataframe(summary_df, use_container_width=True, hide_index=True)

        st.subheader("Net GMV (Post-Launch) by City")
        fig_gmv = px.bar(
            filtered_city_df.sort_values("post_launch_gmv_m", ascending=True),
            x="post_launch_gmv_m",
            y="city",
            orientation="h",
            text=filtered_city_df.sort_values("post_launch_gmv_m", ascending=True)["post_launch_gmv_m"].apply(lambda x: f"₹{x:.1f}M"),
            color_discrete_sequence=["#2E86AB"],
            labels={"post_launch_gmv_m": "Net GMV (₹ Millions)", "city": ""},
        )
        fig_gmv.update_traces(textposition="outside", cliponaxis=False)
        fig_gmv.update_layout(height=300, margin=dict(l=10, r=40, t=10, b=20), plot_bgcolor="white")
        st.plotly_chart(fig_gmv, use_container_width=True)

    with right_col:
        st.subheader("Post-Launch Orders and On-Time % by Hour")
        hourly_df = load_hourly_data(selected_city)
        if hourly_df is not None:
            fig_hourly = go.Figure()
            bar_colors = ["#2E86AB" if h < 4 else "#CBD5E1" for h in hourly_df["order_hour"]]
            fig_hourly.add_trace(
                go.Bar(
                    x=hourly_df["order_hour"],
                    y=hourly_df["orders"],
                    name="Post-Launch Orders",
                    marker_color=bar_colors,
                    yaxis="y1",
                )
            )
            fig_hourly.add_trace(
                go.Scatter(
                    x=hourly_df["order_hour"],
                    y=hourly_df["on_time_pct"],
                    name="On-Time %",
                    mode="lines+markers",
                    line=dict(color="#1E3A8A", width=2.5),
                    yaxis="y2",
                )
            )
            fig_hourly.update_layout(
                height=480,
                margin=dict(l=10, r=10, t=20, b=20),
                plot_bgcolor="white",
                xaxis=dict(title="Order Hour (IST)", dtick=2),
                yaxis=dict(title="Post-Launch Orders"),
                yaxis2=dict(title="On-Time %", overlaying="y", side="right", ticksuffix="%", range=[55, 90]),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            )
            st.plotly_chart(fig_hourly, use_container_width=True)
        else:
            st.info("Hourly chart loads from `data/processed/orders_clean_delivered.csv`. All summary KPIs above are active.")

with tab2:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Night Orders", "29,343")
    c2.metric("Night Fixed Store Cost", "₹2.06M")
    c3.metric("Actual Orders / Store-Night", "33")
    c4.metric("Break-Even Orders / Store-Night", "47")

    st.markdown("")
    mid_col, side_col = st.columns([1.2, 1])

    with mid_col:
        st.subheader("Night CM / Order by City")
        cm_plot_df = filtered_city_df.sort_values("night_cm_order", ascending=True).copy()
        cm_colors = ["#C0392B" if v < -20 else "#7F8C8D" for v in cm_plot_df["night_cm_order"]]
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
            height=260,
            margin=dict(l=10, r=40, t=10, b=20),
            plot_bgcolor="white",
            xaxis=dict(title="Night Contribution Margin / Order (₹)", range=[-65, 5]),
        )
        st.plotly_chart(fig_cm, use_container_width=True)

        st.subheader("Actual vs. Break-Even Orders / Store-Night")
        be_melt = filtered_city_df.melt(
            id_vars="city",
            value_vars=["actual_orders_sn", "breakeven_orders_sn"],
            var_name="Metric",
            value_name="Orders",
        )
        be_melt["Metric"] = be_melt["Metric"].map(
            {
                "actual_orders_sn": "Actual Orders / Store-Night",
                "breakeven_orders_sn": "Break-Even Orders / Store-Night",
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
                "Actual Orders / Store-Night": "#2E86AB",
                "Break-Even Orders / Store-Night": "#1E3A8A",
            },
            labels={"city": "", "Orders": "Orders / Store-Night"},
        )
        fig_be.update_traces(textposition="outside", cliponaxis=False)
        fig_be.update_layout(
            height=300,
            margin=dict(l=10, r=10, t=10, b=20),
            plot_bgcolor="white",
            yaxis=dict(range=[0, 58]),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, title=""),
        )
        st.plotly_chart(fig_be, use_container_width=True)

    with side_col:
        st.subheader("Night Orders per Assigned User (A/B Test)")
        fig_ab = px.bar(
            ab_df,
            x="experiment_group",
            y="night_orders_per_user",
            text="night_orders_per_user",
            color="experiment_group",
            color_discrete_map={"free_delivery": "#27AE60", "control": "#7F8C8D"},
            labels={"experiment_group": "", "night_orders_per_user": "Night Orders / Assigned User"},
        )
        fig_ab.update_traces(textposition="outside", width=0.45)
        fig_ab.update_layout(
            height=300,
            margin=dict(l=10, r=10, t=10, b=20),
            plot_bgcolor="white",
            showlegend=False,
            yaxis=dict(range=[0, 0.92]),
        )
        st.plotly_chart(fig_ab, use_container_width=True)

        st.markdown(
            """
            <div class="decision-card">
                <h4>Key Decisions</h4>
                <ul>
                    <li><b>Consolidate Gurugram &amp; Hyderabad</b> (4 &rarr; 2 night hubs each): cuts ~₹515K fixed store cost per 8-week cycle.</li>
                    <li><b>Hold pricing in Bengaluru &amp; Mumbai:</b> Bengaluru is only 1.6 orders/store-night from break-even.</li>
                    <li><b>Reject blanket free delivery:</b> +14.85% order lift (0.75 vs. 0.65), but <b>&minus;₹12.48 variable CM/user</b>.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown("---")
st.caption("Built by Riya Nigam · Python (pandas, SQLAlchemy) · MySQL 8.0 · Power BI · Streamlit")