from pathlib import Path
import sqlite3
import pandas as pd
import numpy as np
import json

ROOT = Path(__file__).resolve().parents[1]

RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
OUTPUTS = ROOT / "outputs"

OUTPUTS.mkdir(exist_ok=True)

# ------------------------------------
# 1. Load datasets
# ------------------------------------

orders = pd.read_csv(
    PROCESSED / "cleaned_orders.csv",
    parse_dates=["created_ist"]
)

customers = pd.read_csv(RAW / "customers.csv")
stores = pd.read_csv(RAW / "stores.csv")
riders = pd.read_csv(RAW / "riders.csv")

experiment = pd.read_csv(
    RAW / "experiment_assignment.csv"
)

rider_cost = pd.read_csv(
    RAW / "cost_rider_by_hour.csv"
)

with open(RAW / "cost_sheet.json") as file:
    costs = json.load(file)

# ------------------------------------
# 2. Validate relationships
# ------------------------------------

assert customers["customer_id"].is_unique
assert stores["store_id"].is_unique
assert riders["rider_id"].is_unique
assert experiment["customer_id"].is_unique

assert orders["customer_id"].isin(
    customers["customer_id"]
).all()

assert orders["store_id"].isin(
    stores["store_id"]
).all()

assert orders["rider_id"].isin(
    riders["rider_id"]
).all()

assert set(customers["customer_id"]) == set(
    experiment["customer_id"]
)

# ------------------------------------
# 3. Merge experiment assignments
# ------------------------------------

orders = orders.merge(
    experiment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="left",
    validate="many_to_one"
)

assert orders["experiment_group"].notna().all()

# ------------------------------------
# 4. Add hourly rider costs
# ------------------------------------

orders = orders.merge(
    rider_cost,
    on="hour",
    how="left",
    validate="many_to_one"
)

assert orders["rider_cost_per_order"].notna().all()

# ------------------------------------
# 5. Calculate net revenue
# ------------------------------------

orders["net_revenue"] = (
    costs["gross_margin_on_goods"]
    * (orders["gmv"] - orders["discount"])
    + orders["delivery_fee"]
)

orders["packaging_cost"] = (
    costs["packaging_cost_per_order"]
)

# ------------------------------------
# 6. Calculate fixed night store costs
# ------------------------------------

night_stores = stores[
    stores["night_enabled"] == True
].copy()

night_dates = pd.DataFrame({
    "date": pd.date_range(
        start="2026-09-28",
        end="2026-11-22"
    ).strftime("%Y-%m-%d")
})

# Create every eligible store-night,
# including nights with zero orders.

store_nights = night_stores[
    ["store_id", "city"]
].merge(
    night_dates,
    how="cross"
)

store_nights["night_store_cost"] = (
    costs["night_store_cost_per_store_per_night_inr"]
)

# ------------------------------------
# 7. Count night orders per store-night
# ------------------------------------

night_mask = (
    (orders["since_launch"] == 1)
    & (orders["hour_band"] == "Night")
)

night_orders = orders[night_mask].copy()

assert night_orders["store_id"].isin(
    night_stores["store_id"]
).all()

night_counts = (
    night_orders
    .groupby(["store_id", "date"])
    .size()
    .reset_index(name="night_orders")
)

store_nights = store_nights.merge(
    night_counts,
    on=["store_id", "date"],
    how="left"
)

store_nights["night_orders"] = (
    store_nights["night_orders"]
    .fillna(0)
    .astype(int)
)

# ------------------------------------
# 8. Allocate store costs
# ------------------------------------

orders["night_store_cost"] = 0.0

order_counts = (
    night_orders
    .groupby(["store_id", "date"])["order_id"]
    .transform("count")
)

orders.loc[
    night_orders.index,
    "night_store_cost"
] = (
    costs["night_store_cost_per_store_per_night_inr"]
    / order_counts
)

# Include costs from zero-order store-nights.

empty_nights = store_nights[
    store_nights["night_orders"] == 0
]

for _, row in empty_nights.iterrows():

    mask = (
        night_mask
        & (orders["city"] == row["city"])
        & (orders["date"] == row["date"])
    )

    if not mask.any():
        raise ValueError(
            "Entire city-night has zero orders. "
            "Fixed cost needs separate ledger reporting."
        )

    orders.loc[
        mask,
        "night_store_cost"
    ] += row["night_store_cost"] / mask.sum()

# Validate total fixed costs

assert np.isclose(
    orders["night_store_cost"].sum(),
    store_nights["night_store_cost"].sum()
)

# ------------------------------------
# 9. Calculate contribution margin
# ------------------------------------

orders["total_cost"] = (
    orders["rider_cost_per_order"]
    + orders["packaging_cost"]
    + orders["night_store_cost"]
)

orders["variable_margin"] = (
    orders["net_revenue"]
    - orders["rider_cost_per_order"]
    - orders["packaging_cost"]
)

orders["contribution_margin"] = (
    orders["net_revenue"]
    - orders["total_cost"]
)

# Refund-adjusted sensitivity analysis

orders["refund_adjusted_margin"] = (
    orders["contribution_margin"]
    - costs["gross_margin_on_goods"]
    * orders["refund_amount"]
)

# ------------------------------------
# 10. Create SQLite database
# ------------------------------------

database_path = OUTPUTS / "zippto.db"

with sqlite3.connect(database_path) as connection:

    tables = {
        "orders": orders,
        "customers": customers,
        "stores": stores,
        "riders": riders,
        "experiment_assignment": experiment,
        "rider_cost": rider_cost,
        "store_nights": store_nights,
        "data_quality": pd.read_csv(
            OUTPUTS / "data_quality_audit.csv"
        )
    }

    for table_name, dataframe in tables.items():

        dataframe.to_sql(
            table_name,
            connection,
            if_exists="replace",
            index=False
        )

        print(f"Created table: {table_name}")

    connection.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS
        idx_order_id ON orders(order_id)
    """)

    connection.execute("""
        CREATE INDEX IF NOT EXISTS
        idx_customer ON orders(customer_id)
    """)

    connection.execute("""
        CREATE INDEX IF NOT EXISTS
        idx_analysis ON orders(
            since_launch, hour_band, city, week
        )
    """)

    # Validate unit economics using SQL

    result = pd.read_sql_query("""
        SELECT
            hour_band,
            COUNT(*) AS total_orders,
            ROUND(SUM(gmv), 2) AS total_gmv,
            ROUND(AVG(gmv), 2) AS aov,
            ROUND(AVG(net_revenue), 2)
                AS revenue_per_order,
            ROUND(AVG(total_cost), 2)
                AS cost_per_order,
            ROUND(AVG(contribution_margin), 2)
                AS margin_per_order
        FROM orders
        WHERE since_launch = 1
        GROUP BY hour_band
    """, connection)

# ------------------------------------
# 11. Save generated files
# ------------------------------------

store_nights.to_csv(
    OUTPUTS / "store_nights.csv",
    index=False
)

result.to_csv(
    OUTPUTS / "unit_economics_summary.csv",
    index=False
)

print("\nDATABASE CREATED SUCCESSFULLY")

print("\nTotal delivered orders:", len(orders))

print("Night-enabled stores:", len(night_stores))

print("Total store-nights:", len(store_nights))

print("Zero-order store-nights:", len(empty_nights))

print(
    "Total night store cost:",
    store_nights["night_store_cost"].sum()
)

print("\nUNIT ECONOMICS SUMMARY")
print(result.to_string(index=False))

print("\nDatabase location:", database_path)