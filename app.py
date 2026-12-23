from pathlib import Path
import sqlite3
import json

import pandas as pd
import streamlit as st
import plotly.express as px

ROOT = Path(__file__).resolve().parent
OUTPUTS = ROOT / "outputs"

st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)

# -----------------------------------
# Load database
# -----------------------------------

@st.cache_resource(show_spinner=False)
def initialize_project():

    from setup_project import setup_project

    setup_project()

    return True


@st.cache_data
def load_data():

    with sqlite3.connect(
        OUTPUTS / "zippto.db"
    ) as connection:

        return pd.read_sql_query(
            "SELECT * FROM orders",
            connection
        )


with st.spinner(
    "Preparing Zippto analytics data. Please wait..."
):

    initialize_project()


orders = load_data()
@st.cache_data
def load_data():

    with sqlite3.connect(
        OUTPUTS / "zippto.db"
    ) as connection:

        return pd.read_sql_query(
            "SELECT * FROM orders",
            connection
        )


with st.spinner(
    "Preparing Zippto analytics data. Please wait..."
):

    initialize_project()


orders = load_data()

# -----------------------------------
# Sidebar navigation
# -----------------------------------

# -----------------------------------
# Sidebar navigation
# -----------------------------------

st.sidebar.title("🌙 Zippto")

st.sidebar.caption(
    "Night Owl Analytics Platform"
)

page = st.sidebar.radio(
    "Navigation",
    [
        "Executive Overview",
        "Unit Economics",
        "Experiment Analysis",
        "Data Quality",
        "Business Questions",
        "Customer Analytics & Forecast",
        "Ask AI"
    ]
)

st.sidebar.divider()

st.sidebar.header("Dashboard Filters")

cities = st.sidebar.multiselect(
    "City",
    sorted(orders["city"].unique()),
    default=sorted(orders["city"].unique())
)

hour_bands = st.sidebar.multiselect(
    "Hour Band",
    ["Day", "Night"],
    default=["Day", "Night"]
)

weeks = st.sidebar.multiselect(
    "Week",
    sorted(orders["week"].unique()),
    default=list(range(9, 17))
)

groups = st.sidebar.multiselect(
    "Experiment Group",
    ["control", "free_delivery"],
    default=["control", "free_delivery"]
)

filtered = orders[
    orders["city"].isin(cities)
    & orders["hour_band"].isin(hour_bands)
    & orders["week"].isin(weeks)
    & orders["experiment_group"].isin(groups)
].copy()

st.sidebar.caption(
    "Filters apply to transactional views. "
    "Experiment results use the complete "
    "assigned-user cohort."
)

# -----------------------------------
# Executive overview
# -----------------------------------

if page == "Executive Overview":

    st.title("🌙 Zippto Night Owl Analytics")

    st.caption(
        "Executive overview | All timestamps in IST"
    )

    if filtered.empty:
        st.warning("No orders match the selected filters.")
        st.stop()

    total_orders = len(filtered)

    total_gmv = filtered["gmv"].sum()

    aov = filtered["gmv"].mean()

    margin = filtered[
        "contribution_margin"
    ].mean()

    on_time = (
        filtered["on_time"].mean() * 100
    )

    repeat_rate = (
        filtered.groupby("customer_id")
        .size()
        .ge(2)
        .mean() * 100
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Orders",
        f"{total_orders:,}"
    )

    col2.metric(
        "Gross GMV",
        f"₹{total_gmv:,.0f}"
    )

    col3.metric(
        "Average Order Value",
        f"₹{aov:,.2f}"
    )

    col4, col5, col6 = st.columns(3)

    col4.metric(
        "Contribution Margin / Order",
        f"₹{margin:,.2f}"
    )

    col5.metric(
        "Repeat Rate",
        f"{repeat_rate:.2f}%"
    )

    col6.metric(
        "On-Time Delivery",
        f"{on_time:.2f}%"
    )

    st.caption(
        "Repeat rate is the percentage of customers "
        "placing at least two orders in the selected "
        "data slice. Select Night to see night repeat."
    )

    st.divider()

    left, right = st.columns(2)

    city_orders = filtered.groupby(
        "city"
    ).size().reset_index(name="orders")

    left.plotly_chart(
        px.bar(
            city_orders,
            x="city",
            y="orders",
            color="city",
            title="Orders by City"
        ),
        use_container_width=True
    )

    band_orders = filtered.groupby(
        "hour_band"
    ).size().reset_index(name="orders")

    right.plotly_chart(
        px.pie(
            band_orders,
            names="hour_band",
            values="orders",
            hole=0.55,
            title="Day vs Night Orders"
        ),
        use_container_width=True
    )

    weekly = filtered.groupby(
        ["week", "hour_band"]
    ).size().reset_index(name="orders")

    st.plotly_chart(
        px.line(
            weekly,
            x="week",
            y="orders",
            color="hour_band",
            markers=True,
            title="Weekly Order Trends"
        ),
        use_container_width=True
    )

    st.subheader("Detailed Drill-Down")

    level = st.selectbox(
        "Group results by",
        [
            "city",
            "store_id",
            "hour",
            "week",
            "experiment_group"
        ]
    )

    drilldown = filtered.groupby(
        level
    ).agg(
        orders=("order_id", "count"),
        gmv=("gmv", "sum"),
        aov=("gmv", "mean"),
        margin_per_order=(
            "contribution_margin", "mean"
        ),
        on_time_pct=("on_time", "mean")
    ).reset_index()

    drilldown["on_time_pct"] *= 100

    repeat_by_level = (
        filtered.groupby(
            [level, "customer_id"]
        ).size()
        .ge(2)
        .groupby(level=0)
        .mean() * 100
    )

    drilldown["repeat_rate_pct"] = (
        drilldown[level].map(repeat_by_level)
    )

    st.dataframe(
        drilldown.round(2),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Drill-Down CSV",
        drilldown.to_csv(index=False),
        "drilldown.csv",
        "text/csv"
    )

# -----------------------------------
# Unit economics
# -----------------------------------

elif page == "Unit Economics":

    st.title("💰 Unit Economics")

    st.caption(
        "GMV, revenue, variable costs and "
        "allocated fixed operating costs"
    )

    if filtered.empty:
        st.warning("No orders match the filters.")
        st.stop()

    economics = filtered.groupby(
        ["city", "hour_band"]
    ).agg(
        orders=("order_id", "count"),
        aov=("gmv", "mean"),
        revenue=("net_revenue", "mean"),
        rider_cost=(
            "rider_cost_per_order", "mean"
        ),
        packaging_cost=(
            "packaging_cost", "mean"
        ),
        store_cost=(
            "night_store_cost", "mean"
        ),
        total_cost=("total_cost", "mean"),
        margin=(
            "contribution_margin", "mean"
        ),
        total_margin=(
            "contribution_margin", "sum"
        )
    ).reset_index()

    st.plotly_chart(
        px.bar(
            economics,
            x="city",
            y="margin",
            color="hour_band",
            barmode="group",
            title="Contribution Margin by City"
        ),
        use_container_width=True
    )

    st.dataframe(
        economics.round(2),
        use_container_width=True,
        hide_index=True
    )

    hourly = filtered.groupby(
        ["city", "hour"]
    )["contribution_margin"].mean().reset_index()

    st.plotly_chart(
        px.line(
            hourly,
            x="hour",
            y="contribution_margin",
            color="city",
            markers=True,
            title="Hourly Contribution Margin"
        ),
        use_container_width=True
    )

    breakdown = filtered.groupby(
        "hour_band"
    ).agg(
        revenue=("net_revenue", "mean"),
        rider=("rider_cost_per_order", "mean"),
        packaging=("packaging_cost", "mean"),
        store=("night_store_cost", "mean"),
        margin=("contribution_margin", "mean")
    ).reset_index()

    st.subheader("Per-Order Financial Breakdown")

    st.dataframe(
        breakdown.round(2),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Store costs are allocated accounting costs. "
        "They are not necessarily avoidable costs "
        "when individual orders are removed."
    )

# -----------------------------------
# Experiment analysis
# -----------------------------------

elif page == "Experiment Analysis":

    st.title("🧪 A/B Experiment Analysis")

    results = pd.read_csv(
        OUTPUTS / "experiment_results.csv"
    )

    weekly = pd.read_csv(
        OUTPUTS / "weekly_experiment.csv"
    )

    balance = pd.read_csv(
        OUTPUTS / "experiment_balance.csv"
    )

    compliance = pd.read_csv(
        OUTPUTS / "experiment_compliance.csv"
    )

    with open(
        OUTPUTS / "experiment_summary.json"
    ) as file:
        summary = json.load(file)

    a, b, c = st.columns(3)

    a.metric(
        "Assigned Users",
        f"{summary['total_assigned_users']:,}"
    )

    b.metric(
        "Night Frequency Lift",
        f"{summary['frequency_lift_pct']:.2f}%"
    )

    c.metric(
        "Randomization P-value",
        f"{summary['srm_p_value']:.3f}"
    )

    st.info(
        "Frequency lift 95% CI: "
        f"{summary['lift_ci_lower']:.2f}% to "
        f"{summary['lift_ci_upper']:.2f}%"
    )

    st.subheader("Statistical Results")

    st.dataframe(
        results,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Weekly Novelty Effect")

    st.plotly_chart(
        px.line(
            weekly,
            x="week",
            y=[
                "free_delivery_frequency",
                "control_frequency"
            ],
            markers=True,
            title="Night Orders per Assigned User"
        ),
        use_container_width=True
    )

    st.plotly_chart(
        px.scatter(
            weekly,
            x="week",
            y="difference",
            error_y=(
                weekly["ci_upper"]
                - weekly["difference"]
            ),
            error_y_minus=(
                weekly["difference"]
                - weekly["ci_lower"]
            ),
            title="Weekly Treatment Effect with 95% CI"
        ),
        use_container_width=True
    )

    st.subheader("Randomization Balance")

    st.dataframe(
        balance,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Delivery Fee Compliance")

    st.dataframe(
        compliance,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Intent-to-treat analysis includes all "
        "assigned users. Secondary outcome p-values "
        "are exploratory and unadjusted."
    )

# -----------------------------------
# Data quality
# -----------------------------------

elif page == "Data Quality":

    st.title("🛡️ Data Quality Audit")

    audit = pd.read_csv(
        OUTPUTS / "data_quality_audit.csv"
    )

    a, b, c = st.columns(3)

    a.metric(
        "Raw Rows",
        f"{audit['before'].max():,}"
    )

    b.metric(
        "Clean Orders",
        f"{len(orders):,}"
    )

    c.metric(
        "Duplicates Removed",
        f"{audit.loc[audit['issue'] == 'Duplicate order IDs', 'affected'].iloc[0]:,}"
    )

    st.dataframe(
        audit,
        use_container_width=True,
        hide_index=True
    )

    st.plotly_chart(
        px.bar(
            audit,
            x="affected",
            y="issue",
            orientation="h",
            title="Records Affected by Data Issues"
        ),
        use_container_width=True
    )

    st.caption(
        "Issue counts may overlap and should not "
        "be added together."
    )

    st.download_button(
        "Download Data Quality Audit",
        audit.to_csv(index=False),
        "data_quality_audit.csv",
        "text/csv"
    )

# -----------------------------------
# Business questions
# -----------------------------------

elif page == "Business Questions":

    st.title("📋 12 Business Questions")

    answers = pd.read_csv(
        OUTPUTS / "business_answers.csv"
    )

    for _, row in answers.iterrows():

        with st.expander(
            f"Q{row['question_number']}: "
            f"{row['question']}"
        ):

            st.subheader("Answer")

            result = pd.DataFrame(
                json.loads(row["answer"])
            )

            st.dataframe(
                result,
                hide_index=True,
                use_container_width=True
            )

            st.subheader("SQL Query")

            st.code(
                row["sql_query"],
                language="sql"
            )

    st.download_button(
        "Download All Business Answers",
        answers.to_csv(index=False),
        "business_answers.csv",
        "text/csv"
    )
elif page == "Customer Analytics & Forecast":

    st.title("📈 Customer Analytics & Forecast")

    behavior = pd.read_csv(
        OUTPUTS / "customer_behavior.csv"
    )

    historical = pd.read_csv(
        OUTPUTS / "historical_night_demand.csv"
    )

    forecast = pd.read_csv(
        OUTPUTS / "night_demand_forecast.csv"
    )

    validation = pd.read_csv(
        OUTPUTS / "forecast_validation.csv"
    )

    with open(
        OUTPUTS / "forecast_summary.json"
    ) as file:

        forecast_summary = json.load(file)

    st.subheader("Customer Daytime Behavior")

    st.plotly_chart(
        px.bar(
            behavior,
            x="customer_type",
            y=[
                "avg_pre_day_orders",
                "avg_day_orders"
            ],
            barmode="group",
            title="Day Orders Before and After Launch"
        ),
        use_container_width=True
    )

    st.dataframe(
        behavior.round(3),
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "Night customers do not demonstrate a "
        "meaningful increase in daytime ordering. "
        "This comparison is observational."
    )

    st.divider()

    st.subheader("Four-Week Night Demand Forecast")

    a, b, c = st.columns(3)

    a.metric(
        "Forecast Model",
        forecast_summary["best_model"]
    )

    b.metric(
        "Forecasted Orders",
        f"{forecast_summary['forecast_total_orders']:,.0f}"
    )

    c.metric(
        "Daily Demand",
        f"{forecast_summary['average_daily_forecast']:.2f}"
    )

    fig = px.line(
        historical,
        x="date",
        y="orders",
        title="Historical and Forecasted Night Demand"
    )

    fig.data[0].name = "Historical Demand"
    fig.data[0].showlegend = True

    fig.add_scatter(
        x=forecast["date"],
        y=forecast["upper_bound"],
        mode="lines",
        line=dict(width=0),
        showlegend=False
    )

    fig.add_scatter(
        x=forecast["date"],
        y=forecast["lower_bound"],
        mode="lines",
        line=dict(width=0),
        fill="tonexty",
        name="Approximate Prediction Range"
    )

    fig.add_scatter(
        x=forecast["date"],
        y=forecast["forecast_orders"],
        mode="lines+markers",
        name="Forecast",
        line=dict(color="#26C6A5", dash="dash")
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("Forecast Model Evaluation")

    model_comparison = pd.DataFrame({
        "Model": [
            "Weekday Average",
            "Seasonal Naive"
        ],
        "MAE": [
            forecast_summary["weekday_average_mae"],
            forecast_summary["seasonal_naive_mae"]
        ]
    })

    st.plotly_chart(
        px.bar(
            model_comparison,
            x="Model",
            y="MAE",
            color="Model",
            title="Forecast Model Comparison"
        ),
        use_container_width=True
    )

    st.dataframe(
        forecast,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Prediction ranges are approximate, "
        "estimated from holdout residuals. "
        "Forecast assumes unchanged operating policy."
    )

    st.download_button(
        "Download Demand Forecast",
        forecast.to_csv(index=False),
        "night_demand_forecast.csv",
        "text/csv"
    )
elif page == "Ask AI":

    import os

    from src.ai_assistant import ask_data

    st.title("🤖 Ask Zippto AI")

    st.caption(
        "Ask business questions about your "
        "validated analytics data."
    )

    st.info(
        "Example: Which city has the lowest "
        "night contribution margin?"
    )

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:

        try:

            api_key = st.secrets.get(
                "OPENAI_API_KEY"
            )

        except Exception:

            api_key = None

    if api_key:

        st.success("Gen AI mode available")

    else:

        st.warning(
            "Local analytics mode. Configure an "
            "API key to enable generated explanations."
        )

    question = st.chat_input(
        "Ask a question about Zippto..."
    )

    if question:

        with st.chat_message("user"):

            st.write(question)

        with st.chat_message("assistant"):

            with st.spinner("Analyzing data..."):

                answer, table, mode = ask_data(
                    question,
                    filtered,
                    api_key
                )

                st.write(answer)

                if not table.empty:

                    st.dataframe(
                        table,
                        use_container_width=True,
                        hide_index=True
                    )

                st.caption(mode)