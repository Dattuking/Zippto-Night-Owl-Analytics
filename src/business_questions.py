from pathlib import Path
import sqlite3
import pandas as pd
import json

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"
SQL_DIR = ROOT / "sql"

SQL_DIR.mkdir(exist_ok=True)

# Connect to SQLite database
connection = sqlite3.connect(
    OUTPUTS / "zippto.db"
)

# ------------------------------------
# Define all 12 business questions
# ------------------------------------

questions = {

    1: {
        "question": "How many delivered orders after cleaning?",
        "query": """
            SELECT COUNT(*) AS delivered_orders
            FROM orders
        """
    },

    2: {
        "question": "Rank cities by net GMV since launch",
        "query": """
            SELECT
                city,
                ROUND(SUM(net_gmv), 2) AS net_gmv,
                RANK() OVER (
                    ORDER BY SUM(net_gmv) DESC
                ) AS city_rank
            FROM orders
            WHERE since_launch = 1
            GROUP BY city
            ORDER BY net_gmv DESC
        """
    },

    3: {
        "question": "Night orders share since launch",
        "query": """
            SELECT ROUND(
                100.0 * SUM(
                    CASE
                        WHEN hour_band = 'Night'
                        THEN 1
                        ELSE 0
                    END
                ) / COUNT(*), 2
            ) AS night_order_share_pct
            FROM orders
            WHERE since_launch = 1
        """
    },

    4: {
        "question": "Average order value by hour band",
        "query": """
            SELECT
                hour_band,
                ROUND(AVG(gmv), 2) AS aov
            FROM orders
            WHERE since_launch = 1
            GROUP BY hour_band
        """
    },

    5: {
        "question": "On-time delivery percentage by hour band",
        "query": """
            SELECT
                hour_band,
                ROUND(
                    100.0 * AVG(on_time), 2
                ) AS on_time_pct
            FROM orders
            WHERE since_launch = 1
            GROUP BY hour_band
        """
    },

    6: {
        "question": "Contribution margin per order",
        "query": """
            SELECT
                hour_band,
                COUNT(*) AS total_orders,
                ROUND(
                    SUM(contribution_margin), 2
                ) AS total_contribution,
                ROUND(
                    AVG(contribution_margin), 2
                ) AS margin_per_order
            FROM orders
            WHERE since_launch = 1
            GROUP BY hour_band
        """
    },

    7: {
        "question": "City with lowest night contribution margin",
        "query": """
            SELECT
                city,
                ROUND(
                    AVG(contribution_margin), 2
                ) AS margin_per_night_order
            FROM orders
            WHERE since_launch = 1
                AND hour_band = 'Night'
            GROUP BY city
            ORDER BY AVG(contribution_margin)
            LIMIT 1
        """
    },

    8: {
        "question": "Night customer repeat rate",
        "query": """
            WITH customer_night_orders AS (
                SELECT
                    customer_id,
                    COUNT(*) AS order_count
                FROM orders
                WHERE since_launch = 1
                    AND hour_band = 'Night'
                GROUP BY customer_id
            )
            SELECT
                COUNT(*) AS night_customers,
                SUM(
                    CASE
                        WHEN order_count >= 2
                        THEN 1
                        ELSE 0
                    END
                ) AS repeat_customers,
                ROUND(
                    100.0 * AVG(
                        CASE
                            WHEN order_count >= 2
                            THEN 1
                            ELSE 0
                        END
                    ), 2
                ) AS night_repeat_rate_pct
            FROM customer_night_orders
        """
    },

    9: {
        "question": "Refund rate by hour band",
        "query": """
            SELECT
                hour_band,
                ROUND(
                    100.0 * SUM(refund_amount)
                    / SUM(gmv), 2
                ) AS refund_rate_pct
            FROM orders
            WHERE since_launch = 1
            GROUP BY hour_band
        """
    },

    10: {
        "question": "How many duplicate order rows were removed?",
        "query": """
            SELECT affected AS duplicates_removed
            FROM data_quality
            WHERE issue = 'Duplicate order IDs'
        """
    },

    11: {
        "question": "How many raw rows contained UTC timestamps?",
        "query": """
            SELECT affected AS raw_utc_rows
            FROM data_quality
            WHERE issue = 'UTC timestamps'
        """
    },

    12: {
    "question": "Free delivery experiment frequency and lift",
    "query": """
        WITH assigned AS (
            SELECT
                experiment_group,
                COUNT(*) AS assigned_users
            FROM experiment_assignment
            GROUP BY experiment_group
        ),

        night_counts AS (
            SELECT
                experiment_group,
                COUNT(*) AS night_orders
            FROM orders
            WHERE since_launch = 1
                AND hour_band = 'Night'
            GROUP BY experiment_group
        ),

        metrics AS (
            SELECT
                a.experiment_group,
                1.0 * COALESCE(n.night_orders, 0)
                / a.assigned_users AS frequency
            FROM assigned a
            LEFT JOIN night_counts n
                ON a.experiment_group = n.experiment_group
        ),

        comparison AS (
            SELECT
                MAX(CASE
                    WHEN experiment_group = 'free_delivery'
                    THEN frequency
                END) AS free_freq,

                MAX(CASE
                    WHEN experiment_group = 'control'
                    THEN frequency
                END) AS control_freq

            FROM metrics
        )

        SELECT
            ROUND(free_freq, 6)
                AS free_delivery_frequency,

            ROUND(control_freq, 6)
                AS control_frequency,

            ROUND(
                100.0 * (free_freq / control_freq - 1),
                2
            ) AS lift_pct

        FROM comparison
    """
    }
}

# ------------------------------------
# Execute all queries
# ------------------------------------

answer_table = []
sql_statements = []

for number, details in questions.items():

    question = details["question"]
    query = details["query"].strip()

    result = pd.read_sql_query(
        query,
        connection
    )

    print("\n" + "=" * 70)
    print(f"QUESTION {number}")
    print(question)
    print("=" * 70)

    print(result.to_string(index=False))

    answer_table.append({
        "question_number": number,
        "question": question,
        "answer": json.dumps(
            result.to_dict("records")
        ),
        "sql_query": query
    })

    sql_statements.append(
        f"-- Question {number}: {question}\n"
        f"{query};\n"
    )

connection.close()

# ------------------------------------
# Save all 12 answers
# ------------------------------------

answer_df = pd.DataFrame(answer_table)

answer_df.to_csv(
    OUTPUTS / "business_answers.csv",
    index=False
)

# Save executable SQL file

with open(
    SQL_DIR / "business_questions.sql",
    "w",
    encoding="utf-8"
) as file:

    file.write("\n\n".join(sql_statements))

print("\n" + "=" * 70)

print("ALL 12 BUSINESS QUESTIONS COMPLETED")

print("Answers saved: outputs/business_answers.csv")

print("SQL saved: sql/business_questions.sql")

print("=" * 70)