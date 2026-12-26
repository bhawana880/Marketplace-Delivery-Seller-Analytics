-- Question: how many people bought again, and how long did they take?
-- Trap: customer_id is new for every order. The person is customer_unique_id.
WITH numbered AS (
    SELECT c.customer_unique_id AS person,
           o.order_purchase_timestamp AS bought_at,
           ROW_NUMBER() OVER w AS order_no,
           LAG(o.order_purchase_timestamp) OVER w AS previous_at
    FROM orders o
    JOIN customers c USING (customer_id)
    WINDOW w AS (PARTITION BY c.customer_unique_id ORDER BY o.order_purchase_timestamp, o.order_id)
)
SELECT
    COUNT(DISTINCT person)                                           AS people,
    SUM(order_no = 2)                                                AS repeat_buyers,
    ROUND(100.0 * SUM(order_no = 2) / COUNT(DISTINCT person), 2)     AS repeat_pct,
    ROUND(AVG(CASE WHEN order_no = 2
              THEN JULIANDAY(bought_at) - JULIANDAY(previous_at) END), 0) AS avg_days_to_second_order
FROM numbered;
