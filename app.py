import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings

warnings.filterwarnings("ignore")

# ─────────────────────────────────────────────
# Page Config
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="UPI Transaction Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# Custom CSS — Dark premium theme
# ─────────────────────────────────────────────
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* ── Main background ── */
    .stApp {
        background: #f0f4f8;
        color: #1e293b;
    }

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {
        background: #ffffff;
        border-right: 1px solid #e2e8f0;
    }
    [data-testid="stSidebar"] .stMarkdown h1,
    [data-testid="stSidebar"] .stMarkdown h2,
    [data-testid="stSidebar"] .stMarkdown h3 {
        color: #3b82f6;
    }

    /* ── KPI cards ── */
    .kpi-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 16px;
        padding: 24px 20px;
        text-align: center;
        box-shadow: 0 2px 12px rgba(59,130,246,0.08);
        transition: transform 0.25s ease, box-shadow 0.25s ease;
    }
    .kpi-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 32px rgba(59,130,246,0.18);
    }
    .kpi-value {
        font-size: 2rem;
        font-weight: 700;
        color: #2563eb;
        letter-spacing: -0.5px;
    }
    .kpi-label {
        font-size: 0.82rem;
        color: #64748b;
        margin-top: 6px;
        text-transform: uppercase;
        letter-spacing: 0.8px;
    }

    /* ── Section headers ── */
    .section-header {
        font-size: 1.25rem;
        font-weight: 600;
        color: #1e40af;
        border-left: 4px solid #3b82f6;
        padding-left: 12px;
        margin: 28px 0 16px 0;
    }

    /* ── Insight box ── */
    .insight-box {
        background: #eff6ff;
        border: 1px solid #bfdbfe;
        border-radius: 12px;
        padding: 16px 20px;
        margin: 12px 0;
        font-size: 0.9rem;
        color: #1e40af;
    }
    .insight-box b { color: #1d4ed8; }

    /* ── Plotly charts — transparent background ── */
    .js-plotly-plot .plotly .main-svg {
        background: transparent !important;
    }

    /* ── Divider ── */
    hr { border-color: #e2e8f0; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ─────────────────────────────────────────────
# Data loading — cached for performance
# ─────────────────────────────────────────────
@st.cache_data(show_spinner="Loading 250K transactions...")
def load_data():
    df = pd.read_excel("transaction.xlsx", engine="openpyxl")
    df.columns = df.columns.str.strip()

    if not pd.api.types.is_datetime64_any_dtype(df["timestamp"]):
        df["timestamp"] = pd.to_datetime(df["timestamp"])

    df["date"] = df["timestamp"].dt.date
    df["month"] = df["timestamp"].dt.to_period("M").astype(str)
    return df


df_full = load_data()

# ─────────────────────────────────────────────
# Sidebar — Filters (Panel 7)
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("## Filters")
    st.markdown("---")

    min_date = df_full["timestamp"].min().date()
    max_date = df_full["timestamp"].max().date()
    date_range = st.date_input(
        "Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    txn_types = ["All"] + sorted(df_full["transaction type"].dropna().unique().tolist())
    selected_txn_type = st.selectbox("Transaction Type", txn_types)

    categories = ["All"] + sorted(df_full["merchant_category"].dropna().unique().tolist())
    selected_category = st.selectbox("Merchant Category", categories)

    states = ["All"] + sorted(df_full["sender_state"].dropna().unique().tolist())
    selected_state = st.selectbox("Sender State", states)

    banks = ["All"] + sorted(df_full["sender_bank"].dropna().unique().tolist())
    selected_bank = st.selectbox("Sender Bank", banks)

    devices = ["All"] + sorted(df_full["device_type"].dropna().unique().tolist())
    selected_device = st.selectbox("Device Type", devices)

    fraud_options = {"All": None, "Legitimate (0)": 0, "Fraudulent (1)": 1}
    selected_fraud = st.selectbox("Fraud Flag", list(fraud_options.keys()))

    st.markdown("---")
    st.markdown(
        "<p style='color:#64748b;font-size:0.75rem;text-align:center;'>Built with by Poorva</p>",
        unsafe_allow_html=True,
    )

# ─────────────────────────────────────────────
# Apply filters
# ─────────────────────────────────────────────
df = df_full.copy()

if len(date_range) == 2:
    start_date, end_date = date_range
    df = df[(df["timestamp"].dt.date >= start_date) & (df["timestamp"].dt.date <= end_date)]

if selected_txn_type != "All":
    df = df[df["transaction type"] == selected_txn_type]
if selected_category != "All":
    df = df[df["merchant_category"] == selected_category]
if selected_state != "All":
    df = df[df["sender_state"] == selected_state]
if selected_bank != "All":
    df = df[df["sender_bank"] == selected_bank]
if selected_device != "All":
    df = df[df["device_type"] == selected_device]
if fraud_options[selected_fraud] is not None:
    df = df[df["fraud_flag"] == fraud_options[selected_fraud]]

# ─────────────────────────────────────────────
# Chart styling helper
# ─────────────────────────────────────────────
CHART_TEMPLATE = "plotly_white"
BG_COLOR = "rgba(255,255,255,0)"
ACCENT = "#3b82f6"


def style_fig(fig, height=380):
    fig.update_layout(
        paper_bgcolor=BG_COLOR,
        plot_bgcolor=BG_COLOR,
        font=dict(family="Inter", color="#e2e8f0"),
        height=height,
        margin=dict(l=16, r=16, t=40, b=16),
        legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor="rgba(255,255,255,0.08)"),
    )
    fig.update_xaxes(gridcolor="rgba(255,255,255,0.05)", zeroline=False)
    fig.update_yaxes(gridcolor="rgba(255,255,255,0.05)", zeroline=False)
    return fig


# ─────────────────────────────────────────────
# Header
# ─────────────────────────────────────────────
st.markdown(
    """
    <div style="text-align:center; padding: 32px 0 8px 0;">
        <h1 style="font-size:2.4rem; font-weight:800;
            background: linear-gradient(90deg,#1d4ed8,#0ea5e9);
            -webkit-background-clip:text; -webkit-text-fill-color:transparent;
            margin-bottom:6px;">
            UPI Transaction Analytics
        </h1>
        <p style="color:#64748b; font-size:1rem;">
            250,000 UPI Transactions &middot; India &middot; 2024
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

if df.empty:
    st.warning("No data matches the current filters. Adjust the sidebar filters.")
    st.stop()

# ─────────────────────────────────────────────
# Panel 1 — Overview KPIs
# ─────────────────────────────────────────────
st.markdown('<div class="section-header">Overview</div>', unsafe_allow_html=True)

total_txn = len(df)
total_volume = df["amount (INR)"].sum()
success_rate = (df["transaction_status"] == "SUCCESS").mean() * 100
fraud_rate = df["fraud_flag"].mean() * 100
avg_amount = df["amount (INR)"].mean()

c1, c2, c3, c4, c5 = st.columns(5)
kpi_data = [
    (c1, f"{total_txn:,}", "Total Transactions"),
    (c2, f"Rs.{total_volume/1e7:.2f} Cr", "Total Volume"),
    (c3, f"{success_rate:.1f}%", "Success Rate"),
    (c4, f"{fraud_rate:.2f}%", "Fraud Rate"),
    (c5, f"Rs.{avg_amount:,.0f}", "Avg. Amount"),
]
for col, val, label in kpi_data:
    col.markdown(
        f'<div class="kpi-card"><div class="kpi-value">{val}</div>'
        f'<div class="kpi-label">{label}</div></div>',
        unsafe_allow_html=True,
    )

# ── Overview insight ──
failed_rate = 100 - success_rate
st.markdown(
    f'<div class="insight-box">'
    f'💡 <b>Overview Snapshot:</b> Out of <b>{total_txn:,}</b> transactions, '
    f'<b>{success_rate:.1f}%</b> completed successfully while <b>{failed_rate:.1f}%</b> '
    f'failed or are pending. The overall fraud rate stands at <b>{fraud_rate:.2f}%</b> '
    f'with an average transaction value of <b>Rs.{avg_amount:,.0f}</b>.</div>',
    unsafe_allow_html=True,
)
st.markdown("<br>", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Panel 2 — Transaction Distribution
# ─────────────────────────────────────────────
st.markdown('<div class="section-header">Transaction Distribution</div>', unsafe_allow_html=True)

col_a, col_b = st.columns(2)

with col_a:
    fig_hist = px.histogram(
        df, x="amount (INR)", nbins=80,
        title="Amount Distribution",
        color_discrete_sequence=[ACCENT],
        template=CHART_TEMPLATE, marginal="box",
    )
    st.plotly_chart(style_fig(fig_hist), use_container_width=True)

with col_b:
    fig_box = px.box(
        df, x="merchant_category", y="amount (INR)",
        title="Amount by Merchant Category",
        color="merchant_category",
        color_discrete_sequence=px.colors.qualitative.Vivid,
        template=CHART_TEMPLATE,
    )
    fig_box.update_layout(showlegend=False)
    st.plotly_chart(style_fig(fig_box), use_container_width=True)

# ── Distribution insight ──
median_amt = df["amount (INR)"].median()
max_cat = df.groupby("merchant_category")["amount (INR)"].median().idxmax()
st.markdown(
    f'<div class="insight-box">'
    f'📦 <b>Amount Distribution:</b> The median transaction amount is <b>Rs.{median_amt:,.0f}</b>, '
    f'indicating most UPI payments are small-to-mid range. '
    f'<b>{max_cat}</b> has the highest median transaction value across all merchant categories.</div>',
    unsafe_allow_html=True,
)

col_c, col_d = st.columns(2)

with col_c:
    status_counts = df["transaction_status"].value_counts().reset_index()
    status_counts.columns = ["status", "count"]
    fig_donut = px.pie(
        status_counts, names="status", values="count", hole=0.55,
        title="Transaction Status Split",
        color_discrete_sequence=["#34d399", "#f87171", "#fbbf24"],
        template=CHART_TEMPLATE,
    )
    st.plotly_chart(style_fig(fig_donut, height=340), use_container_width=True)

with col_d:
    type_counts = df["transaction type"].value_counts().reset_index()
    type_counts.columns = ["type", "count"]
    fig_type = px.bar(
        type_counts, x="type", y="count",
        title="P2P vs P2M Transactions",
        color="type",
        color_discrete_sequence=["#a78bfa", "#60a5fa"],
        template=CHART_TEMPLATE,
    )
    fig_type.update_layout(showlegend=False)
    st.plotly_chart(style_fig(fig_type, height=340), use_container_width=True)

# ── Status & Type insight ──
top_status = status_counts.iloc[0]["status"]
top_status_pct = status_counts.iloc[0]["count"] / status_counts["count"].sum() * 100
top_txn_type = type_counts.iloc[0]["type"]
top_txn_type_pct = type_counts.iloc[0]["count"] / type_counts["count"].sum() * 100
st.markdown(
    f'<div class="insight-box">'
    f'✅ <b>Status & Type:</b> <b>{top_status}</b> is the dominant transaction status '
    f'at <b>{top_status_pct:.1f}%</b> of all transactions. '
    f'<b>{top_txn_type}</b> transactions make up <b>{top_txn_type_pct:.1f}%</b> of the total mix, '
    f'showing the primary mode of UPI usage in this dataset.</div>',
    unsafe_allow_html=True,
)

# ─────────────────────────────────────────────
# Panel 3 — Time-Series Analysis
# ─────────────────────────────────────────────
st.markdown('<div class="section-header">Time-Series Analysis</div>', unsafe_allow_html=True)

daily = (
    df.groupby("date")
    .agg(count=("amount (INR)", "count"), volume=("amount (INR)", "sum"))
    .reset_index()
)
fig_ts = make_subplots(specs=[[{"secondary_y": True}]])
fig_ts.add_trace(
    go.Scatter(x=daily["date"], y=daily["count"], name="Transactions",
               line=dict(color=ACCENT, width=2)),
    secondary_y=False,
)
fig_ts.add_trace(
    go.Scatter(x=daily["date"], y=daily["volume"], name="Volume (Rs.)",
               line=dict(color="#60a5fa", width=1.5, dash="dot"), opacity=0.7),
    secondary_y=True,
)
fig_ts.update_layout(
    title="Daily Transaction Count & Volume",
    paper_bgcolor=BG_COLOR, plot_bgcolor=BG_COLOR,
    font=dict(family="Inter", color="#e2e8f0"),
    height=360, margin=dict(l=16, r=16, t=40, b=16),
    legend=dict(bgcolor="rgba(0,0,0,0)"),
)
fig_ts.update_xaxes(gridcolor="rgba(255,255,255,0.05)")
fig_ts.update_yaxes(gridcolor="rgba(255,255,255,0.05)")
st.plotly_chart(fig_ts, use_container_width=True)

# ── Daily trend insight ──
peak_day = daily.loc[daily["count"].idxmax(), "date"]
peak_day_count = daily["count"].max()
avg_daily = daily["count"].mean()
st.markdown(
    f'<div class="insight-box">'
    f'📈 <b>Daily Trend:</b> Peak transaction activity was on <b>{peak_day}</b> '
    f'with <b>{peak_day_count:,}</b> transactions — <b>{peak_day_count/avg_daily:.1f}x</b> '
    f'the daily average of <b>{avg_daily:,.0f}</b>. '
    f'Transaction volume and count generally move together, suggesting consistent ticket sizes over time.</div>',
    unsafe_allow_html=True,
)

col_e, col_f = st.columns(2)

with col_e:
    heatmap_data = df.groupby(["day_of_week", "hour_of_day"]).size().reset_index(name="count")
    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    heatmap_pivot = (
        heatmap_data.pivot(index="day_of_week", columns="hour_of_day", values="count")
        .reindex(day_order)
    )
    fig_heat = px.imshow(
        heatmap_pivot,
        title="Hourly Activity Heatmap",
        color_continuous_scale="Purples",
        aspect="auto",
        template=CHART_TEMPLATE,
    )
    st.plotly_chart(style_fig(fig_heat, height=360), use_container_width=True)

with col_f:
    wknd = df.groupby("is_weekend")["amount (INR)"].agg(["count", "sum"]).reset_index()
    wknd["label"] = wknd["is_weekend"].map({0: "Weekday", 1: "Weekend"})
    fig_wknd = px.bar(
        wknd, x="label", y="count", color="label",
        title="Weekend vs Weekday Transactions",
        color_discrete_sequence=["#a78bfa", "#f472b6"],
        template=CHART_TEMPLATE, text="count",
    )
    fig_wknd.update_traces(texttemplate="%{text:,}", textposition="outside")
    fig_wknd.update_layout(showlegend=False)
    st.plotly_chart(style_fig(fig_wknd, height=360), use_container_width=True)

# ── Heatmap & Weekend insight ──
heatmap_max = heatmap_data.loc[heatmap_data["count"].idxmax()]
peak_hour = int(heatmap_max["hour_of_day"])
peak_dow = heatmap_max["day_of_week"]
wknd_txn = wknd.set_index("label")["count"]
wknd_pct = wknd_txn.get("Weekend", 0) / wknd_txn.sum() * 100
st.markdown(
    f'<div class="insight-box">'
    f'🕐 <b>Activity Patterns:</b> The busiest hour is <b>{peak_hour}:00</b> on <b>{peak_dow}s</b>. '
    f'Weekends account for <b>{wknd_pct:.1f}%</b> of all transactions — '
    f'{"suggesting strong weekend UPI usage" if wknd_pct > 28 else "showing weekdays dominate UPI activity"}.</div>',
    unsafe_allow_html=True,
)

monthly = df.groupby("month").size().reset_index(name="count").sort_values("month")
fig_monthly = px.line(
    monthly, x="month", y="count",
    title="Monthly Transaction Volume Trend",
    markers=True,
    color_discrete_sequence=[ACCENT],
    template=CHART_TEMPLATE,
)
fig_monthly.update_traces(line_width=2.5)
st.plotly_chart(style_fig(fig_monthly, height=320), use_container_width=True)

# ── Monthly trend insight ──
peak_month = monthly.loc[monthly["count"].idxmax(), "month"]
low_month = monthly.loc[monthly["count"].idxmin(), "month"]
peak_m_count = monthly["count"].max()
low_m_count = monthly["count"].min()
st.markdown(
    f'<div class="insight-box">'
    f'📅 <b>Monthly Trend:</b> <b>{peak_month}</b> was the busiest month with <b>{peak_m_count:,}</b> transactions, '
    f'while <b>{low_month}</b> saw the lowest activity at <b>{low_m_count:,}</b>. '
    f'The growth ratio between peak and trough is <b>{peak_m_count/low_m_count:.1f}x</b>, '
    f'hinting at seasonality or platform-driven spikes.</div>',
    unsafe_allow_html=True,
)

# ─────────────────────────────────────────────
# Panel 4 — Geographic & Demographic
# ─────────────────────────────────────────────
st.markdown('<div class="section-header">Geographic & Demographic Breakdown</div>', unsafe_allow_html=True)

col_g, col_h = st.columns(2)

with col_g:
    state_counts = df["sender_state"].value_counts().head(15).reset_index()
    state_counts.columns = ["state", "count"]
    fig_state = px.bar(
        state_counts, x="count", y="state", orientation="h",
        title="Top 15 States by Transaction Count",
        color="count", color_continuous_scale="Blues",
        template=CHART_TEMPLATE,
    )
    fig_state.update_layout(yaxis=dict(autorange="reversed"))
    st.plotly_chart(style_fig(fig_state, height=420), use_container_width=True)

with col_h:
    age_sender = df["sender_age_group"].value_counts().reset_index()
    age_sender.columns = ["age_group", "count"]
    fig_age = px.bar(
        age_sender, x="age_group", y="count",
        title="Sender Age Group Distribution",
        color="count", color_continuous_scale="Blues",
        template=CHART_TEMPLATE,
    )
    st.plotly_chart(style_fig(fig_age, height=420), use_container_width=True)

# ── State & Age insight ──
top_state = state_counts.iloc[0]["state"]
top_state_pct = state_counts.iloc[0]["count"] / state_counts["count"].sum() * 100
st.markdown(
    f'<div class="insight-box">'
    f'🗺️ <b>Geographic Insight:</b> <b>{top_state}</b> leads all states with '
    f'<b>{top_state_pct:.1f}%</b> of top-15 transaction volume, '
    f'reflecting higher digital payment adoption or population density in that region.</div>',
    unsafe_allow_html=True,
)

# ── Age group insights ──
age_total = df["sender_age_group"].value_counts()
top_age = age_total.idxmax()
top_age_pct = age_total.max() / age_total.sum() * 100
st.markdown(
    f'<div class="insight-box">'
    f'📊 <b>Age Insight:</b> The <b>{top_age}</b> age group accounts for the largest share '
    f'of transactions (<b>{top_age_pct:.1f}%</b>) — indicating this demographic is the '
    f'most active UPI user segment in the dataset.</div>',
    unsafe_allow_html=True,
)

col_age1, col_age2 = st.columns(2)

with col_age1:
    age_avg = df.groupby("sender_age_group")["amount (INR)"].mean().reset_index()
    age_avg.columns = ["age_group", "avg_amount"]
    fig_age_amt = px.bar(
        age_avg, x="age_group", y="avg_amount",
        title="Avg. Transaction Amount by Age Group (INR)",
        color="avg_amount", color_continuous_scale="Blues",
        template=CHART_TEMPLATE, text_auto=".0f",
    )
    fig_age_amt.update_traces(textposition="outside")
    st.plotly_chart(style_fig(fig_age_amt, height=360), use_container_width=True)

with col_age2:
    age_fraud = df.groupby("sender_age_group")["fraud_flag"].mean().mul(100).reset_index()
    age_fraud.columns = ["age_group", "fraud_rate"]
    fig_age_fraud = px.bar(
        age_fraud, x="age_group", y="fraud_rate",
        title="Fraud Rate by Age Group (%)",
        color="fraud_rate", color_continuous_scale="Reds",
        template=CHART_TEMPLATE, text_auto=".2f",
    )
    fig_age_fraud.update_traces(textposition="outside")
    st.plotly_chart(style_fig(fig_age_fraud, height=360), use_container_width=True)

# ── Fraud rate insight ──
high_fraud_age = age_fraud.loc[age_fraud["fraud_rate"].idxmax(), "age_group"]
high_fraud_rate = age_fraud["fraud_rate"].max()
st.markdown(
    f'<div class="insight-box">'
    f'⚠️ <b>Fraud Risk Insight:</b> The <b>{high_fraud_age}</b> age group has the highest '
    f'fraud rate at <b>{high_fraud_rate:.2f}%</b>. This group may benefit from '
    f'targeted fraud prevention and awareness campaigns.</div>',
    unsafe_allow_html=True,
)

col_i, col_j = st.columns(2)

with col_i:
    sender_bank = df["sender_bank"].value_counts().head(10).reset_index()
    sender_bank.columns = ["bank", "count"]
    fig_sb = px.pie(
        sender_bank, names="bank", values="count", hole=0.45,
        title="Sender Bank Market Share (Top 10)",
        color_discrete_sequence=px.colors.qualitative.Vivid,
        template=CHART_TEMPLATE,
    )
    st.plotly_chart(style_fig(fig_sb, height=380), use_container_width=True)

with col_j:
    recv_bank = df["receiver_bank"].value_counts().head(10).reset_index()
    recv_bank.columns = ["bank", "count"]
    fig_rb = px.pie(
        recv_bank, names="bank", values="count", hole=0.45,
        title="Receiver Bank Market Share (Top 10)",
        color_discrete_sequence=px.colors.qualitative.Safe,
        template=CHART_TEMPLATE,
    )
    st.plotly_chart(style_fig(fig_rb, height=380), use_container_width=True)

# ── Bank insight ──
top_sender_bank = sender_bank.iloc[0]["bank"]
top_sender_bank_pct = sender_bank.iloc[0]["count"] / sender_bank["count"].sum() * 100
st.markdown(
    f'<div class="insight-box">'
    f'🏦 <b>Bank Insight:</b> <b>{top_sender_bank}</b> leads among sender banks with '
    f'<b>{top_sender_bank_pct:.1f}%</b> of the top-10 share, reflecting its dominance '
    f'in the UPI ecosystem for this dataset.</div>',
    unsafe_allow_html=True,
)

# ─────────────────────────────────────────────
# Panel 5 — Device & Network Analytics
# ─────────────────────────────────────────────
st.markdown('<div class="section-header">Device & Network Analytics</div>', unsafe_allow_html=True)

col_k, col_l, col_m = st.columns(3)

with col_k:
    dev_counts = df["device_type"].value_counts().reset_index()
    dev_counts.columns = ["device", "count"]
    fig_dev = px.pie(
        dev_counts, names="device", values="count", hole=0.5,
        title="Android vs iOS",
        color_discrete_sequence=["#3b82f6", "#10b981"],
        template=CHART_TEMPLATE,
    )
    st.plotly_chart(style_fig(fig_dev, height=320), use_container_width=True)

with col_l:
    net_counts = df["network_type"].value_counts().reset_index()
    net_counts.columns = ["network", "count"]
    fig_net = px.bar(
        net_counts, x="network", y="count",
        title="Network Type Usage",
        color="network",
        color_discrete_sequence=["#3b82f6", "#f472b6", "#f59e0b"],
        template=CHART_TEMPLATE,
    )
    fig_net.update_layout(showlegend=False)
    st.plotly_chart(style_fig(fig_net, height=320), use_container_width=True)

with col_m:
    cross = (
        df.groupby(["device_type", "network_type"])["fraud_flag"]
        .mean().mul(100).reset_index()
    )
    cross.columns = ["device", "network", "fraud_rate"]
    fig_cross = px.bar(
        cross, x="network", y="fraud_rate", color="device",
        barmode="group",
        title="Fraud Rate by Device x Network",
        color_discrete_sequence=["#3b82f6", "#10b981"],
        template=CHART_TEMPLATE,
    )
    st.plotly_chart(style_fig(fig_cross, height=320), use_container_width=True)

# ── Device & Network insight ──
top_device = dev_counts.iloc[0]["device"]
top_device_pct = dev_counts.iloc[0]["count"] / dev_counts["count"].sum() * 100
top_network = net_counts.iloc[0]["network"]
top_network_pct = net_counts.iloc[0]["count"] / net_counts["count"].sum() * 100
worst_combo = cross.loc[cross["fraud_rate"].idxmax()]
st.markdown(
    f'<div class="insight-box">'
    f'📱 <b>Device & Network:</b> <b>{top_device}</b> dominates at <b>{top_device_pct:.1f}%</b> of users. '
    f'<b>{top_network}</b> is the most used network type (<b>{top_network_pct:.1f}%</b>). '
    f'The highest fraud risk combination is <b>{worst_combo["device"]}</b> on <b>{worst_combo["network"]}</b> '
    f'network at <b>{worst_combo["fraud_rate"]:.2f}%</b> fraud rate.</div>',
    unsafe_allow_html=True,
)

# ─────────────────────────────────────────────
# Panel 6 — Fraud Analysis
# ─────────────────────────────────────────────
st.markdown('<div class="section-header">Fraud Analysis</div>', unsafe_allow_html=True)

col_n, col_o = st.columns(2)

with col_n:
    fraud_cat = (
        df.groupby("merchant_category")["fraud_flag"]
        .mean().mul(100).reset_index()
    )
    fraud_cat.columns = ["category", "fraud_rate"]
    fraud_cat = fraud_cat.sort_values("fraud_rate", ascending=True)
    fig_fcat = px.bar(
        fraud_cat, x="fraud_rate", y="category", orientation="h",
        title="Fraud Rate by Merchant Category (%)",
        color="fraud_rate", color_continuous_scale="Reds",
        template=CHART_TEMPLATE,
    )
    st.plotly_chart(style_fig(fig_fcat, height=380), use_container_width=True)

with col_o:
    fraud_hour = (
        df.groupby("hour_of_day")["fraud_flag"]
        .mean().mul(100).reset_index()
    )
    fraud_hour.columns = ["hour", "fraud_rate"]
    fig_fhour = px.line(
        fraud_hour, x="hour", y="fraud_rate",
        title="Fraud Rate by Hour of Day (%)",
        markers=True,
        color_discrete_sequence=["#ef4444"],
        template=CHART_TEMPLATE,
    )
    fig_fhour.update_traces(line_width=2.5)
    st.plotly_chart(style_fig(fig_fhour, height=380), use_container_width=True)

# ── Fraud category & hour insight ──
top_fraud_cat = fraud_cat.iloc[-1]["category"]
top_fraud_cat_rate = fraud_cat.iloc[-1]["fraud_rate"]
peak_fraud_hour = fraud_hour.loc[fraud_hour["fraud_rate"].idxmax(), "hour"]
peak_fraud_hour_rate = fraud_hour["fraud_rate"].max()
st.markdown(
    f'<div class="insight-box">'
    f'🚨 <b>Fraud Hotspots:</b> <b>{top_fraud_cat}</b> is the riskiest merchant category '
    f'with a fraud rate of <b>{top_fraud_cat_rate:.2f}%</b>. '
    f'Fraudulent activity peaks at <b>{int(peak_fraud_hour)}:00</b> with '
    f'<b>{peak_fraud_hour_rate:.2f}%</b> fraud rate — suggesting automated or late-night attacks.</div>',
    unsafe_allow_html=True,
)

col_p, col_q = st.columns(2)

with col_p:
    df["amount_bucket"] = pd.cut(
        df["amount (INR)"],
        bins=[0, 500, 1000, 5000, 10000, 50000],
        labels=["<500", "500-1K", "1K-5K", "5K-10K", "10K+"],
    )
    fraud_amt = (
        df.groupby("amount_bucket", observed=True)["fraud_flag"]
        .mean().mul(100).reset_index()
    )
    fraud_amt.columns = ["amount_range", "fraud_rate"]
    fig_famt = px.bar(
        fraud_amt, x="amount_range", y="fraud_rate",
        title="Fraud Rate by Amount Range (%)",
        color="fraud_rate", color_continuous_scale="Reds",
        template=CHART_TEMPLATE,
    )
    st.plotly_chart(style_fig(fig_famt, height=340), use_container_width=True)

with col_q:
    fraud_dev = (
        df.groupby("device_type")["fraud_flag"]
        .mean().mul(100).reset_index()
    )
    fraud_dev.columns = ["device", "fraud_rate"]
    fig_fdev = px.bar(
        fraud_dev, x="device", y="fraud_rate",
        title="Fraud Rate by Device Type (%)",
        color="device",
        color_discrete_sequence=["#3b82f6", "#10b981"],
        template=CHART_TEMPLATE,
    )
    fig_fdev.update_layout(showlegend=False)
    st.plotly_chart(style_fig(fig_fdev, height=340), use_container_width=True)

# ── Fraud amount & device insight ──
high_fraud_range = fraud_amt.loc[fraud_amt["fraud_rate"].idxmax(), "amount_range"]
high_fraud_range_rate = fraud_amt["fraud_rate"].max()
high_fraud_dev = fraud_dev.loc[fraud_dev["fraud_rate"].idxmax(), "device"]
high_fraud_dev_rate = fraud_dev["fraud_rate"].max()
st.markdown(
    f'<div class="insight-box">'
    f'💰 <b>Fraud by Amount & Device:</b> Transactions in the <b>{high_fraud_range}</b> range '
    f'are most susceptible to fraud at <b>{high_fraud_range_rate:.2f}%</b>. '
    f'Among devices, <b>{high_fraud_dev}</b> users face a higher fraud rate '
    f'of <b>{high_fraud_dev_rate:.2f}%</b> — suggesting targeted security measures for that platform.</div>',
    unsafe_allow_html=True,
)

# ─────────────────────────────────────────────
# Footer
# ─────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<p style='text-align:center;color:#94a3b8;font-size:0.82rem;'>"
    "UPI Transaction Analytics &middot; 250K Records &middot; India 2024 &middot; Built with love by Poorva"
    "</p>",
    unsafe_allow_html=True,
)
