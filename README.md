# Marketplace Delivery & Seller Analytics

**SQL · Python (Pandas) · Power BI**

![Delivery page of the Power BI dashboard](images/delivery.png)

## Problem statement

Olist is a Brazilian online marketplace where independent sellers ship orders to customers. When an order arrives after the promised date, the customer is unhappy and the marketplace gets the bad review, even if the seller did nothing wrong.

I wanted to answer three questions:

1. How often are orders late, and how much lower do customers rate them?
2. Where do late orders come from: certain sellers, certain states, or certain months?
3. Does the delay start with the seller, or after the seller has handed over the parcel?

## My approach

1. **Loaded the data.** I put 99,441 orders and seven related tables into a SQLite database and checked for duplicates and missing dates.
2. **Set clear rules.** An order is late when it arrives on a later date than promised. I counted the 96,470 delivered orders that have a delivery date.
3. **Answered one question per SQL query.** I used joins, CTEs and window functions (`RANK`, `ROW_NUMBER`, `LAG` and running totals).
4. **Avoided double counting.** Some orders have several reviews, so I averaged them per order. Some have several items from one seller, so I counted each order once per seller.
5. **Checked the results.** I worked out 55 of the numbers again in Pandas from the raw tables. All 55 match.
6. **Built the dashboard.** A two-page Power BI report with DAX measures covers delivery and sellers. There is also a web version.

## My results

| Question | Result |
|---|---|
| How many orders are late? | 6,534 of 96,470, or **6.8%** |
| How do customers rate them? | **2.27 stars** when late, **4.29** when on time |
| Does a longer delay matter? | Yes. 1 to 3 days late averages 3.29 stars, 4 to 7 days late 2.11 |
| Which months are worst? | November 2017 (12.4%), February 2018 (14.1%) and March 2018 (19.0%) |
| Which states are worst? | Alagoas (21.4%), Maranhão (17.4%) and Sergipe (15.2%) |
| Are a few sellers responsible? | 98 of 2,970 sellers account for half of late orders, but they also ship 42% of all orders |
| Does the delay start with the seller? | Mostly not. **72% of late orders were handed to the carrier on time** |
| Do customers come back? | Only 3.1% ordered more than once |

![Sellers page of the Power BI dashboard](images/sellers.png)

### What I recommend

1. **Look at the carrier and the promised dates first.** Most late orders left the seller on time, so pressure on sellers alone would not fix the problem.
2. **Enforce the shipping limit.** When a seller hands over late, 20.7% of orders arrive late, compared with 5.3% otherwise.
3. **Review 20 larger sellers one by one.** Each has 50 orders or more and a late rate of 15% or higher.
4. **Plan for busy months.** Promise longer delivery times around November, when order numbers peak.

### Limits

- The data shows what happened together, not what caused what. Late orders may have other problems that also lower the review.
- It does not name the carrier, so I cannot separate slow transport from a promise that was too tight.
- Customers who first ordered near the end of the data had less time to come back, so the repeat rate is a little low.

## Project files

| File | What it does |
|---|---|
| `data/` | The original Olist files and their licence |
| `load_data.py` | Loads the data into a SQLite database |
| `sql/` | Eight queries, one question each |
| `check_with_pandas.py` | Compares the SQL results with Pandas |
| `make_dashboard.py` | Prepares the Power BI tables and the web dashboard |
| `powerbi/Dashboard-1.pbix` | Power BI dashboard, opens with the data already loaded |
| `dashboard/index.html` | Web version, download it and open it in a browser |

## How to run it

```
pip install -r requirements.txt
python run_all.py
```

This loads the data, runs every query, checks the results and rebuilds the web dashboard. To refresh the Power BI report, set its `DataFolder` parameter to the full path of your `powerbi/data` folder.

## Data source

[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), licensed under CC BY-NC-SA 4.0. Customers and sellers appear only as anonymous codes.
