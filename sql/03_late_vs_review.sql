-- Question: how much lower do customers score late orders?
-- Trap: 547 orders have more than one review. Averaging per order first keeps one row per order.
WITH delivered AS (
    SELECT order_id,
           DATE(order_delivered_customer_date) > DATE(order_estimated_delivery_date) AS is_late
    FROM orders
    WHERE order_status = 'delivered' AND order_delivered_customer_date IS NOT NULL
),
order_score AS (
    SELECT order_id, AVG(review_score) AS score
    FROM reviews
    GROUP BY order_id
)
SELECT
    CASE WHEN is_late THEN 'Late' ELSE 'On time' END AS delivery,
    COUNT(*)                              AS reviewed_orders,
    ROUND(AVG(score), 2)                  AS avg_score,
    ROUND(100.0 * AVG(score <= 2), 1)     AS low_score_pct
FROM delivered
JOIN order_score USING (order_id)
GROUP BY is_late;
