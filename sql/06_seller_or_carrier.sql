-- Question: is lateness caused by sellers handing parcels over late, or by what happens after?
-- "Late handover" = the carrier received the parcel after the seller's shipping limit.
WITH delivered AS (
    SELECT order_id, order_delivered_carrier_date AS handed_over_at,
           DATE(order_delivered_customer_date) > DATE(order_estimated_delivery_date) AS is_late
    FROM orders
    WHERE order_status = 'delivered'
      AND order_delivered_customer_date IS NOT NULL
      AND order_delivered_carrier_date IS NOT NULL
),
order_seller AS (
    SELECT order_id, seller_id, MAX(shipping_limit_date) AS shipping_limit
    FROM order_items
    GROUP BY order_id, seller_id
)
SELECT
    CASE WHEN handed_over_at > shipping_limit THEN 'Seller handed over late'
         ELSE 'Seller handed over on time' END                        AS handover,
    COUNT(*)                                                          AS order_sellers,
    SUM(is_late)                                                      AS late_deliveries,
    ROUND(100.0 * AVG(is_late), 1)                                    AS late_pct,
    ROUND(100.0 * SUM(is_late) / SUM(SUM(is_late)) OVER (), 1)        AS share_of_all_late
FROM delivered
JOIN order_seller USING (order_id)
GROUP BY handover;
