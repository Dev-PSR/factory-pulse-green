import os

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from databricks import sql

st.set_page_config(
    page_title="Factory Pulse",
    page_icon="FP",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.html("""
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
<style>
    :root {
        --bg-base: #090b10;
        --bg-surface: #111318;
        --bg-elevated: #181b24;
        --bg-hover: #1f2330;
        --border: rgba(255,255,255,0.04);
        --border-active: rgba(99,102,241,0.5);
        --text-1: #eef0f4;
        --text-2: #a3adc2;
        --text-3: #5c6a82;
        --indigo: #6366f1;
        --red: #f43f5e;
        --amber: #eab308;
        --green: #22c55e;
        --cyan: #06b6d4;
    }

    * { font-family: 'Inter', sans-serif !important; }

    .stApp { background: var(--bg-base); color: var(--text-1); }
    header[data-testid="stHeader"] { display: none !important; }
    .block-container { padding: 0 2rem 3rem 2rem !important; max-width: 1500px; }
    h1, h2, h3, h4 { color: var(--text-1) !important; font-weight: 700 !important; }

    .topbar {
        display: flex; align-items: center; justify-content: space-between;
        padding: 16px 0; margin-bottom: 28px;
        border-bottom: 1px solid var(--border);
    }
    .topbar-brand {
        font-size: 1.4rem; font-weight: 800; color: var(--text-1);
        letter-spacing: -0.04em;
    }
    .topbar-brand span { color: var(--indigo); }
    .topbar-status {
        display: flex; align-items: center; gap: 8px;
        font-size: 0.8rem; color: var(--text-3); font-weight: 500;
    }
    .topbar-dot {
        width: 8px; height: 8px; border-radius: 50%;
        background: var(--green); animation: glow 2s ease-in-out infinite;
    }
    @keyframes glow { 0%,100% { box-shadow: 0 0 4px var(--green); } 50% { box-shadow: 0 0 12px var(--green); } }

    .kpi-strip {
        display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px;
        margin-bottom: 32px;
    }
    .kpi-box {
        background: var(--bg-surface); border: 1px solid var(--border);
        border-radius: 12px; padding: 20px;
    }
    .kpi-label {
        font-size: 0.7rem; color: var(--text-3); text-transform: uppercase;
        letter-spacing: 0.08em; font-weight: 600; margin-bottom: 8px;
    }
    .kpi-value {
        font-size: 1.8rem; font-weight: 800; color: var(--text-1);
        letter-spacing: -0.03em;
    }
    .kpi-sub { font-size: 0.75rem; color: var(--text-3); margin-top: 4px; }

    .primary-card {
        background: var(--bg-surface); border: 1px solid var(--border);
        border-radius: 14px; padding: 0; overflow: hidden; margin-bottom: 24px;
    }
    .primary-accent { height: 3px; }
    .primary-accent.critical { background: linear-gradient(90deg, var(--red), #fb923c); }
    .primary-accent.warning { background: linear-gradient(90deg, var(--amber), #f97316); }
    .primary-accent.monitor { background: linear-gradient(90deg, var(--indigo), var(--cyan)); }
    .primary-accent.active { background: linear-gradient(90deg, var(--green), #4ade80); }

    .primary-body { padding: 28px 32px; }
    .primary-header {
        display: flex; justify-content: space-between; align-items: flex-start;
        margin-bottom: 20px;
    }
    .primary-machine {
        font-size: 2.2rem; font-weight: 900; color: var(--text-1);
        letter-spacing: -0.04em; line-height: 1;
    }
    .primary-machine-sub {
        font-size: 0.8rem; color: var(--text-3); font-weight: 500; margin-top: 6px;
    }

    .tag {
        font-size: 0.72rem; font-weight: 700; padding: 5px 12px;
        border-radius: 6px; text-transform: uppercase; letter-spacing: 0.06em;
    }
    .tag-critical { background: rgba(244,63,94,0.12); color: var(--red); }
    .tag-warning { background: rgba(234,179,8,0.12); color: var(--amber); }
    .tag-monitor { background: rgba(99,102,241,0.12); color: var(--indigo); }
    .tag-active { background: rgba(34,197,94,0.12); color: var(--green); }

    .primary-directive {
        font-size: 1.3rem; font-weight: 600; color: var(--text-1);
        margin-bottom: 24px; line-height: 1.5;
    }

    .sensor-grid {
        display: grid; grid-template-columns: repeat(4, 1fr); gap: 1px;
        background: var(--border); border-radius: 10px; overflow: hidden;
    }
    .sensor-cell { background: var(--bg-base); padding: 16px 20px; }
    .sensor-label {
        font-size: 0.65rem; color: var(--text-3); text-transform: uppercase;
        letter-spacing: 0.1em; font-weight: 600; margin-bottom: 6px;
    }
    .sensor-val { font-size: 1.15rem; font-weight: 700; color: var(--text-2); }
    .sensor-val.warn { color: var(--amber); }
    .sensor-val.danger { color: var(--red); }

    .q-card {
        background: var(--bg-surface); border: 1px solid var(--border);
        border-radius: 12px; overflow: hidden; height: 100%;
        transition: border-color 0.15s ease;
    }
    .q-card:hover { border-color: var(--border-active); }
    .q-accent { height: 2px; }
    .q-body { padding: 18px 20px; }
    .q-machine {
        font-size: 1.15rem; font-weight: 800; color: var(--text-1); margin-bottom: 4px;
    }
    .q-tag { font-size: 0.7rem; font-weight: 700; margin-bottom: 10px; }
    .q-desc { font-size: 0.82rem; color: var(--text-3); line-height: 1.5; }

    button[data-baseweb="tab"] {
        color: var(--text-3) !important; font-weight: 600 !important; font-size: 0.88rem !important;
    }
    button[aria-selected="true"][data-baseweb="tab"] { color: var(--text-1) !important; }
    div[data-baseweb="tab-highlight"] { background-color: var(--indigo) !important; }
    div[data-baseweb="tab-border"] { background-color: var(--border) !important; }

    button[data-testid="baseButton-primary"] {
        background: linear-gradient(135deg, var(--indigo), #818cf8) !important;
        color: white !important; font-weight: 600 !important; height: 48px !important;
        border-radius: 10px !important; border: none !important; font-size: 0.9rem !important;
    }
    button[data-testid="baseButton-secondary"] {
        background: var(--bg-elevated) !important; color: var(--text-2) !important;
        border: 1px solid var(--border) !important; font-weight: 600 !important;
        height: 48px !important; border-radius: 10px !important; font-size: 0.9rem !important;
    }

    div[data-testid="stMetricValue"] { color: var(--text-1); font-weight: 700; }
    div[data-testid="stMetricLabel"] {
        color: var(--text-3); font-size: 0.75rem; text-transform: uppercase;
        letter-spacing: 0.06em; font-weight: 600;
    }

    .section-title {
        font-size: 0.75rem; color: var(--text-3); text-transform: uppercase;
        letter-spacing: 0.1em; font-weight: 700; margin-bottom: 16px;
    }
</style>
""")

if "acknowledged_job" not in st.session_state:
    st.session_state.acknowledged_job = None
if "completed_jobs" not in st.session_state:
    st.session_state.completed_jobs = []


@st.cache_data(ttl=15)
def fetch_all_data():
    host = os.getenv("DATABRICKS_HOST")
    token = os.getenv("DATABRICKS_TOKEN")
    warehouse_id = os.getenv("DATABRICKS_WAREHOUSE_ID")
    http_path = os.getenv("DATABRICKS_SQL_HTTP_PATH")

    if not http_path and warehouse_id:
        http_path = f"/sql/1.0/warehouses/{warehouse_id}"

    if not (host and token and http_path):
        return None, None, None, None, "Databricks connection settings are missing."

    try:
        conn = sql.connect(server_hostname=host, http_path=http_path, access_token=token)
        df_pred = pd.read_sql(
            "SELECT machine_id, failure_risk, priority_score, recommended_action, remaining_life, avg_efficiency "
            "FROM uw_team_b.default.machine_maintenance_predictions",
            conn,
        )
        df_health = pd.read_sql(
            "SELECT machine_id, avg_vibration, avg_temperature, avg_efficiency, avg_remaining_life "
            "FROM uw_team_b.default.machine_health_summary",
            conn,
        )
        df_waste = pd.read_sql(
            "SELECT machine_id, wasted_energy_kwh FROM uw_team_b.default.energy_waste_ranking",
            conn,
        )
        try:
            df_kpi = pd.read_sql("SELECT * FROM uw_team_b.default.factory_overview_kpis", conn)
        except Exception:
            df_kpi = pd.DataFrame()
        conn.close()
        return df_pred, df_health, df_waste, df_kpi, None
    except Exception as exc:
        return None, None, None, None, str(exc)


def build_master(df_pred, df_health, df_waste):
    df = df_pred.merge(df_health, on="machine_id", how="left", suffixes=("", "_health"))
    df = df.merge(df_waste, on="machine_id", how="left")
    return df.sort_values(by=["priority_score", "failure_risk"], ascending=[False, False])


def urgency(priority_score):
    if priority_score >= 80:
        return "CRITICAL", "critical"
    if priority_score >= 50:
        return "WARNING", "warning"
    return "MONITOR", "monitor"


def sensor_cls(val, warn_thresh, danger_thresh, invert=False):
    if pd.isna(val):
        return ""
    if invert:
        return "danger" if val < danger_thresh else ("warn" if val < warn_thresh else "")
    return "danger" if val > danger_thresh else ("warn" if val > warn_thresh else "")


df_pred, df_health, df_waste, df_kpi, error_msg = fetch_all_data()
if error_msg:
    st.error("Connection error")
    st.code(error_msg)
    st.stop()

df_master = build_master(df_pred, df_health, df_waste)
df_queue = df_master[~df_master["machine_id"].isin(st.session_state.completed_jobs)].copy()

total_machines = len(df_master)
critical_count = len(df_master[df_master["priority_score"] >= 80])
st.html(f"""
<div class="topbar">
    <div class="topbar-brand">Factory<span>Pulse</span></div>
    <div class="topbar-status">
        <div class="topbar-dot"></div>
        Live feed | {total_machines} machines tracked | {critical_count} need immediate attention
    </div>
</div>
""")

avg_risk = df_master["failure_risk"].mean() * 100
avg_eff = df_master["avg_efficiency"].mean() if "avg_efficiency" in df_master.columns else 0
total_waste = df_master["wasted_energy_kwh"].sum() if "wasted_energy_kwh" in df_master.columns else 0
avg_life = df_master["remaining_life"].mean() if "remaining_life" in df_master.columns else 0

st.html(f"""
<div class="kpi-strip">
    <div class="kpi-box">
        <div class="kpi-label">Average Failure Risk</div>
        <div class="kpi-value">{avg_risk:.1f}%</div>
        <div class="kpi-sub">based on {total_machines} machines</div>
    </div>
    <div class="kpi-box">
        <div class="kpi-label">Average Efficiency</div>
        <div class="kpi-value">{avg_eff:.1f}%</div>
        <div class="kpi-sub">target is 85%</div>
    </div>
    <div class="kpi-box">
        <div class="kpi-label">Energy Waste</div>
        <div class="kpi-value">{total_waste:,.0f} <span style="font-size:0.9rem;font-weight:500;color:var(--text-3)">kWh</span></div>
        <div class="kpi-sub">combined across the fleet</div>
    </div>
    <div class="kpi-box">
        <div class="kpi-label">Average Time Left</div>
        <div class="kpi-value">{avg_life:.0f} <span style="font-size:0.9rem;font-weight:500;color:var(--text-3)">days</span></div>
        <div class="kpi-sub">estimated from current trends</div>
    </div>
</div>
""")

tab_dispatch, tab_fleet, tab_analytics = st.tabs(["Dispatch", "Fleet", "Trends"])

with tab_dispatch:
    if df_queue.empty:
        st.success("No open jobs right now.")
        if st.button("Reopen all jobs", use_container_width=True):
            st.session_state.completed_jobs = []
            st.cache_data.clear()
            st.rerun()
        st.stop()

    hero = df_queue.iloc[0]
    hid = hero["machine_id"]
    u_text, u_cls = urgency(hero["priority_score"])
    days = f"{hero['remaining_life']:.0f}" if pd.notna(hero["remaining_life"]) else "--"

    vib = hero.get("avg_vibration")
    tmp = hero.get("avg_temperature")
    eff = hero.get("avg_efficiency") or hero.get("avg_efficiency_health")

    vib_c = sensor_cls(vib, 7, 12)
    tmp_c = sensor_cls(tmp, 70, 90)
    eff_c = sensor_cls(eff, 80, 60, invert=True)

    is_active = st.session_state.acknowledged_job == hid
    card_cls = "active" if is_active else u_cls
    tag_text = "In Progress" if is_active else f"{u_text} | {hero['priority_score']}/100"

    st.html(f"""
    <div class="primary-card">
        <div class="primary-accent {card_cls}"></div>
        <div class="primary-body">
            <div class="primary-header">
                <div>
                    <div class="primary-machine">{hid}</div>
                    <div class="primary-machine-sub">Priority {hero['priority_score']}/100 | About {days} days left</div>
                </div>
                <div class="tag tag-{card_cls}">{tag_text}</div>
            </div>
            <div class="primary-directive">{hero['recommended_action']}</div>
            <div class="sensor-grid">
                <div class="sensor-cell">
                    <div class="sensor-label">Failure Risk</div>
                    <div class="sensor-val warn">{hero['failure_risk'] * 100:.1f}%</div>
                </div>
                <div class="sensor-cell">
                    <div class="sensor-label">Vibration</div>
                    <div class="sensor-val {vib_c}">{f'{vib:.1f} mm/s' if pd.notna(vib) else '--'}</div>
                </div>
                <div class="sensor-cell">
                    <div class="sensor-label">Temperature</div>
                    <div class="sensor-val {tmp_c}">{f'{tmp:.1f} deg C' if pd.notna(tmp) else '--'}</div>
                </div>
                <div class="sensor-cell">
                    <div class="sensor-label">Efficiency</div>
                    <div class="sensor-val {eff_c}">{f'{eff:.1f}%' if pd.notna(eff) else '--'}</div>
                </div>
            </div>
        </div>
    </div>
    """)

    if is_active:
        if st.button("Mark job complete", use_container_width=True, type="primary"):
            st.session_state.completed_jobs.append(hid)
            st.session_state.acknowledged_job = None
            st.rerun()
    else:
        if st.button("Start this job", use_container_width=True, type="primary"):
            st.session_state.acknowledged_job = hid
            st.rerun()

    if len(df_queue) > 1:
        st.html('<div class="section-title" style="margin-top:32px;">Up Next</div>')
        on_deck = df_queue.iloc[1:4]
        cols = st.columns(len(on_deck))
        for i, (_, row) in enumerate(on_deck.iterrows()):
            lbl, cls = urgency(row["priority_score"])
            with cols[i]:
                st.html(f"""
                <div class="q-card">
                    <div class="q-accent {'primary-accent ' + cls}"></div>
                    <div class="q-body">
                        <div class="q-machine">{row['machine_id']}</div>
                        <div class="q-tag" style="color: var(--{'red' if cls == 'critical' else 'amber' if cls == 'warning' else 'indigo'});">{lbl} | {row['priority_score']}/100</div>
                        <div class="q-desc">{row['recommended_action']}</div>
                    </div>
                </div>
                """)

with tab_fleet:
    st.html('<div class="section-title">Fleet Status</div>')

    if df_kpi is not None and not df_kpi.empty:
        kpi_cols = st.columns(min(len(df_kpi.columns), 5))
        for i, col_name in enumerate(df_kpi.columns[:5]):
            val = df_kpi.iloc[0][col_name]
            if pd.api.types.is_numeric_dtype(type(val)):
                if "eff" in col_name.lower() or "pct" in col_name.lower() or "rate" in col_name.lower():
                    val_str = f"{val:.1f}%"
                else:
                    val_str = f"{val:,.0f}"
            else:
                val_str = str(val)
            kpi_cols[i].metric(col_name.replace("_", " ").title(), val_str)
        st.markdown("---")

    fleet = df_master[
        [
            "machine_id",
            "priority_score",
            "failure_risk",
            "remaining_life",
            "avg_vibration",
            "avg_temperature",
            "wasted_energy_kwh",
            "recommended_action",
        ]
    ].copy()
    fleet["failure_risk"] = (fleet["failure_risk"] * 100).round(1)
    fleet.columns = [
        "Machine",
        "Priority",
        "Risk %",
        "Days Left",
        "Vibration",
        "Temp (deg C)",
        "Waste (kWh)",
        "Next Step",
    ]

    st.dataframe(
        fleet,
        use_container_width=True,
        hide_index=True,
        height=500,
        column_config={
            "Priority": st.column_config.NumberColumn(format="%d"),
            "Risk %": st.column_config.ProgressColumn("Risk %", min_value=0, max_value=100, format="%.1f%%"),
            "Days Left": st.column_config.NumberColumn(format="%d"),
            "Vibration": st.column_config.NumberColumn(format="%.1f"),
            "Temp (deg C)": st.column_config.NumberColumn(format="%.1f"),
            "Waste (kWh)": st.column_config.NumberColumn(format="%.1f"),
            "Next Step": st.column_config.TextColumn(width="large"),
        },
    )

with tab_analytics:
    plotly_theme = dict(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#8892a4", family="Inter", size=12),
        margin=dict(l=8, r=8, t=44, b=8),
        height=400,
        xaxis=dict(gridcolor="rgba(255,255,255,0.07)", zerolinecolor="rgba(255,255,255,0.07)"),
        yaxis=dict(gridcolor="rgba(255,255,255,0.07)", zerolinecolor="rgba(255,255,255,0.07)"),
    )

    st.html('<div class="section-title">Fleet Snapshot</div>')
    g1, g2, g3 = st.columns(3)

    gauge_layout = dict(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color="#8892a4"),
        height=280,
        margin=dict(l=30, r=30, t=50, b=30),
    )
    gauge_domain = {"x": [0.05, 0.95], "y": [0.22, 1]}

    with g1:
        fig = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=avg_risk,
                domain=gauge_domain,
                title={"text": "Average Risk", "font": {"size": 14, "color": "#8892a4"}},
                number={"font": {"size": 34, "color": "#eef0f4"}, "suffix": "%"},
                gauge={
                    "axis": {"range": [0, 100], "tickcolor": "#4a5068", "tickfont": {"color": "#8892a4", "size": 11}},
                    "bar": {"color": "#f43f5e", "thickness": 0.25},
                    "bgcolor": "#252836",
                    "borderwidth": 0,
                    "steps": [
                        {"range": [0, 40], "color": "#1a2e1f"},
                        {"range": [40, 70], "color": "#2e2a16"},
                        {"range": [70, 100], "color": "#2e1a1e"},
                    ],
                },
            )
        )
        fig.update_layout(**gauge_layout)
        st.plotly_chart(fig, use_container_width=True)

    with g2:
        fig = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=avg_eff,
                domain=gauge_domain,
                title={"text": "Average Efficiency", "font": {"size": 14, "color": "#8892a4"}},
                number={"font": {"size": 34, "color": "#eef0f4"}, "suffix": "%"},
                gauge={
                    "axis": {"range": [0, 100], "tickcolor": "#4a5068", "tickfont": {"color": "#8892a4", "size": 11}},
                    "bar": {"color": "#6366f1", "thickness": 0.25},
                    "bgcolor": "#252836",
                    "borderwidth": 0,
                    "steps": [
                        {"range": [0, 60], "color": "#2e1a1e"},
                        {"range": [60, 85], "color": "#2e2a16"},
                        {"range": [85, 100], "color": "#1a2e1f"},
                    ],
                },
            )
        )
        fig.update_layout(**gauge_layout)
        st.plotly_chart(fig, use_container_width=True)

    with g3:
        fig = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=avg_life,
                domain=gauge_domain,
                title={"text": "Average Days Left", "font": {"size": 14, "color": "#8892a4"}},
                number={"font": {"size": 34, "color": "#eef0f4"}},
                gauge={
                    "axis": {"range": [0, max(200, avg_life * 2)], "tickcolor": "#4a5068", "tickfont": {"color": "#8892a4", "size": 11}},
                    "bar": {"color": "#06b6d4", "thickness": 0.25},
                    "bgcolor": "#252836",
                    "borderwidth": 0,
                },
            )
        )
        fig.update_layout(**gauge_layout)
        st.plotly_chart(fig, use_container_width=True)

    st.html('<div class="section-title" style="margin-top:8px;">Where To Look Next</div>')
    col1, col2 = st.columns(2)

    with col1:
        waste_data = df_master.dropna(subset=["wasted_energy_kwh"]).nlargest(10, "wasted_energy_kwh")
        if not waste_data.empty:
            fig = px.bar(
                waste_data.sort_values("wasted_energy_kwh"),
                x="wasted_energy_kwh",
                y="machine_id",
                orientation="h",
                title="Machines Wasting the Most Energy",
                color="failure_risk",
                color_continuous_scale=["#2a2e44", "#818cf8", "#f43f5e"],
            )
            fig.update_layout(**plotly_theme, coloraxis_showscale=False)
            fig.update_traces(marker_line_width=0)
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        scatter_data = df_master.dropna(subset=["avg_temperature", "avg_vibration"])
        if not scatter_data.empty:
            fig2 = px.scatter(
                scatter_data,
                x="avg_temperature",
                y="avg_vibration",
                color="priority_score",
                size="failure_risk",
                hover_name="machine_id",
                title="Temperature vs Vibration",
                color_continuous_scale=["#6366f1", "#eab308", "#f43f5e"],
            )
            fig2.update_layout(**plotly_theme)
            st.plotly_chart(fig2, use_container_width=True)

    fig3 = px.histogram(
        df_master,
        x="failure_risk",
        nbins=20,
        title="Risk Across the Fleet",
        color_discrete_sequence=["#6366f1"],
    )
    fig3.update_layout(**{**plotly_theme, "height": 280})
    fig3.update_traces(marker_line_width=0)
    st.plotly_chart(fig3, use_container_width=True)
