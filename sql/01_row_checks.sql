-- WORKED EXAMPLE. Read it, run it, then explain every line in your own words.
-- Question: is there one row per order, and how many delivered orders have no delivery date?
SELECT
    COUNT(*)                                   AS order_rows,
    COUNT(DISTINCT order_id)                   AS unique_orders,
    SUM(order_status = 'delivered')            AS delivered_orders,
    SUM(order_status = 'delivered'
        AND order_delivered_customer_date IS NULL) AS delivered_without_date
FROM orders;
