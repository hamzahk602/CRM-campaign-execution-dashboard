import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os

# ───────────────────────────────────────────────────────────────
# Page configuration
# ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CRM Campaign Execution Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ───────────────────────────────────────────────────────────────
# Custom CSS for professional KPI cards and styling
# ───────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .block-container {
        padding-top: 1rem;
        padding-bottom: 2rem;
    }
    .kpi-card {
        background-color: #ffffff;
        border-radius: 12px;
        padding: 20px;
        border-left: 6px solid #4a90e2;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    }
    .kpi-title {
        font-size: 14px;
        color: #6c757d;
        margin-bottom: 4px;
        font-weight: 600;
    }
    .kpi-value {
        font-size: 28px;
        font-weight: 700;
        color: #212529;
        margin-bottom: 0;
    }
    .kpi-delta {
        font-size: 13px;
        color: #28a745;
        font-weight: 600;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #e9ecef;
        border-radius: 8px 8px 0 0;
        padding: 10px 20px;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background-color: #4a90e2 !important;
        color: #ffffff !important;
    }
    .insight-card {
        background-color: #ffffff;
        border-radius: 10px;
        padding: 16px 20px;
        margin-bottom: 12px;
        border-left: 5px solid #ffc107;
        box-shadow: 0 1px 4px rgba(0,0,0,0.05);
    }
    .insight-title {
        font-weight: 700;
        color: #212529;
        margin-bottom: 4px;
    }
    .insight-text {
        color: #495057;
        font-size: 14px;
        line-height: 1.5;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ───────────────────────────────────────────────────────────────
# Data loading and caching
# ───────────────────────────────────────────────────────────────
@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    """
    Load the bank marketing dataset from an Excel file.
    The file now includes a 'channel' column with campaign channel values.
    """
    data = pd.read_excel(path)

    # Cast numeric columns
    numeric_cols = ["age", "balance", "day", "duration", "campaign", "pdays", "previous"]
    for c in numeric_cols:
        data[c] = pd.to_numeric(data[c], errors="coerce")

    # Standardize categorical values
    data["y"] = data["y"].str.lower().str.strip()
    data["month"] = data["month"].str.lower().str.strip()
    data["job"] = data["job"].str.lower().str.strip()
    data["education"] = data["education"].str.lower().str.strip()
    data["contact"] = data["contact"].str.lower().str.strip()
    data["housing"] = data["housing"].str.lower().str.strip()
    data["loan"] = data["loan"].str.lower().str.strip()
    data["poutcome"] = data["poutcome"].str.lower().str.strip()
    data["channel"] = data["channel"].str.strip()

    # Create useful derived columns for CRM analysis
    data["converted"] = (data["y"] == "yes").astype(int)
    data["high_value"] = (data["balance"] >= data["balance"].quantile(0.75)).astype(int)
    data["returning_customer"] = (data["previous"] > 0).astype(int)
    data["has_housing_loan"] = (data["housing"] == "yes").astype(int)
    data["has_personal_loan"] = (data["loan"] == "yes").astype(int)
    data["any_loan"] = ((data["housing"] == "yes") | (data["loan"] == "yes")).astype(int)
    data["previous_success"] = (data["poutcome"] == "success").astype(int)
    data["month_name"] = data["month"].str.capitalize()
    data["customer_segment"] = data["job"].str.title()

    # Month order for proper sorting in visualizations
    month_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                   "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    data["month_name"] = pd.Categorical(data["month_name"], categories=month_order, ordered=True)

    return data


# ───────────────────────────────────────────────────────────────
# Determine the data path (allow override via env var for flexibility)
# ───────────────────────────────────────────────────────────────
DATA_PATH = os.getenv("CRM_DATA_PATH", "/Users/mdhamzahkhan/Desktop/bank.xlsx")

try:
    df = load_data(DATA_PATH)
except Exception as e:
    st.error(f"Failed to load data from `{DATA_PATH}`. Error: {e}")
    st.stop()


# ───────────────────────────────────────────────────────────────
# Helper: KPI card renderer
# ───────────────────────────────────────────────────────────────
def render_kpi(title: str, value: str, delta: str = "") -> str:
    """Return HTML string for a KPI card."""
    delta_html = f'<div class="kpi-delta">{delta}</div>' if delta else ""
    return f"""
    <div class="kpi-card">
        <div class="kpi-title">{title}</div>
        <div class="kpi-value">{value}</div>
        {delta_html}
    </div>
    """


# ───────────────────────────────────────────────────────────────
# Sidebar: Navigation & Global Filters
# ───────────────────────────────────────────────────────────────
st.sidebar.markdown("## 🧭 Navigation")
dashboard = st.sidebar.radio(
    "Select Dashboard",
    [
        "1. Campaign Command Center",
        "2. Audience Intelligence",
        "3. Campaign Optimization Hub",
    ],
    index=0,
)

st.sidebar.markdown("---")

# ───────────────────────────────────────────────────────────────
# Sidebar: Campaign Configuration (visible on all pages for realism)
# ───────────────────────────────────────────────────────────────
st.sidebar.markdown("## ⚙️ Campaign Configuration")
campaign_name = st.sidebar.text_input("Campaign Name", value="Q2-Term-Deposit-Push")
campaign_objective = st.sidebar.selectbox(
    "Campaign Objective",
    ["Lead Generation", "Conversion", "Retention", "Re-activation", "Cross-sell"],
    index=1,
)
campaign_channel = st.sidebar.selectbox(
    "Channel",
    sorted(df["channel"].unique().tolist()),
    index=0,
)
campaign_status = st.sidebar.selectbox(
    "Campaign Status",
    ["Draft", "Scheduled", "Running", "Completed"],
    index=2,
)

st.sidebar.markdown("---")
st.sidebar.markdown(
    """
    <div style="font-size:12px; color:#6c757d;">
    <b>CRM Campaign Execution Dashboard</b><br>
    Built for WebEngage Campaign Executive interviews.<br>
    Data: Bank Marketing Dataset (UCI)
    </div>
    """,
    unsafe_allow_html=True,
)


# ════════════════════════════════════════════════════════════════
# DASHBOARD 1: Campaign Command Center
# ════════════════════════════════════════════════════════════════
if dashboard == "1. Campaign Command Center":
    st.markdown("# 📢 Campaign Command Center")
    st.markdown(
        f"""
        **Campaign:** `{campaign_name}` | **Objective:** {campaign_objective} | **Channel:** {campaign_channel} | **Status:** {campaign_status}
        """
    )
    st.markdown("---")

    # ── KPI Section ──────────────────────────
    total_customers = len(df)
    eligible_customers = len(df[df["campaign"] >= 1])  # At least one contact attempt
    successful_conversions = int(df["converted"].sum())
    conversion_rate = (successful_conversions / total_customers) * 100 if total_customers > 0 else 0

    kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)
    with kpi_col1:
        st.markdown(render_kpi("Total Customers", f"{total_customers:,}"), unsafe_allow_html=True)
    with kpi_col2:
        st.markdown(render_kpi("Eligible Customers", f"{eligible_customers:,}"), unsafe_allow_html=True)
    with kpi_col3:
        st.markdown(render_kpi("Successful Conversions", f"{successful_conversions:,}"), unsafe_allow_html=True)
    with kpi_col4:
        st.markdown(render_kpi("Conversion Rate", f"{conversion_rate:.2f}%"), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Visualizations ───────────────────────
    row1_col1, row1_col2 = st.columns(2)

    with row1_col1:
        st.markdown("### Campaign Outcome")
        outcome_counts = df["y"].value_counts().reset_index()
        outcome_counts.columns = ["Outcome", "Count"]
        outcome_counts["Outcome"] = outcome_counts["Outcome"].str.upper()
        fig1 = px.pie(
            outcome_counts,
            values="Count",
            names="Outcome",
            color="Outcome",
            color_discrete_map={"YES": "#4a90e2", "NO": "#e9ecef"},
            hole=0.45,
        )
        fig1.update_layout(
            margin=dict(t=20, b=20, l=20, r=20),
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=-0.1, xanchor="center", x=0.5),
            height=380,
        )
        st.plotly_chart(fig1, use_container_width=True)

    with row1_col2:
        st.markdown("### Conversion by Month")
        month_conv = (
            df.groupby("month_name", observed=False)["converted"]
            .agg(["sum", "count"])
            .reset_index()
        )
        month_conv["conversion_rate"] = (month_conv["sum"] / month_conv["count"]) * 100
        month_conv = month_conv.sort_values("month_name")
        fig2 = go.Figure()
        fig2.add_trace(
            go.Bar(
                x=month_conv["month_name"],
                y=month_conv["count"],
                name="Total Contacts",
                marker_color="#e9ecef",
            )
        )
        fig2.add_trace(
            go.Bar(
                x=month_conv["month_name"],
                y=month_conv["sum"],
                name="Conversions",
                marker_color="#4a90e2",
            )
        )
        fig2.update_layout(
            barmode="group",
            margin=dict(t=20, b=20, l=20, r=20),
            legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
            height=380,
            xaxis_title="Month",
            yaxis_title="Count",
        )
        st.plotly_chart(fig2, use_container_width=True)

    row2_col1, row2_col2 = st.columns(2)

    with row2_col1:
        st.markdown("### Conversion by Channel")
        channel_conv = (
            df.groupby("channel")["converted"]
            .agg(["sum", "count"])
            .reset_index()
        )
        channel_conv["conversion_rate"] = (channel_conv["sum"] / channel_conv["count"]) * 100
        channel_conv = channel_conv.sort_values("conversion_rate", ascending=True)
        fig3 = px.bar(
            channel_conv,
            x="conversion_rate",
            y="channel",
            orientation="h",
            text=channel_conv["conversion_rate"].apply(lambda x: f"{x:.1f}%"),
            color="conversion_rate",
            color_continuous_scale="Blues",
        )
        fig3.update_layout(
            margin=dict(t=20, b=20, l=20, r=20),
            height=420,
            yaxis_title="Channel",
            xaxis_title="Conversion Rate (%)",
            coloraxis_showscale=False,
        )
        st.plotly_chart(fig3, use_container_width=True)

    with row2_col2:
        st.markdown("### Call Duration vs Conversion")
        # Box plot of duration by conversion outcome
        fig4 = px.box(
            df,
            x="y",
            y="duration",
            color="y",
            color_discrete_map={"yes": "#4a90e2", "no": "#e9ecef"},
            labels={"y": "Converted", "duration": "Call Duration (seconds)"},
        )
        fig4.update_layout(
            margin=dict(t=20, b=20, l=20, r=20),
            height=420,
            showlegend=False,
            xaxis_title="Campaign Outcome",
        )
        st.plotly_chart(fig4, use_container_width=True)


# ════════════════════════════════════════════════════════════════
# DASHBOARD 2: Audience Intelligence
# ════════════════════════════════════════════════════════════════
elif dashboard == "2. Audience Intelligence":
    st.markdown("# 🎯 Audience Intelligence")
    st.markdown(
        f"""
        **Campaign:** `{campaign_name}` | **Objective:** {campaign_objective} | **Channel:** {campaign_channel} | **Status:** {campaign_status}
        """
    )
    st.markdown("---")

    # ── Filters Panel ────────────────────────
    st.sidebar.markdown("## 🔍 Audience Filters")
    selected_months = st.sidebar.multiselect(
        "Month", options=df["month_name"].cat.categories.tolist(), default=df["month_name"].cat.categories.tolist()
    )
    selected_jobs = st.sidebar.multiselect(
        "Job", options=sorted(df["job"].unique()), default=sorted(df["job"].unique())
    )
    age_min, age_max = st.sidebar.slider(
        "Age Range", int(df["age"].min()), int(df["age"].max()), (int(df["age"].min()), int(df["age"].max()))
    )
    selected_education = st.sidebar.multiselect(
        "Education", options=sorted(df["education"].unique()), default=sorted(df["education"].unique())
    )
    selected_contact = st.sidebar.multiselect(
        "Contact Type", options=sorted(df["contact"].unique()), default=sorted(df["contact"].unique())
    )
    selected_channels = st.sidebar.multiselect(
        "Channel", options=sorted(df["channel"].unique()), default=sorted(df["channel"].unique())
    )
    loan_filter = st.sidebar.selectbox(
        "Loan Status", ["All", "Housing Loan Only", "Personal Loan Only", "Any Loan", "No Loan"], index=0
    )

    # Apply filters
    filtered_df = df[
        (df["month_name"].isin(selected_months))
        & (df["job"].isin(selected_jobs))
        & (df["age"] >= age_min)
        & (df["age"] <= age_max)
        & (df["education"].isin(selected_education))
        & (df["contact"].isin(selected_contact))
        & (df["channel"].isin(selected_channels))
    ]

    if loan_filter == "Housing Loan Only":
        filtered_df = filtered_df[filtered_df["housing"] == "yes"]
    elif loan_filter == "Personal Loan Only":
        filtered_df = filtered_df[filtered_df["loan"] == "yes"]
    elif loan_filter == "Any Loan":
        filtered_df = filtered_df[filtered_df["any_loan"] == 1]
    elif loan_filter == "No Loan":
        filtered_df = filtered_df[filtered_df["any_loan"] == 0]

    # ── KPI Section ──────────────────────────
    high_value = int(filtered_df["high_value"].sum())
    returning = int(filtered_df["returning_customer"].sum())
    housing_loan = int(filtered_df["has_housing_loan"].sum())
    prev_success = int(filtered_df["previous_success"].sum())

    kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)
    with kpi_col1:
        st.markdown(render_kpi("High-Value Customers", f"{high_value:,}"), unsafe_allow_html=True)
    with kpi_col2:
        st.markdown(render_kpi("Returning Customers", f"{returning:,}"), unsafe_allow_html=True)
    with kpi_col3:
        st.markdown(render_kpi("Housing Loan Customers", f"{housing_loan:,}"), unsafe_allow_html=True)
    with kpi_col4:
        st.markdown(render_kpi("Previous Campaign Success", f"{prev_success:,}"), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Visualizations ───────────────────────
    row1_col1, row1_col2 = st.columns(2)

    with row1_col1:
        st.markdown("### Age Distribution")
        fig_age = px.histogram(
            filtered_df,
            x="age",
            color="y",
            color_discrete_map={"yes": "#4a90e2", "no": "#e9ecef"},
            nbins=20,
            barmode="overlay",
            labels={"y": "Converted", "age": "Age"},
            opacity=0.75,
        )
        fig_age.update_layout(
            margin=dict(t=20, b=20, l=20, r=20),
            height=380,
            legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
        )
        st.plotly_chart(fig_age, use_container_width=True)

    with row1_col2:
        st.markdown("### Balance Distribution")
        fig_bal = px.histogram(
            filtered_df,
            x="balance",
            color="y",
            color_discrete_map={"yes": "#4a90e2", "no": "#e9ecef"},
            nbins=30,
            barmode="overlay",
            labels={"y": "Converted", "balance": "Account Balance (EUR)"},
            opacity=0.75,
        )
        fig_bal.update_layout(
            margin=dict(t=20, b=20, l=20, r=20),
            height=380,
            legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
        )
        st.plotly_chart(fig_bal, use_container_width=True)

    row2_col1, row2_col2 = st.columns(2)

    with row2_col1:
        st.markdown("### Education Distribution")
        edu_counts = filtered_df["education"].value_counts().reset_index()
        edu_counts.columns = ["Education", "Count"]
        fig_edu = px.bar(
            edu_counts,
            x="Education",
            y="Count",
            color="Education",
            color_discrete_sequence=px.colors.qualitative.Pastel,
            text="Count",
        )
        fig_edu.update_layout(
            margin=dict(t=20, b=20, l=20, r=20),
            height=380,
            showlegend=False,
            xaxis_title="Education Level",
            yaxis_title="Count",
        )
        st.plotly_chart(fig_edu, use_container_width=True)

    with row2_col2:
        st.markdown("### Previous Campaign Outcome")
        pout_counts = filtered_df["poutcome"].value_counts().reset_index()
        pout_counts.columns = ["Outcome", "Count"]
        fig_pout = px.pie(
            pout_counts,
            values="Count",
            names="Outcome",
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Set2,
        )
        fig_pout.update_layout(
            margin=dict(t=20, b=20, l=20, r=20),
            height=380,
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5),
        )
        st.plotly_chart(fig_pout, use_container_width=True)


# ════════════════════════════════════════════════════════════════
# DASHBOARD 3: Campaign Optimization Hub
# ════════════════════════════════════════════════════════════════
elif dashboard == "3. Campaign Optimization Hub":
    st.markdown("# 🚀 Campaign Optimization Hub")
    st.markdown(
        f"""
        **Campaign:** `{campaign_name}` | **Objective:** {campaign_objective} | **Channel:** {campaign_channel} | **Status:** {campaign_status}
        """
    )
    st.markdown("---")

    # ── KPI Section ──────────────────────────
    # Best Performing Month (by conversion rate)
    month_perf = (
        df.groupby("month_name", observed=False)["converted"]
        .agg(["sum", "count"])
        .reset_index()
    )
    month_perf["rate"] = (month_perf["sum"] / month_perf["count"]) * 100
    best_month = month_perf.loc[month_perf["rate"].idxmax(), "month_name"]
    best_month_rate = month_perf["rate"].max()

    # Best Performing Channel (by conversion rate, min 50 contacts for significance)
    channel_perf = (
        df.groupby("channel")["converted"]
        .agg(["sum", "count"])
        .reset_index()
    )
    channel_perf = channel_perf[channel_perf["count"] >= 50]
    channel_perf["rate"] = (channel_perf["sum"] / channel_perf["count"]) * 100
    best_channel = channel_perf.loc[channel_perf["rate"].idxmax(), "channel"]
    best_channel_rate = channel_perf["rate"].max()

    avg_attempts = df["campaign"].mean()

    # Simplified ROI estimation: (conversions * avg_balance * 0.05) / (total_contacts * 2)
    # This is a proxy model assuming 5% product margin and $2 cost per contact
    total_contacts = df["campaign"].sum()
    est_revenue = df["converted"].sum() * df.loc[df["converted"] == 1, "balance"].mean() * 0.05
    est_cost = total_contacts * 2
    est_roi = ((est_revenue - est_cost) / est_cost) * 100 if est_cost > 0 else 0

    kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)
    with kpi_col1:
        st.markdown(render_kpi("Best Performing Month", f"{best_month}", f"{best_month_rate:.1f}% conversion"), unsafe_allow_html=True)
    with kpi_col2:
        st.markdown(render_kpi("Best Performing Channel", f"{best_channel}", f"{best_channel_rate:.1f}% conversion"), unsafe_allow_html=True)
    with kpi_col3:
        st.markdown(render_kpi("Avg Campaign Attempts", f"{avg_attempts:.1f}"), unsafe_allow_html=True)
    with kpi_col4:
        st.markdown(render_kpi("Estimated Campaign ROI", f"{est_roi:.1f}%"), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Visualizations ───────────────────────
    row1_col1, row1_col2 = st.columns(2)

    with row1_col1:
        st.markdown("### Campaign Funnel")
        # Funnel stages: Total Contacts -> Eligible -> Engaged (duration > median) -> Converted
        total = len(df)
        eligible = len(df[df["campaign"] >= 1])
        engaged = len(df[df["duration"] > df["duration"].median()])
        converted = int(df["converted"].sum())
        funnel_values = [total, eligible, engaged, converted]
        funnel_labels = ["Total Contacts", "Eligible", "Engaged", "Converted"]
        fig_funnel = go.Figure(
            go.Funnel(
                y=funnel_labels,
                x=funnel_values,
                textposition="inside",
                textinfo="value+percent initial",
                marker_color=["#e9ecef", "#adb5bd", "#6c757d", "#4a90e2"],
                connector={"line": {"color": "white", "dash": "dot"}},
            )
        )
        fig_funnel.update_layout(
            margin=dict(t=20, b=20, l=20, r=20),
            height=420,
        )
        st.plotly_chart(fig_funnel, use_container_width=True)

    with row1_col2:
        st.markdown("### Campaign Attempts vs Conversion")
        attempts_conv = (
            df.groupby("campaign")["converted"]
            .agg(["sum", "count"])
            .reset_index()
        )
        attempts_conv["rate"] = (attempts_conv["sum"] / attempts_conv["count"]) * 100
        # Cap at 10 attempts for readability
        attempts_conv = attempts_conv[attempts_conv["campaign"] <= 10]
        fig_attempts = go.Figure()
        fig_attempts.add_trace(
            go.Bar(
                x=attempts_conv["campaign"],
                y=attempts_conv["count"],
                name="Total Contacts",
                marker_color="#e9ecef",
            )
        )
        fig_attempts.add_trace(
            go.Bar(
                x=attempts_conv["campaign"],
                y=attempts_conv["sum"],
                name="Conversions",
                marker_color="#4a90e2",
            )
        )
        fig_attempts.add_trace(
            go.Scatter(
                x=attempts_conv["campaign"],
                y=attempts_conv["rate"],
                name="Conversion Rate %",
                mode="lines+markers",
                line=dict(color="#ffc107", width=3),
                yaxis="y2",
            )
        )
        fig_attempts.update_layout(
            barmode="group",
            yaxis2=dict(
                title="Conversion Rate (%)",
                overlaying="y",
                side="right",
                showgrid=False,
            ),
            margin=dict(t=20, b=20, l=20, r=60),
            height=420,
            legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
            xaxis_title="Number of Attempts",
        )
        st.plotly_chart(fig_attempts, use_container_width=True)

    row2_col1, row2_col2 = st.columns(2)

    with row2_col1:
        st.markdown("### Monthly Performance Trend")
        trend = (
            df.groupby("month_name", observed=False)["converted"]
            .agg(["sum", "count"])
            .reset_index()
        )
        trend["rate"] = (trend["sum"] / trend["count"]) * 100
        trend = trend.sort_values("month_name")
        fig_trend = go.Figure()
        fig_trend.add_trace(
            go.Scatter(
                x=trend["month_name"],
                y=trend["sum"],
                name="Conversions",
                mode="lines+markers",
                line=dict(color="#4a90e2", width=3),
                fill="tozeroy",
            )
        )
        fig_trend.add_trace(
            go.Scatter(
                x=trend["month_name"],
                y=trend["rate"],
                name="Conversion Rate %",
                mode="lines+markers",
                line=dict(color="#ffc107", width=3, dash="dash"),
                yaxis="y2",
            )
        )
        fig_trend.update_layout(
            yaxis2=dict(
                title="Conversion Rate (%)",
                overlaying="y",
                side="right",
                showgrid=False,
            ),
            margin=dict(t=20, b=20, l=20, r=60),
            height=380,
            legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
            xaxis_title="Month",
        )
        st.plotly_chart(fig_trend, use_container_width=True)

    with row2_col2:
        st.markdown("### Top Performing Channels")
        top_channel = channel_perf.sort_values("rate", ascending=False).head(8)
        fig_seg = px.bar(
            top_channel,
            x="rate",
            y="channel",
            orientation="h",
            text=top_channel["rate"].apply(lambda x: f"{x:.1f}%"),
            color="rate",
            color_continuous_scale="Blues",
        )
        fig_seg.update_layout(
            margin=dict(t=20, b=20, l=20, r=20),
            height=380,
            yaxis_title="Channel",
            xaxis_title="Conversion Rate (%)",
            coloraxis_showscale=False,
        )
        st.plotly_chart(fig_seg, use_container_width=True)

    st.markdown("---")
    st.markdown("## 💡 Business Insights & Recommendations")

    # ── Generate data-driven insights ─────────
    # 1. Best month insight
    worst_month = month_perf.loc[month_perf["rate"].idxmin(), "month_name"]
    worst_month_rate = month_perf["rate"].min()

    # 2. Duration insight
    median_duration_yes = df.loc[df["y"] == "yes", "duration"].median()
    median_duration_no = df.loc[df["y"] == "no", "duration"].median()

    # 3. Attempts insight
    one_attempt_rate = attempts_conv.loc[attempts_conv["campaign"] == 1, "rate"].values[0] if len(attempts_conv[attempts_conv["campaign"] == 1]) > 0 else 0
    multi_attempt_rate = attempts_conv.loc[attempts_conv["campaign"] > 1, "rate"].mean() if len(attempts_conv[attempts_conv["campaign"] > 1]) > 0 else 0

    # 4. Education insight
    edu_perf = df.groupby("education")["converted"].mean().sort_values(ascending=False)
    best_edu = edu_perf.index[0]
    best_edu_rate = edu_perf.iloc[0] * 100

    # 5. Channel performance insight
    channel_perf_sorted = df.groupby("channel")["converted"].mean().sort_values(ascending=False)
    best_channel_name = channel_perf_sorted.index[0]
    best_channel_rate = channel_perf_sorted.iloc[0] * 100
    worst_channel_name = channel_perf_sorted.index[-1]
    worst_channel_rate = channel_perf_sorted.iloc[-1] * 100

    # 6. Returning customers insight
    returning_rate = df.loc[df["returning_customer"] == 1, "converted"].mean() * 100
    new_rate = df.loc[df["returning_customer"] == 0, "converted"].mean() * 100

    insights = [
        (
            "1. Seasonal Performance Matters",
            f"{best_month} shows the highest conversion rate at {best_month_rate:.1f}%, while {worst_month} falls to {worst_month_rate:.1f}%. "
            f"Allocate 60% of the campaign budget to peak months (Mar, Sep, Oct, Dec) and reduce spend during low-response periods like {worst_month}. "
            f"Consider running re-activation nurture campaigns in off-peak months instead of aggressive conversion pushes.",
        ),
        (
            "2. Call Duration is a Strong Conversion Signal",
            f"Converted customers have a median call duration of {median_duration_yes:.0f} seconds vs {median_duration_no:.0f} seconds for non-converted. "
            f"Train the call center to prioritize engagement quality over speed. Set a soft minimum of 120 seconds for meaningful conversations. "
            f"Use A/B testing on call scripts to extend engagement for prospects who cross the 60-second threshold.",
        ),
        (
            "3. Avoid Over-Contacting Prospects",
            f"First-attempt conversion rate is {one_attempt_rate:.1f}%, but it drops significantly on subsequent attempts (multi-attempt avg: {multi_attempt_rate:.1f}%). "
            f"Implement a strict frequency cap of 2 attempts per prospect in a 30-day window. Shift persistent non-responders to an email nurture track "
            f"before re-attempting via push or SMS to preserve brand perception and reduce cost per contact.",
        ),
        (
            "4. Target {best_edu.title()}-Educated Segments",
            f"{best_edu.title()}-educated customers convert at {best_edu_rate:.1f}%, making them the highest-yield education cohort. "
            f"Build lookalike audiences based on this profile and serve personalized creative highlighting long-term value propositions. "
            f"For primary-education segments, simplify messaging and use visual-first channels like In-App or Push.",
        ),
        (
            "5. Channel Strategy Drives Conversion",
            f"{best_channel_name} is the highest-converting channel at {best_channel_rate:.1f}%, while {worst_channel_name} lags at {worst_channel_rate:.1f}%. "
            f"Shift budget allocation toward high-performing channels like {best_channel_name} and deprioritize underperformers. "
            f"For low-performing channels, test different message formats (rich media vs. plain text) before scaling back completely.",
        ),
        (
            "6. Returning Customers Are a Goldmine",
            f"Returning customers (previous contact > 0) convert at {returning_rate:.1f}% vs {new_rate:.1f}% for new prospects. "
            f"Create a dedicated 'Win-Back' campaign tier for past contacts with poutcome='failure' or 'unknown'. "
            f"Offer exclusive loyalty incentives to returning customers and reduce CAC by 30-40% compared to cold acquisition.",
        ),
    ]

    for title, text in insights:
        st.markdown(
            f"""
            <div class="insight-card">
                <div class="insight-title">{title}</div>
                <div class="insight-text">{text}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
