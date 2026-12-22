from pathlib import Path
import sqlite3
import pandas as pd
import numpy as np
from scipy import stats
import json

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"

connection = sqlite3.connect(
    OUTPUTS / "zippto.db"
)

# -----------------------------------
# 1. Load experiment data
# -----------------------------------

orders = pd.read_sql_query(
    "SELECT * FROM orders",
    connection
)

assignments = pd.read_sql_query("""
    SELECT
        e.customer_id,
        e.experiment_group,
        c.city,
        c.signup_date
    FROM experiment_assignment e
    JOIN customers c
        ON e.customer_id = c.customer_id
""", connection)

connection.close()

assert assignments["customer_id"].is_unique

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

# -----------------------------------
# 2. Randomization check
# -----------------------------------

group_sizes = (
    assignments["experiment_group"]
    .value_counts()
)

print("\nEXPERIMENT GROUP SIZES")
print(group_sizes)

srm_test = stats.chisquare(group_sizes)

print("\nSAMPLE RATIO MISMATCH TEST")
print("Chi-square:", srm_test.statistic)
print("P-value:", srm_test.pvalue)

city_distribution = pd.crosstab(
    assignments["city"],
    assignments["experiment_group"]
)

city_test = stats.chi2_contingency(
    city_distribution
)

print("\nCITY DISTRIBUTION")
print(city_distribution)

print(
    "\nCity balance p-value:",
    city_test.pvalue
)

# -----------------------------------
# 3. Create user-level metrics
# -----------------------------------

night_metrics = night.groupby(
    "customer_id"
).agg(
    night_orders=("order_id", "count"),
    night_gmv=("gmv", "sum"),
    night_margin=("contribution_margin", "sum"),
    variable_margin=("variable_margin", "sum")
).reset_index()

user_metrics = assignments.merge(
    night_metrics,
    on="customer_id",
    how="left",
    validate="one_to_one"
)

metric_columns = [
    "night_orders",
    "night_gmv",
    "night_margin",
    "variable_margin"
]

user_metrics[metric_columns] = (
    user_metrics[metric_columns].fillna(0)
)

# Include users with zero orders.

user_metrics["converted"] = (
    user_metrics["night_orders"] > 0
).astype(int)

day_counts = day.groupby(
    "customer_id"
).size()

user_metrics["day_orders"] = (
    user_metrics["customer_id"]
    .map(day_counts)
    .fillna(0)
)

pre_counts = pre.groupby(
    "customer_id"
).size()

pre_gmv = pre.groupby(
    "customer_id"
)["gmv"].sum()

user_metrics["pre_orders"] = (
    user_metrics["customer_id"]
    .map(pre_counts)
    .fillna(0)
)

user_metrics["pre_gmv"] = (
    user_metrics["customer_id"]
    .map(pre_gmv)
    .fillna(0)
)

user_metrics["tenure_days"] = (
    pd.Timestamp("2026-09-28")
    - pd.to_datetime(
        user_metrics["signup_date"]
    )
).dt.days

# -----------------------------------
# 4. Separate experiment groups
# -----------------------------------

treatment = user_metrics[
    user_metrics["experiment_group"]
    == "free_delivery"
]

control = user_metrics[
    user_metrics["experiment_group"]
    == "control"
]

# -----------------------------------
# 5. User-level statistical testing
# -----------------------------------

def compare_means(metric_name, column):

    x = treatment[column].to_numpy(
        dtype=float
    )

    y = control[column].to_numpy(
        dtype=float
    )

    treatment_mean = x.mean()
    control_mean = y.mean()

    difference = treatment_mean - control_mean

    standard_error = np.sqrt(
        x.var(ddof=1) / len(x)
        + y.var(ddof=1) / len(y)
    )

    ci_lower = difference - 1.96 * standard_error
    ci_upper = difference + 1.96 * standard_error

    test = stats.ttest_ind(
        x,
        y,
        equal_var=False
    )

    return {
        "metric": metric_name,
        "free_delivery": treatment_mean,
        "control": control_mean,
        "difference": difference,
        "ci_lower": ci_lower,
        "ci_upper": ci_upper,
        "p_value": test.pvalue,
        "significant": test.pvalue < 0.05
    }

results = [
    compare_means(
        "Night conversion",
        "converted"
    ),
    compare_means(
        "Night orders per assigned user",
        "night_orders"
    ),
    compare_means(
        "Night GMV per assigned user",
        "night_gmv"
    ),
    compare_means(
        "Night margin per assigned user",
        "night_margin"
    ),
    compare_means(
        "Variable margin per assigned user",
        "variable_margin"
    ),
    compare_means(
        "Day orders per assigned user",
        "day_orders"
    )
]

# -----------------------------------
# 6. Ratio metric analysis
# -----------------------------------

# Ratio of totals with user-level
# delta-method standard errors.

def ratio_statistics(group, numerator, denominator):

    x = group[numerator].to_numpy(dtype=float)
    y = group[denominator].to_numpy(dtype=float)

    ratio = x.mean() / y.mean()

    influence = (
        x - ratio * y
    ) / y.mean()

    variance = (
        influence.var(ddof=1) / len(group)
    )

    return ratio, variance


def compare_ratios(name, numerator, denominator):

    t_ratio, t_variance = ratio_statistics(
        treatment, numerator, denominator
    )

    c_ratio, c_variance = ratio_statistics(
        control, numerator, denominator
    )

    difference = t_ratio - c_ratio

    se = np.sqrt(t_variance + c_variance)

    p_value = 2 * stats.norm.sf(
        abs(difference / se)
    )

    return {
        "metric": name,
        "free_delivery": t_ratio,
        "control": c_ratio,
        "difference": difference,
        "ci_lower": difference - 1.96 * se,
        "ci_upper": difference + 1.96 * se,
        "p_value": p_value,
        "significant": p_value < 0.05
    }


results.append(
    compare_ratios(
        "Night AOV",
        "night_gmv",
        "night_orders"
    )
)

results.append(
    compare_ratios(
        "Night margin per order",
        "night_margin",
        "night_orders"
    )
)

experiment_results = pd.DataFrame(results)

# -----------------------------------
# 7. Order frequency lift
# -----------------------------------

t_frequency = treatment["night_orders"].mean()
c_frequency = control["night_orders"].mean()

frequency_lift = (
    t_frequency / c_frequency - 1
) * 100

relative_se = np.sqrt(
    treatment["night_orders"].var(ddof=1)
    / len(treatment)
    / t_frequency**2

    + control["night_orders"].var(ddof=1)
    / len(control)
    / c_frequency**2
)

log_ratio = np.log(
    t_frequency / c_frequency
)

lift_ci_lower = (
    np.exp(log_ratio - 1.96 * relative_se) - 1
) * 100

lift_ci_upper = (
    np.exp(log_ratio + 1.96 * relative_se) - 1
) * 100

# -----------------------------------
# 8. Pre-experiment balance checks
# -----------------------------------

balance = []

for column in [
    "pre_orders",
    "pre_gmv",
    "tenure_days"
]:

    x = treatment[column]
    y = control[column]

    pooled_sd = np.sqrt(
        (x.var() + y.var()) / 2
    )

    smd = (
        x.mean() - y.mean()
    ) / pooled_sd

    balance.append({
        "metric": column,
        "free_delivery": x.mean(),
        "control": y.mean(),
        "standardized_mean_difference": smd,
        "p_value": stats.ttest_ind(
            x, y, equal_var=False
        ).pvalue
    })

balance_results = pd.DataFrame(balance)

# -----------------------------------
# 9. Delivery fee compliance
# -----------------------------------

compliance = night.groupby(
    "experiment_group"
).agg(
    orders=("order_id", "count"),
    avg_delivery_fee=("delivery_fee", "mean"),
    zero_fee_pct=(
        "delivery_fee",
        lambda x: 100 * x.eq(0).mean()
    )
).reset_index()

# -----------------------------------
# 10. Weekly novelty effect
# -----------------------------------

weekly_results = []
weekly_matrix = []

for week in range(9, 17):

    counts = night[
        night["week"] == week
    ].groupby("customer_id").size()

    all_counts = (
        user_metrics["customer_id"]
        .map(counts)
        .fillna(0)
        .to_numpy()
    )

    weekly_matrix.append(all_counts)

    t = all_counts[
        user_metrics["experiment_group"]
        .eq("free_delivery").to_numpy()
    ]

    c = all_counts[
        user_metrics["experiment_group"]
        .eq("control").to_numpy()
    ]

    difference = t.mean() - c.mean()

    se = np.sqrt(
        t.var(ddof=1) / len(t)
        + c.var(ddof=1) / len(c)
    )

    weekly_results.append({
        "week": week,
        "free_delivery_frequency": t.mean(),
        "control_frequency": c.mean(),
        "difference": difference,
        "lift_pct": (
            t.mean() / c.mean() - 1
        ) * 100,
        "ci_lower": difference - 1.96 * se,
        "ci_upper": difference + 1.96 * se,
        "p_value": stats.ttest_ind(
            t, c, equal_var=False
        ).pvalue
    })

weekly_results = pd.DataFrame(
    weekly_results
)

# Test decline using each user's slope.
# Preserves within-user weekly correlation.

week_axis = np.arange(8) - 3.5

slopes = (
    np.array(weekly_matrix).T @ week_axis
    / (week_axis @ week_axis)
)

t_slopes = slopes[
    user_metrics["experiment_group"]
    .eq("free_delivery").to_numpy()
]

c_slopes = slopes[
    user_metrics["experiment_group"]
    .eq("control").to_numpy()
]

novelty_test = stats.ttest_ind(
    t_slopes,
    c_slopes,
    equal_var=False
)

# -----------------------------------
# 11. Save results
# -----------------------------------

experiment_results.to_csv(
    OUTPUTS / "experiment_results.csv",
    index=False
)

balance_results.to_csv(
    OUTPUTS / "experiment_balance.csv",
    index=False
)

weekly_results.to_csv(
    OUTPUTS / "weekly_experiment.csv",
    index=False
)

compliance.to_csv(
    OUTPUTS / "experiment_compliance.csv",
    index=False
)

summary = {
    "total_assigned_users": len(user_metrics),
    "free_delivery_users": len(treatment),
    "control_users": len(control),
    "srm_p_value": float(srm_test.pvalue),
    "city_balance_p_value": float(city_test.pvalue),
    "frequency_lift_pct": float(frequency_lift),
    "lift_ci_lower": float(lift_ci_lower),
    "lift_ci_upper": float(lift_ci_upper),
    "weekly_effect_slope": float(
        t_slopes.mean() - c_slopes.mean()
    ),
    "novelty_p_value": float(novelty_test.pvalue)
}

with open(
    OUTPUTS / "experiment_summary.json",
    "w"
) as file:

    json.dump(summary, file, indent=4)

# -----------------------------------
# 12. Display results
# -----------------------------------

print("\nRANDOMIZATION BALANCE")
print(balance_results.to_string(index=False))

print("\nDELIVERY FEE COMPLIANCE")
print(compliance.to_string(index=False))

print("\nEXPERIMENT RESULTS")
print(experiment_results.to_string(index=False))

print("\nWEEKLY NOVELTY EFFECT")
print(weekly_results.to_string(index=False))

print("\nEXPERIMENT SUMMARY")
print(json.dumps(summary, indent=4))

print("\nEXPERIMENT ANALYSIS COMPLETED")