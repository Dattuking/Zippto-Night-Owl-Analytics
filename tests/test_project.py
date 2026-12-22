from pathlib import Path
import sqlite3
import pandas as pd
import numpy as np
import json
import pytest

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"


@pytest.fixture(scope="module")
def orders():

    with sqlite3.connect(
        OUTPUTS / "zippto.db"
    ) as connection:

        return pd.read_sql_query(
            "SELECT * FROM orders",
            connection
        )


def test_delivered_orders(orders):

    assert len(orders) == 316981


def test_unique_order_ids(orders):

    assert orders["order_id"].is_unique


def test_delivered_status(orders):

    assert orders["status"].eq("DELIVERED").all()


def test_no_test_orders(orders):

    assert not orders["is_test"].any()


def test_city_standardization(orders):

    assert set(orders["city"]) == {
        "Bengaluru",
        "Mumbai",
        "Gurugram",
        "Hyderabad"
    }


def test_refund_validation(orders):

    assert orders["refund_amount"].ge(0).all()

    assert (
        orders["refund_amount"] <= orders["gmv"]
    ).all()


def test_net_gmv(orders):

    assert np.allclose(
        orders["net_gmv"],
        orders["gmv"] - orders["refund_amount"]
    )


def test_post_launch_orders(orders):

    post = orders[
        orders["since_launch"] == 1
    ]

    assert len(post) == 173726


def test_night_orders(orders):

    night = orders[
        (orders["since_launch"] == 1)
        & (orders["hour_band"] == "Night")
    ]

    assert len(night) == 29343

    assert night["hour"].between(0, 3).all()


def test_contribution_margin(orders):

    expected = (
        orders["net_revenue"]
        - orders["total_cost"]
    )

    assert np.allclose(
        orders["contribution_margin"],
        expected
    )


def test_fixed_store_cost(orders):

    ledger = pd.read_csv(
        OUTPUTS / "store_nights.csv"
    )

    expected = 16 * 56 * 2300

    assert len(ledger) == 896

    assert np.isclose(
        ledger["night_store_cost"].sum(),
        expected
    )

    assert np.isclose(
        orders["night_store_cost"].sum(),
        expected
    )


def test_night_margin(orders):

    night = orders[
        (orders["since_launch"] == 1)
        & (orders["hour_band"] == "Night")
    ]

    assert round(
        night["contribution_margin"].mean(), 2
    ) == -21.52


def test_business_answers():

    answers = pd.read_csv(
        OUTPUTS / "business_answers.csv"
    )

    assert len(answers) == 12

    assert set(
        answers["question_number"]
    ) == set(range(1, 13))

    # Execute each saved query again
    # and compare against its saved answer.

    with sqlite3.connect(
        OUTPUTS / "zippto.db"
    ) as connection:

        for _, row in answers.iterrows():

            actual = pd.read_sql_query(
                row["sql_query"],
                connection
            )

            expected = pd.DataFrame(
                json.loads(row["answer"])
            )

            pd.testing.assert_frame_equal(
                actual,
                expected,
                check_dtype=False
            )


def test_experiment():

    with open(
        OUTPUTS / "experiment_summary.json"
    ) as file:

        summary = json.load(file)

    assert summary["total_assigned_users"] == 42000

    assert round(
        summary["frequency_lift_pct"], 2
    ) == 14.85

    assert summary["lift_ci_lower"] > 0


def test_forecast():

    forecast = pd.read_csv(
        OUTPUTS / "night_demand_forecast.csv"
    )

    assert len(forecast) == 28

    assert forecast["forecast_orders"].sum() == 14152

    assert forecast["forecast_orders"].ge(0).all()


def test_ai_validation():

    with open(
        OUTPUTS / "ai_validation.json"
    ) as file:

        result = json.load(file)

    assert result["validated_result"] == 316981

    assert result["overcount"] == 2413


def test_reports_exist():

    for filename in [
        "Final_Report.pdf",
        "CFO_Memo.pdf"
    ]:

        path = ROOT / "reports" / filename

        assert path.exists()

        assert path.stat().st_size > 0