from pathlib import Path
import sqlite3
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"
SQL_DIR = ROOT / "sql"

connection = sqlite3.connect(
    OUTPUTS / "zippto.db"
)

# -----------------------------------
# 1. City-wise unit economics
# -----------------------------------

city_query = """
SELECT
    city,
    hour_band,
    COUNT(*) AS total_orders,
    SUM(gmv) AS gross_gmv,
    SUM(refund_amount) AS total_refunds,
    SUM(net_gmv) AS net_gmv,
    AVG(gmv) AS aov,
    AVG(discount) AS avg_discount,
    AVG(delivery_fee) AS avg_delivery_fee,
    AVG(net_revenue) AS revenue_per_order,
    AVG(rider_cost_per_order) AS rider_cost,
    AVG(packaging_cost) AS packaging_cost,
    AVG(night_store_cost) AS store_cost,
    AVG(variable_margin) AS variable_margin,
    AVG(total_cost) AS cost_per_order,
    SUM(contribution_margin) AS total_margin,
    AVG(contribution_margin) AS margin_per_order,
    AVG(refund_adjusted_margin)
        AS refund_adjusted_margin_per_order
FROM orders
WHERE since_launch = 1
GROUP BY city, hour_band
ORDER BY city, hour_band
"""

city_economics = pd.read_sql_query(
    city_query, connection
)

# -----------------------------------
# 2. Hourly unit economics
# -----------------------------------

hourly_query = """
SELECT
    city,
    hour,
    hour_band,
    COUNT(*) AS total_orders,
    SUM(gmv) AS gross_gmv,
    AVG(gmv) AS aov,
    AVG(net_revenue) AS revenue_per_order,
    AVG(rider_cost_per_order) AS rider_cost,
    AVG(packaging_cost) AS packaging_cost,
    AVG(night_store_cost) AS store_cost,
    AVG(total_cost) AS cost_per_order,
    SUM(contribution_margin) AS total_margin,
    AVG(contribution_margin) AS margin_per_order
FROM orders
WHERE since_launch = 1
GROUP BY city, hour, hour_band
ORDER BY city, hour
"""

hourly_economics = pd.read_sql_query(
    hourly_query, connection
)

# -----------------------------------
# 3. Weekly profitability
# -----------------------------------

weekly_query = """
SELECT
    week,
    hour_band,
    COUNT(*) AS total_orders,
    SUM(gmv) AS gross_gmv,
    AVG(gmv) AS aov,
    SUM(net_revenue) AS total_revenue,
    SUM(total_cost) AS total_cost,
    SUM(contribution_margin) AS total_margin,
    AVG(contribution_margin) AS margin_per_order
FROM orders
WHERE since_launch = 1
GROUP BY week, hour_band
ORDER BY week, hour_band
"""

weekly_economics = pd.read_sql_query(
    weekly_query, connection
)

# -----------------------------------
# 4. Overall financial breakdown
# -----------------------------------

summary_query = """
SELECT
    hour_band,
    COUNT(*) AS orders,
    SUM(gmv) AS gross_gmv,
    SUM(discount) AS discounts,
    SUM(delivery_fee) AS delivery_fees,
    SUM(net_revenue) AS net_revenue,
    SUM(rider_cost_per_order) AS rider_cost,
    SUM(packaging_cost) AS packaging_cost,
    SUM(night_store_cost) AS store_cost,
    SUM(variable_margin) AS variable_margin,
    SUM(contribution_margin) AS total_margin,
    AVG(contribution_margin) AS margin_per_order
FROM orders
WHERE since_launch = 1
GROUP BY hour_band
"""

summary = pd.read_sql_query(
    summary_query, connection
)

# -----------------------------------
# 5. Store cost validation
# -----------------------------------

ledger = pd.read_sql_query("""
SELECT
    COUNT(*) AS store_nights,
    SUM(night_store_cost) AS fixed_cost,
    SUM(
        CASE WHEN night_orders = 0
        THEN 1 ELSE 0 END
    ) AS empty_store_nights
FROM store_nights
""", connection)

assert np.isclose(
    summary["store_cost"].sum(),
    ledger["fixed_cost"].iloc[0]
)

assert np.isclose(
    city_economics["total_margin"].sum(),
    summary["total_margin"].sum()
)

assert np.isclose(
    hourly_economics["total_margin"].sum(),
    summary["total_margin"].sum()
)

assert np.isclose(
    weekly_economics["total_margin"].sum(),
    summary["total_margin"].sum()
)

# -----------------------------------
# 6. Break-even analysis
# -----------------------------------

night = summary[
    summary["hour_band"] == "Night"
].iloc[0]

variable_margin_per_order = (
    night["variable_margin"] / night["orders"]
)

break_even_orders = (
    night["store_cost"] / variable_margin_per_order
    if variable_margin_per_order > 0
    else np.nan
)

break_even = pd.DataFrame([{
    "current_night_orders": night["orders"],
    "fixed_store_cost": night["store_cost"],
    "variable_margin_per_order":
        variable_margin_per_order,
    "break_even_night_orders":
        break_even_orders,
    "additional_orders_required":
        break_even_orders - night["orders"],
    "required_growth_pct":
        100 * (
            break_even_orders / night["orders"] - 1
        )
}])

# -----------------------------------
# 7. Save analytical outputs
# -----------------------------------

city_economics.to_csv(
    OUTPUTS / "city_unit_economics.csv",
    index=False
)

hourly_economics.to_csv(
    OUTPUTS / "hourly_unit_economics.csv",
    index=False
)

weekly_economics.to_csv(
    OUTPUTS / "weekly_unit_economics.csv",
    index=False
)

summary.to_csv(
    OUTPUTS / "financial_summary.csv",
    index=False
)

break_even.to_csv(
    OUTPUTS / "break_even_analysis.csv",
    index=False
)

# Save SQL queries

with open(
    SQL_DIR / "unit_economics.sql",
    "w",
    encoding="utf-8"
) as file:

    file.write(
        "-- City-wise economics\n"
        + city_query + ";\n\n"
        + "-- Hourly economics\n"
        + hourly_query + ";\n\n"
        + "-- Weekly economics\n"
        + weekly_query + ";\n\n"
        + "-- Overall financial summary\n"
        + summary_query + ";\n"
    )

# -----------------------------------
# 8. Display results
# -----------------------------------

print("\nCITY-WISE UNIT ECONOMICS")

print(
    city_economics[[
        "city",
        "hour_band",
        "total_orders",
        "revenue_per_order",
        "cost_per_order",
        "margin_per_order"
    ]].round(2).to_string(index=False)
)

print("\nFINANCIAL SUMMARY")

print(summary.round(2).to_string(index=False))

print("\nSTORE COST VALIDATION")

print(ledger.to_string(index=False))

print("\nBREAK-EVEN ANALYSIS")

print(break_even.round(2).to_string(index=False))

connection.close()

print("\nALL UNIT ECONOMICS CHECKS PASSED")