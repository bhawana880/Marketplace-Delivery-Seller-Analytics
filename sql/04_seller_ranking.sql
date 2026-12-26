-- Question: which sellers are behind the late orders, and how concentrated are they?
-- Trap: an order can hold several items, so reduce to one row per order and seller first.
--       An order with two sellers counts once for each of them.
WITH delivered AS (
    SELECT order_id,
           DATE(order_delivered_customer_date) > DATE(order_estimated_delivery_date) AS is_late
    FROM orders
    WHERE order_status = 'delivered' AND order_delivered_customer_date IS NOT NULL
),
order_seller AS (
    SELECT DISTINCT order_id, seller_id FROM order_items
),
seller AS (
    SELECT seller_id, COUNT(*) AS orders, SUM(is_late) AS late_orders
    FROM delivered
    JOIN order_seller USING (order_id)
    GROUP BY seller_id
)
SELECT
    RANK() OVER (ORDER BY late_orders DESC)                              AS late_rank,
    ROW_NUMBER() OVER (ORDER BY late_orders DESC, seller_id)             AS seller_no,
    seller_id,
    orders,
    late_orders,
    ROUND(100.0 * late_orders / orders, 1)                               AS late_pct,
    ROUND(100.0 * SUM(late_orders) OVER (ORDER BY late_orders DESC, seller_id)
          / SUM(late_orders) OVER (), 1)                                 AS running_share_of_late,
    ROUND(100.0 * SUM(orders) OVER (ORDER BY late_orders DESC, seller_id)
          / SUM(orders) OVER (), 1)                                      AS running_share_of_orders
FROM seller
ORDER BY seller_no;
