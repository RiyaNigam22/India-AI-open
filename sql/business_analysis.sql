-- ============================================================
-- Zippto Night Owl: 12 Business Questions (MySQL 8.0)
-- Definitions:
--   Night        = 00:00 to 03:59 IST (order_hour IN (0, 1, 2, 3))
--   Since launch = created_at_ist >= '2026-09-28 00:00:00'
--   Net Revenue  = 0.22 * (gmv - discount) + delivery_fee
--   Packaging    = ₹7.00 per order
--   Night Store  = ₹2,300 per night-enabled store per night
-- ============================================================

-- Q1. Total delivered orders after cleaning (all 16 weeks)
SELECT COUNT(*) AS delivered_orders_16w
FROM orders_clean_delivered;

-- Q2. Net GMV by city since launch (ranked)
SELECT
    RANK() OVER (ORDER BY SUM(net_gmv) DESC) AS city_rank,
    city,
    ROUND(SUM(net_gmv), 2) AS net_gmv_inr
FROM orders_clean_delivered
WHERE is_since_launch = 1
GROUP BY city
ORDER BY city_rank;

-- Q3. Share of orders since launch that are night orders (%)
SELECT
    ROUND(100.0 * SUM(CASE WHEN is_night = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS night_order_share_pct
FROM orders_clean_delivered
WHERE is_since_launch = 1;

-- Q4. Average order value (GMV) for Night vs Day since launch
SELECT
    CASE WHEN is_night = 1 THEN 'Night' ELSE 'Day' END AS segment,
    ROUND(AVG(gmv), 2) AS avg_order_value_inr
FROM orders_clean_delivered
WHERE is_since_launch = 1
GROUP BY segment;

-- Q5. On-time % (delivered_minutes <= promised_minutes) for Night vs Day
SELECT
    CASE WHEN is_night = 1 THEN 'Night' ELSE 'Day' END AS segment,
    ROUND(100.0 * SUM(CASE WHEN delivered_minutes <= promised_minutes THEN 1 ELSE 0 END) / COUNT(*), 2) AS on_time_pct
FROM orders_clean_delivered
WHERE is_since_launch = 1
GROUP BY segment;

-- Q6. Contribution margin per order for Night vs Day since launch (fixed for ONLY_FULL_GROUP_BY)
WITH launch_params AS (
    SELECT DATEDIFF(MAX(order_date), '2026-09-28') + 1 AS n_nights
    FROM orders_clean_delivered
    WHERE is_since_launch = 1
),
night_fixed_cost AS (
    SELECT COUNT(*) * MAX(p.n_nights) * 2300.0 AS total_night_store_cost
    FROM dim_stores s
    CROSS JOIN launch_params p
    WHERE s.night_enabled = 1
),
order_margins AS (
    SELECT
        is_night,
        (0.22 * (gmv - discount) + delivery_fee) - rider_cost_per_order - 7.0 AS var_cm
    FROM orders_clean_delivered
    WHERE is_since_launch = 1
)
SELECT
    CASE WHEN o.is_night = 1 THEN 'Night' ELSE 'Day' END AS segment,
    COUNT(*) AS orders,
    ROUND(
        CASE
            WHEN o.is_night = 1 THEN (SUM(o.var_cm) - MAX(f.total_night_store_cost)) / COUNT(*)
            ELSE AVG(o.var_cm)
        END,
        2
    ) AS contribution_margin_per_order_inr
FROM order_margins o
CROSS JOIN night_fixed_cost f
GROUP BY o.is_night;

-- Q7. City with the most negative contribution margin per night order
WITH launch_params AS (
    SELECT DATEDIFF(MAX(order_date), '2026-09-28') + 1 AS n_nights
    FROM orders_clean_delivered
    WHERE is_since_launch = 1
),
city_fixed_cost AS (
    SELECT
        s.city,
        COUNT(*) * MAX(p.n_nights) * 2300.0 AS city_night_store_cost
    FROM dim_stores s
    CROSS JOIN launch_params p
    WHERE s.night_enabled = 1
    GROUP BY s.city
),
city_night_orders AS (
    SELECT
        city,
        COUNT(*) AS night_orders,
        SUM((0.22 * (gmv - discount) + delivery_fee) - rider_cost_per_order - 7.0) AS total_var_cm
    FROM orders_clean_delivered
    WHERE is_since_launch = 1 AND is_night = 1
    GROUP BY city
)
SELECT
    n.city,
    n.night_orders,
    ROUND((n.total_var_cm - f.city_night_store_cost) / n.night_orders, 2) AS night_cm_per_order_inr
FROM city_night_orders n
JOIN city_fixed_cost f ON n.city = f.city
ORDER BY night_cm_per_order_inr ASC;
-- Q8. Night repeat rate (% of night customers with >= 2 night orders since launch)
WITH cust_night AS (
    SELECT
        customer_id,
        COUNT(*) AS night_order_cnt
    FROM orders_clean_delivered
    WHERE is_since_launch = 1 AND is_night = 1
    GROUP BY customer_id
)
SELECT
    ROUND(100.0 * SUM(CASE WHEN night_order_cnt >= 2 THEN 1 ELSE 0 END) / COUNT(*), 2) AS night_repeat_rate_pct
FROM cust_night;

-- Q9. Refund rate (refunded GMV as % of GMV) for Night vs Day since launch
SELECT
    CASE WHEN is_night = 1 THEN 'Night' ELSE 'Day' END AS segment,
    ROUND(100.0 * SUM(refund_gmv) / SUM(gmv), 2) AS refund_rate_pct
FROM orders_clean_delivered
WHERE is_since_launch = 1
GROUP BY segment;

-- Q10. Duplicate order rows removed (computed on raw_orders by (order_id, status))
SELECT
    COUNT(*) - COUNT(DISTINCT order_id, status) AS duplicate_rows_removed
FROM raw_orders;

-- Q11. Raw rows stamped in UTC
SELECT
    COUNT(*) AS raw_utc_rows
FROM raw_orders
WHERE created_at LIKE '%Z';

-- Q12. Experiment: night orders per assigned user & % lift
WITH assigned_users AS (
    SELECT
        experiment_group,
        COUNT(*) AS n_users
    FROM experiment_assignment
    GROUP BY experiment_group
),
group_orders AS (
    SELECT
        experiment_group,
        COUNT(*) AS night_orders
    FROM orders_clean_delivered
    WHERE is_since_launch = 1 AND is_night = 1
    GROUP BY experiment_group
),
group_rates AS (
    SELECT
        a.experiment_group,
        a.n_users,
        COALESCE(g.night_orders, 0) AS night_orders,
        COALESCE(g.night_orders, 0) / a.n_users AS orders_per_user
    FROM assigned_users a
    LEFT JOIN group_orders g ON a.experiment_group = g.experiment_group
)
SELECT
    c.orders_per_user AS control_orders_per_user,
    t.orders_per_user AS free_delivery_orders_per_user,
    ROUND(100.0 * (t.orders_per_user - c.orders_per_user) / c.orders_per_user, 2) AS lift_pct
FROM group_rates c
JOIN group_rates t
  ON c.experiment_group = 'control'
 AND t.experiment_group = 'free_delivery';