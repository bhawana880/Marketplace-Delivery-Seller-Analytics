-- Question: which customer states get the most late deliveries? States under 300 orders are left out.
WITH delivered AS (
    SELECT customer_id,
           DATE(order_delivered_customer_date) > DATE(order_estimated_delivery_date) AS is_late
    FROM orders
    WHERE order_status = 'delivered' AND order_delivered_customer_date IS NOT NULL
)
SELECT customer_state,
       COUNT(*)                          AS orders,
       SUM(is_late)                      AS late_orders,
       ROUND(100.0 * AVG(is_late), 1)    AS late_pct,
       RANK() OVER (ORDER BY AVG(is_late) DESC) AS rate_rank
FROM delivered
JOIN customers USING (customer_id)
GROUP BY customer_state
HAVING COUNT(*) >= 300
ORDER BY rate_rank;
