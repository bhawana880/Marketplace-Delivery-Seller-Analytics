"""Work the main numbers out again in Pandas, from the raw tables, and compare with the SQL results.

Run the queries first (python run_all.py does everything in order).
"""
import csv
import sqlite3
import sys

import pandas as pd

con = sqlite3.connect("olist.db")
orders = pd.read_sql("SELECT * FROM orders", con)
items = pd.read_sql("SELECT order_id, seller_id, shipping_limit_date FROM order_items", con)
reviews = pd.read_sql("SELECT order_id, review_score FROM reviews", con)
customers = pd.read_sql("SELECT customer_id, customer_unique_id, customer_state FROM customers", con)
con.close()


def sql(name):
    with open(f"results/{name}.csv", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


for col in ["order_purchase_timestamp", "order_delivered_customer_date",
            "order_estimated_delivery_date", "order_delivered_carrier_date"]:
    orders[col] = pd.to_datetime(orders[col])
items["shipping_limit_date"] = pd.to_datetime(items["shipping_limit_date"])

# Delivered orders and the late flag (compare dates, not times)
d = orders[(orders.order_status == "delivered") & orders.order_delivered_customer_date.notna()].copy()
d["late"] = d.order_delivered_customer_date.dt.normalize() > d.order_estimated_delivery_date.dt.normalize()

checks = []


def check(label, mine, theirs, tolerance=0.0501):
    checks.append((label, float(mine), float(theirs), abs(float(mine) - float(theirs)) <= tolerance))


r = sql("02_late_rate")[0]
check("Delivered orders", len(d), r["delivered_orders"], 0)
check("Late orders", d.late.sum(), r["late_orders"], 0)
check("Late %", d.late.mean() * 100, r["late_pct"], 0.0051)

score = reviews.groupby("order_id").review_score.mean().rename("score")
rated = d.merge(score, on="order_id")
for row in sql("03_late_vs_review"):
    part = rated[rated.late == (row["delivery"] == "Late")]
    check(f"Average score, {row['delivery'].lower()}", part.score.mean(), row["avg_score"], 0.0051)
    check(f"Scored 2 or less %, {row['delivery'].lower()}", (part.score <= 2).mean() * 100, row["low_score_pct"])

pairs = items.groupby(["order_id", "seller_id"], as_index=False).shipping_limit_date.max().merge(d, on="order_id")
seller = pairs.groupby("seller_id").late.agg(["size", "sum"]).sort_values("sum", ascending=False)
share = seller["sum"].cumsum() / seller["sum"].sum()
rows = sql("04_seller_ranking")
check("Sellers", len(seller), len(rows), 0)
check("Sellers behind half of late orders", (share < 0.5).sum() + 1,
      next(int(x["seller_no"]) for x in rows if float(x["running_share_of_late"]) >= 50), 0)

people = orders.merge(customers, on="customer_id").groupby("customer_unique_id").size()
r = sql("05_repeat_customers")[0]
check("People", len(people), r["people"], 0)
check("Repeat buyers %", (people > 1).mean() * 100, r["repeat_pct"], 0.0051)

h = pairs[pairs.order_delivered_carrier_date.notna()]
missed = h.order_delivered_carrier_date > h.shipping_limit_date
for row in sql("06_seller_or_carrier"):
    part = h[missed == ("over late" in row["handover"])]
    check(f"Late %: {row['handover'].lower()}", part.late.mean() * 100, row["late_pct"])

month = d.groupby(d.order_purchase_timestamp.dt.strftime("%Y-%m")).late.agg(["size", "mean"])
for row in sql("07_monthly_trend"):
    check(f"Late % in {row['month']}", month.loc[row["month"], "mean"] * 100, row["late_pct"])

state = d.merge(customers, on="customer_id").groupby("customer_state").late.mean()
for row in sql("08_state_ranking"):
    check(f"Late % in {row['customer_state']}", state[row["customer_state"]] * 100, row["late_pct"])

for label, mine, theirs, ok in checks:
    print(f"{'OK  ' if ok else 'DIFF'} {label:<48} pandas {mine:>10.2f}   sql {theirs:>10.2f}")
bad = sum(not c[3] for c in checks)
print(f"\n{len(checks) - bad} of {len(checks)} numbers match.")
sys.exit(1 if bad else 0)
