from pathlib import Path
import pandas as pd
import json

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "raw"

# Load all datasets
orders = pd.read_csv(DATA_DIR / "orders.csv")
customers = pd.read_csv(DATA_DIR / "customers.csv")
stores = pd.read_csv(DATA_DIR / "stores.csv")
riders = pd.read_csv(DATA_DIR / "riders.csv")
experiment = pd.read_csv(DATA_DIR / "experiment_assignment.csv")
rider_cost = pd.read_csv(DATA_DIR / "cost_rider_by_hour.csv")

with open(DATA_DIR / "cost_sheet.json") as file:
    cost_sheet = json.load(file)

datasets = {
    "Orders": orders,
    "Customers": customers,
    "Stores": stores,
    "Riders": riders,
    "Experiment": experiment,
    "Rider Cost": rider_cost
}

# Inspect each dataset
for name, df in datasets.items():
    print(f"\n{'=' * 60}")
    print(f"DATASET: {name}")
    print(f"Rows: {df.shape[0]:,}")
    print(f"Columns: {df.shape[1]}")
    print("\nColumn names:")
    print(df.columns.tolist())
    print("\nMissing values:")
    print(df.isnull().sum())
    print("\nDuplicate rows:", df.duplicated().sum())
    print("\nSample records:")
    print(df.head())

# Inspect order-specific issues
print("\nORDER STATUS:")
print(orders["status"].value_counts())

print("\nCITY SPELLINGS:")
print(orders["city"].value_counts())

print("\nSOURCE SYSTEMS:")
print(orders["source_system"].value_counts())

print("\nTEST ORDERS:")
print(orders["is_test"].value_counts())

print("\nDUPLICATE ORDER IDs:")
print(orders.duplicated(subset=["order_id"]).sum())

print("\nUTC TIMESTAMPS:")
print(orders["created_at"].str.endswith("Z").sum())

print("\nCOST SHEET:")
print(json.dumps(cost_sheet, indent=4))