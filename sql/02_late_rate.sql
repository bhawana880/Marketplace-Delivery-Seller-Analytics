-- Question: what % of delivered orders arrived after the promised date?
-- Rule: "late" = delivered on a later DATE than promised. The promise has no time of day,
--       so an order that arrives at 3 PM on the promised day is on time.
SELECT
    COUNT(*)                          AS delivered_orders,
    SUM(DATE(order_delivered_customer_date) > DATE(order_estimated_delivery_date)) AS late_orders,
    ROUND(100.0 * SUM(DATE(order_delivered_customer_date) > DATE(order_estimated_delivery_date))
          / COUNT(*), 2)              AS late_pct
FROM orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL;
