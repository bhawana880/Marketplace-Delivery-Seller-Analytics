"""Prepare the dashboard data.

1. powerbi/data/*.csv     three clean tables for Power BI
2. dashboard/index.html   the web dashboard, with grouped data stored inside the page
"""
import csv
import json
import os
import sqlite3
from collections import defaultdict

con = sqlite3.connect("olist.db")
con.executescript("""
CREATE TEMP TABLE score AS
SELECT order_id, AVG(review_score) AS review_score FROM reviews GROUP BY order_id;

CREATE TEMP TABLE fact_orders AS
SELECT o.order_id, c.customer_unique_id AS customer,
       DATE(o.order_purchase_timestamp) AS order_date,
       c.customer_state,
       JULIANDAY(DATE(o.order_delivered_customer_date))
         - JULIANDAY(DATE(o.order_estimated_delivery_date)) AS days_vs_promise,
       s.review_score,
       ROW_NUMBER() OVER (PARTITION BY c.customer_unique_id
                          ORDER BY o.order_purchase_timestamp, o.order_id) AS customer_order_no,
       o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL AS is_delivered,
       o.order_delivered_carrier_date AS handed_over_at
FROM orders o JOIN customers c USING (customer_id) LEFT JOIN score s USING (order_id);

CREATE TEMP TABLE fact_order_sellers AS
SELECT i.order_id, i.seller_id, f.order_date,
       f.days_vs_promise > 0 AS is_late,
       f.handed_over_at > MAX(i.shipping_limit_date) AS late_handover,
       f.review_score
FROM order_items i JOIN fact_orders f USING (order_id)
WHERE f.is_delivered
GROUP BY i.order_id, i.seller_id;
""")


def rows(query):
    return con.execute(query).fetchall()


def save(name, header, data):
    with open(f"powerbi/data/{name}.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(data)
    print(f"powerbi/data/{name}.csv: {len(data):,} rows")


# ---------- 1. Power BI tables ----------
os.makedirs("powerbi/data", exist_ok=True)
save("orders", ["order_id", "customer", "order_date", "customer_state", "is_delivered", "is_late",
                "days_late", "delivery_group", "group_order", "review_score", "customer_order_no", "came_back"],
     rows("""
     SELECT order_id, customer, order_date, customer_state, is_delivered,
            CASE WHEN is_delivered THEN days_vs_promise > 0 END,
            CASE WHEN is_delivered THEN CAST(MAX(days_vs_promise, 0) AS INT) END,
            CASE WHEN NOT is_delivered THEN 'Not delivered'
                 WHEN days_vs_promise <= 0 THEN 'On time'
                 WHEN days_vs_promise <= 3 THEN '1-3 days late'
                 WHEN days_vs_promise <= 7 THEN '4-7 days late'
                 WHEN days_vs_promise <= 14 THEN '8-14 days late'
                 ELSE '15+ days late' END,
            CASE WHEN NOT is_delivered THEN 9
                 WHEN days_vs_promise <= 0 THEN 0
                 WHEN days_vs_promise <= 3 THEN 1
                 WHEN days_vs_promise <= 7 THEN 2
                 WHEN days_vs_promise <= 14 THEN 3
                 ELSE 4 END,
            review_score, customer_order_no,
            customer_order_no = 1 AND LEAD(order_id) OVER (PARTITION BY customer ORDER BY customer_order_no) IS NOT NULL
     FROM fact_orders"""))
save("order_sellers", ["order_id", "seller_id", "order_date", "is_late", "handover", "review_score"],
     rows("""
     SELECT order_id, seller_id, order_date, is_late,
            CASE late_handover WHEN 1 THEN 'Handed over late' WHEN 0 THEN 'Handed over on time' ELSE 'Not recorded' END,
            review_score
     FROM fact_order_sellers"""))
save("sellers", ["seller_id", "seller_city", "seller_state"],
     rows("SELECT seller_id, seller_city, seller_state FROM sellers"))

# ---------- 2. Web dashboard ----------
# Group the orders by month, state and delay so the page can filter without holding every order.
cube = defaultdict(lambda: [0, 0, 0, 0, 0])     # orders, reviewed, score total, scored 2 or less, days late
for month, state, days, score in rows("""
        SELECT SUBSTR(order_date, 1, 7), customer_state, days_vs_promise, review_score
        FROM fact_orders WHERE is_delivered"""):
    group = 0 if days <= 0 else 1 if days <= 3 else 2 if days <= 7 else 3 if days <= 14 else 4
    c = cube[month, state, group]
    c[0] += 1
    c[4] += max(int(days), 0)
    if score is not None:
        c[1] += 1
        c[2] += score
        c[3] += score <= 2

# Customers by the month and state of their first order, and how many of them came back
people = rows("""
    SELECT SUBSTR(order_date, 1, 7), customer_state, COUNT(*)
    FROM fact_orders WHERE customer_order_no = 1 GROUP BY 1, 2""")
repeat = {(m, s): n for m, s, n in rows("""
    SELECT SUBSTR(f.order_date, 1, 7), f.customer_state, COUNT(*)
    FROM fact_orders f JOIN fact_orders s ON s.customer = f.customer AND s.customer_order_no = 2
    WHERE f.customer_order_no = 1 GROUP BY 1, 2""")}

sellers = rows("""
    SELECT p.seller_id, s.seller_state, COUNT(*), SUM(is_late), SUM(late_handover IS 1),
           SUM(late_handover IS 1 AND is_late), COUNT(review_score), ROUND(SUM(review_score), 2),
           SUM(late_handover IS 0), SUM(late_handover IS 0 AND is_late)
    FROM fact_order_sellers p JOIN sellers s USING (seller_id)
    GROUP BY p.seller_id ORDER BY SUM(is_late) DESC, p.seller_id""")
short = [s[0][:8] for s in sellers]
assert len(set(short)) == len(short), "short seller codes are not unique"

data = {
    "cube": [[m, s, g, *(round(x, 2) for x in v)] for (m, s, g), v in sorted(cube.items())],
    "people": [[m, s, n, repeat.get((m, s), 0)] for m, s, n in people],
    "sellers": [[code, *s[1:]] for code, s in zip(short, sellers)],
}
con.close()

with open("dashboard/template.html", encoding="utf-8") as f:
    page = f.read()
assert page.count("/*DATA*/") == 1
page = page.replace("/*DATA*/", json.dumps(data, separators=(",", ":")))
with open("dashboard/index.html", "w", encoding="utf-8") as f:
    f.write(page)
print(f"dashboard/index.html: {len(page) / 1024:,.0f} KB")
