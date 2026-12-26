-- Question: when do deliveries slip? Months with fewer than 100 orders are left out.
WITH delivered AS (
    SELECT STRFTIME('%Y-%m', order_purchase_timestamp) AS month,
           DATE(order_delivered_customer_date) > DATE(order_estimated_delivery_date) AS is_late
    FROM orders
    WHERE order_status = 'delivered' AND order_delivered_customer_date IS NOT NULL
),
monthly AS (
    SELECT month, COUNT(*) AS orders, SUM(is_late) AS late_orders, 100.0 * AVG(is_late) AS late_pct
    FROM delivered
    GROUP BY month
    HAVING COUNT(*) >= 100
)
SELECT month, orders, late_orders,
       ROUND(late_pct, 1)                                          AS late_pct,
       ROUND(late_pct - LAG(late_pct) OVER (ORDER BY month), 1)    AS change_in_points
FROM monthly
ORDER BY month;
