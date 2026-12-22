from pathlib import Path
import sqlite3
import pandas as pd
import numpy as np
import json

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"

connection = sqlite3.connect(
    OUTPUTS / "zippto.db"
)

orders = pd.read_sql_query(
    "SELECT * FROM orders",
    connection
)

customers = pd.read_sql_query(
    "SELECT * FROM customers",
    connection
)

connection.close()

# -----------------------------------
# 1. Separate order periods
# -----------------------------------

post = orders[
    orders["since_launch"] == 1
].copy()

pre = orders[
    orders["since_launch"] == 0
].copy()

night = post[
    post["hour_band"] == "Night"
].copy()

day = post[
    post["hour_band"] == "Day"
].copy()

pre_day = pre[
    pre["hour_band"] == "Day"
].copy()

# -----------------------------------
# 2. Customer daytime behavior
# -----------------------------------

customer_behavior = customers[
    ["customer_id", "city"]
].copy()

night_counts = night.groupby(
    "customer_id"
).size()

day_counts = day.groupby(
    "customer_id"
).size()

pre_day_counts = pre_day.groupby(
    "customer_id"
).size()

customer_behavior["night_orders"] = (
    customer_behavior["customer_id"]
    .map(night_counts)
    .fillna(0)
)

customer_behavior["day_orders"] = (
    customer_behavior["customer_id"]
    .map(day_counts)
    .fillna(0)
)

customer_behavior["pre_day_orders"] = (
    customer_behavior["customer_id"]
    .map(pre_day_counts)
    .fillna(0)
)

customer_behavior["customer_type"] = np.where(
    customer_behavior["night_orders"] > 0,
    "Night Customer",
    "Non-Night Customer"
)

behavior_summary = customer_behavior.groupby(
    "customer_type"
).agg(
    customers=("customer_id", "count"),
    avg_night_orders=("night_orders", "mean"),
    avg_day_orders=("day_orders", "mean"),
    avg_pre_day_orders=("pre_day_orders", "mean")
).reset_index()

behavior_summary["day_order_change"] = (
    behavior_summary["avg_day_orders"]
    - behavior_summary["avg_pre_day_orders"]
)

# -----------------------------------
# 3. Prepare daily night demand
# -----------------------------------

night["date"] = pd.to_datetime(night["date"])

daily_demand = (
    night.groupby("date")
    .size()
    .rename("orders")
    .asfreq("D", fill_value=0)
)

# First six weeks for training
# Last two weeks for validation

train = daily_demand.iloc[:42]

test = daily_demand.iloc[42:]

# -----------------------------------
# 4. Model 1: Weekday average
# -----------------------------------

weekday_average = train.groupby(
    train.index.dayofweek
).mean()

weekday_predictions = np.array([
    weekday_average[date.dayofweek]
    for date in test.index
])

weekday_mae = np.mean(
    np.abs(
        test.values - weekday_predictions
    )
)

# -----------------------------------
# 5. Model 2: Seasonal naive
# -----------------------------------

seasonal_predictions = np.tile(
    train.iloc[-7:].values,
    int(np.ceil(len(test) / 7))
)[:len(test)]

seasonal_mae = np.mean(
    np.abs(
        test.values - seasonal_predictions
    )
)

# -----------------------------------
# 6. Select best forecast model
# -----------------------------------

if seasonal_mae < weekday_mae:

    best_model = "Seasonal Naive"

    validation_predictions = seasonal_predictions

else:

    best_model = "Weekday Average"

    validation_predictions = weekday_predictions

# -----------------------------------
# 7. Forecast next 28 days
# -----------------------------------

future_dates = pd.date_range(
    daily_demand.index.max()
    + pd.Timedelta(days=1),
    periods=28
)

if best_model == "Seasonal Naive":

    forecast = np.tile(
        daily_demand.iloc[-7:].values,
        4
    )

else:

    full_weekday_average = daily_demand.groupby(
        daily_demand.index.dayofweek
    ).mean()

    forecast = np.array([
        full_weekday_average[date.dayofweek]
        for date in future_dates
    ])

# -----------------------------------
# 8. Approximate prediction intervals
# -----------------------------------

residuals = (
    test.values - validation_predictions
)

lower_error = np.quantile(
    residuals, 0.025
)

upper_error = np.quantile(
    residuals, 0.975
)

forecast_df = pd.DataFrame({
    "date": future_dates,
    "forecast_orders": forecast,
    "lower_bound": np.maximum(
        0, forecast + lower_error
    ),
    "upper_bound": forecast + upper_error
})

# -----------------------------------
# 9. Validation results
# -----------------------------------

validation_df = pd.DataFrame({
    "date": test.index,
    "actual_orders": test.values,
    "weekday_prediction": weekday_predictions,
    "seasonal_prediction": seasonal_predictions
})

forecast_summary = {
    "best_model": best_model,
    "weekday_average_mae": float(weekday_mae),
    "seasonal_naive_mae": float(seasonal_mae),
    "forecast_days": 28,
    "forecast_total_orders": float(
        forecast.sum()
    ),
    "average_daily_forecast": float(
        forecast.mean()
    )
}

# -----------------------------------
# 10. Save outputs
# -----------------------------------

behavior_summary.to_csv(
    OUTPUTS / "customer_behavior.csv",
    index=False
)

daily_demand.rename_axis(
    "date"
).reset_index().to_csv(
    OUTPUTS / "historical_night_demand.csv",
    index=False
)

forecast_df.to_csv(
    OUTPUTS / "night_demand_forecast.csv",
    index=False
)

validation_df.to_csv(
    OUTPUTS / "forecast_validation.csv",
    index=False
)

with open(
    OUTPUTS / "forecast_summary.json",
    "w"
) as file:

    json.dump(
        forecast_summary,
        file,
        indent=4
    )

# -----------------------------------
# Display results
# -----------------------------------

print("\nCUSTOMER BEHAVIOR")

print(
    behavior_summary.round(4)
    .to_string(index=False)
)

print("\nFORECAST MODEL EVALUATION")

print(
    json.dumps(
        forecast_summary,
        indent=4
    )
)

print("\nFOUR-WEEK DEMAND FORECAST")

print(
    forecast_df.round(2)
    .to_string(index=False)
)

print("\nBONUS ANALYSIS COMPLETED")