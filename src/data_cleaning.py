from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
OUTPUTS = ROOT / "outputs"

PROCESSED.mkdir(parents=True, exist_ok=True)
OUTPUTS.mkdir(parents=True, exist_ok=True)

# Load dataset
orders = pd.read_csv(RAW / "orders.csv")

audit = []
raw_count = len(orders)

print("Raw order rows:", raw_count)

def record(issue, before, affected, after, fix):
    audit.append({
        "issue": issue,
        "before": before,
        "affected": affected,
        "after": after,
        "fix": fix
    })

# ------------------------------------
# 1. Convert UTC timestamps to IST
# ------------------------------------

utc_mask = orders["created_at"].str.endswith("Z")
utc_count = int(utc_mask.sum())

assert utc_mask.equals(
    orders["source_system"].eq("legacy_pos")
)

timestamps = pd.to_datetime(
    orders["created_at"]
    .str.replace("T", " ", regex=False)
    .str.replace("Z", "", regex=False),
    format="%Y-%m-%d %H:%M:%S"
)

orders["created_ist"] = (
    timestamps
    + pd.to_timedelta(
        utc_mask.astype(int) * 330,
        unit="m"
    )
)

record(
    "UTC timestamps",
    raw_count,
    utc_count,
    0,
    "Converted UTC timestamps to IST"
)

# Count changed night/day classification

before_night = timestamps.dt.hour.lt(4)

after_night = orders["created_ist"].dt.hour.lt(4)

changed_band = int(
    (utc_mask & (before_night != after_night)).sum()
)

record(
    "Timezone changes night/day classification",
    raw_count,
    changed_band,
    0,
    "Classified orders using converted IST timestamps"
)

# ------------------------------------
# 2. Standardize city names
# ------------------------------------

city_map = {
    "bangalore": "Bengaluru",
    "bengaluru": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurgaon": "Gurugram",
    "gurugram": "Gurugram",
    "hyd": "Hyderabad",
    "hyderabad": "Hyderabad"
}

original_city = orders["city"].copy()

orders["city"] = (
    orders["city"]
    .str.strip()
    .str.lower()
    .map(city_map)
)

assert orders["city"].notna().all()

city_changes = int(
    (original_city != orders["city"]).sum()
)

record(
    "Inconsistent city names",
    raw_count,
    city_changes,
    0,
    "Standardized city aliases"
)

# ------------------------------------
# 3. Remove duplicate order events
# ------------------------------------

# Check that duplicate IDs agree after normalization.

normalized = orders.drop(
    columns=["created_at", "source_system"]
)

conflicts = (
    normalized
    .drop_duplicates()
    .duplicated(subset=["order_id"])
    .sum()
)

assert conflicts == 0, "Conflicting duplicate IDs found"

before = len(orders)

orders = orders.drop_duplicates(
    subset=["order_id"]
).copy()

duplicates_removed = before - len(orders)

record(
    "Duplicate order IDs",
    before,
    duplicates_removed,
    len(orders),
    "Retained one normalized event per order ID"
)

# ------------------------------------
# 4. Remove test orders
# ------------------------------------

before = len(orders)

orders = orders[
    orders["is_test"] == False
].copy()

record(
    "Test orders",
    before,
    before - len(orders),
    len(orders),
    "Excluded test transactions"
)

# ------------------------------------
# 5. Process refund transactions
# ------------------------------------

refunds = orders[
    orders["status"] == "REFUNDED"
].copy()

assert refunds["gmv"].lt(0).all()

assert refunds["order_id"].str.endswith("-R").all()

# Refund IDs end with -R.
# Remove the suffix to recover the parent order ID.

refunds["parent_order_id"] = (
    refunds["order_id"]
    .str.removesuffix("-R")
)

refund_summary = (
    refunds.groupby("parent_order_id")["gmv"]
    .sum()
    .mul(-1)
)

before = len(orders)

orders = orders[
    orders["status"] != "REFUNDED"
].copy()

record(
    "Refund events",
    before,
    before - len(orders),
    len(orders),
    "Linked negative refund events to parent orders"
)

# ------------------------------------
# 6. Keep delivered orders only
# ------------------------------------

before = len(orders)

orders = orders[
    orders["status"] == "DELIVERED"
].copy()

record(
    "Non-delivered orders",
    before,
    before - len(orders),
    len(orders),
    "Excluded cancelled orders"
)

# Validate refund relationships

assert refunds["parent_order_id"].isin(
    orders["order_id"]
).all()

orders["refund_amount"] = (
    orders["order_id"]
    .map(refund_summary)
    .fillna(0)
)

assert (
    orders["refund_amount"] <= orders["gmv"]
).all()

orders["net_gmv"] = (
    orders["gmv"] - orders["refund_amount"]
)

# ------------------------------------
# 7. Handle missing values
# ------------------------------------

missing_promo = int(
    orders["promo_code"].isnull().sum()
)

orders["promo_code"] = (
    orders["promo_code"].fillna("")
)

record(
    "Missing promo codes",
    len(orders),
    missing_promo,
    0,
    "Replaced with empty string"
)

assert orders["delivered_minutes"].notna().all()

# ------------------------------------
# 8. Feature engineering
# ------------------------------------

orders["date"] = orders["created_ist"].dt.date

orders["hour"] = orders["created_ist"].dt.hour

orders["hour_band"] = orders["hour"].apply(
    lambda hour: "Night" if hour < 4 else "Day"
)

launch_date = pd.Timestamp("2026-09-28")

orders["since_launch"] = (
    orders["created_ist"] >= launch_date
).astype(int)

study_start = pd.Timestamp("2026-08-03")

orders["week"] = (
    (orders["created_ist"].dt.normalize() - study_start)
    .dt.days // 7 + 1
)

orders["on_time"] = (
    orders["delivered_minutes"]
    <= orders["promised_minutes"]
).astype(int)

# ------------------------------------
# 9. Final validation
# ------------------------------------

assert orders["order_id"].is_unique

assert orders["status"].eq("DELIVERED").all()

assert not orders["is_test"].any()

assert orders["city"].nunique() == 4

assert orders["created_ist"].notna().all()

# ------------------------------------
# 10. Save outputs
# ------------------------------------

orders.to_csv(
    PROCESSED / "cleaned_orders.csv",
    index=False
)

audit_df = pd.DataFrame(audit)

audit_df.to_csv(
    OUTPUTS / "data_quality_audit.csv",
    index=False
)

print("\nDATA CLEANING COMPLETED")

print("\nData Quality Audit:")
print(audit_df.to_string(index=False))

print("\nFinal delivered orders:", len(orders))

print("Duplicate rows removed:", duplicates_removed)

print("Raw UTC rows:", utc_count)

print(
    "Post-launch orders:",
    orders["since_launch"].sum()
)

print("\nPost-launch order distribution:")

print(
    orders[orders["since_launch"] == 1]
    ["hour_band"].value_counts()
)

print("\nCleaned dataset saved successfully.")