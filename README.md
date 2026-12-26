# Marketplace Delivery & Seller Analytics

Where do late deliveries come from on an online marketplace, and what do they mean for customer reviews?

This project uses SQL to analyse 99,441 orders from Olist, a Brazilian marketplace, checks the results in Pandas, and shows them in a two-page dashboard.

![Delivery page](images/delivery.png)

## Findings

| Question | Answer |
|---|---|
| How many orders arrive late? | 6,534 of 96,470 delivered orders, or **6.8%** |
| What happens to reviews? | Late orders average **2.27 stars**, on-time orders **4.29** |
| Does the length of the delay matter? | Yes. 1 to 3 days late averages 3.29 stars, 4 to 7 days late 2.11 |
| When is it worst? | November 2017 (12.4%), February 2018 (14.1%) and March 2018 (19.0%) |
| Which sellers are behind it? | 98 of 2,970 sellers account for half of all late orders, but they also ship 42% of all orders |
| Is it the sellers' fault? | Only partly. 72% of late orders were handed to the carrier on time |
| Do customers come back? | Only 3.1% of customers ordered more than once |

## Recommendations

1. **Look at the carrier and the promised dates first.** Most late orders left the seller on time, so pressure on sellers alone would not fix the problem.
2. **Enforce the shipping limit.** When a seller hands over late, 20.7% of orders arrive late, compared with 5.3% otherwise.
3. **Review 20 larger sellers one by one.** Each has 50 orders or more and a late rate of 15% or higher. Together they make up 5.8% of late orders.
4. **Plan for busy months.** Promise longer delivery times around November, when order numbers peak.

## Rules

- An order is **late** when it arrives on a later date than promised. The promise has no time of day, so only dates are compared.
- Delivered orders with a delivery date are counted. Eight delivered orders have none and are left out.
- Some orders have several reviews, so reviews are averaged per order first.
- In the seller figures, an order with two sellers counts once for each seller.
- A person is `customer_unique_id`, because `customer_id` changes with every order.

## Limits

- The data shows what happened together, not what caused what. Late orders may have other problems that also lower the review.
- It does not say which carrier was used, so slow transport cannot be separated from a promise that was too tight.
- Customers who first ordered near the end of the data had less time to come back, so the repeat rate is a little low.
- The data ends in 2018.

## Files

| File | What it does |
|---|---|
| `load_data.py` | Loads the CSV files into a SQLite database |
| `sql/` | Eight queries, one question each |
| `check_with_pandas.py` | Works out 55 of the numbers again in Pandas and compares them |
| `make_dashboard.py` | Prepares the Power BI tables and the web dashboard |
| `powerbi/Dashboard-1.pbix` | Power BI dashboard, opens with the data already loaded |
| `dashboard/index.html` | Web version of the dashboard, opens in any browser |

![Sellers page](images/sellers.png)

## Run it

1. Download the [Olist dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) from Kaggle and put the zip file in `data/`.
2. `pip install -r requirements.txt`
3. `python run_all.py`
4. Open `dashboard/index.html`, or open `powerbi/Dashboard-1.pbix` in Power BI Desktop. To refresh the Power BI data, set the `DataFolder` parameter to the full path of your `powerbi/data` folder.

Data: Brazilian E-Commerce Public Dataset by Olist, licensed CC BY-NC-SA 4.0. The original CSV files are not stored here. The Power BI file contains the prepared tables, and customers and sellers appear only as anonymous codes.
