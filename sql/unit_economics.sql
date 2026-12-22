-- City-wise economics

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
;

-- Hourly economics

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
;

-- Weekly economics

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
;

-- Overall financial summary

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
;
