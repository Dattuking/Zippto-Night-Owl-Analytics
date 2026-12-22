-- Question 1: How many delivered orders after cleaning?
SELECT COUNT(*) AS delivered_orders
            FROM orders;


-- Question 2: Rank cities by net GMV since launch
SELECT
                city,
                ROUND(SUM(net_gmv), 2) AS net_gmv,
                RANK() OVER (
                    ORDER BY SUM(net_gmv) DESC
                ) AS city_rank
            FROM orders
            WHERE since_launch = 1
            GROUP BY city
            ORDER BY net_gmv DESC;


-- Question 3: Night orders share since launch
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
            WHERE since_launch = 1;


-- Question 4: Average order value by hour band
SELECT
                hour_band,
                ROUND(AVG(gmv), 2) AS aov
            FROM orders
            WHERE since_launch = 1
            GROUP BY hour_band;


-- Question 5: On-time delivery percentage by hour band
SELECT
                hour_band,
                ROUND(
                    100.0 * AVG(on_time), 2
                ) AS on_time_pct
            FROM orders
            WHERE since_launch = 1
            GROUP BY hour_band;


-- Question 6: Contribution margin per order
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
            GROUP BY hour_band;


-- Question 7: City with lowest night contribution margin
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
            LIMIT 1;


-- Question 8: Night customer repeat rate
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
            FROM customer_night_orders;


-- Question 9: Refund rate by hour band
SELECT
                hour_band,
                ROUND(
                    100.0 * SUM(refund_amount)
                    / SUM(gmv), 2
                ) AS refund_rate_pct
            FROM orders
            WHERE since_launch = 1
            GROUP BY hour_band;


-- Question 10: How many duplicate order rows were removed?
SELECT affected AS duplicates_removed
            FROM data_quality
            WHERE issue = 'Duplicate order IDs';


-- Question 11: How many raw rows contained UTC timestamps?
SELECT affected AS raw_utc_rows
            FROM data_quality
            WHERE issue = 'UTC timestamps';


-- Question 12: Free delivery experiment frequency and lift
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

        FROM comparison;
