# Data

`archive.zip` holds the nine CSV files of the **Brazilian E-Commerce Public Dataset by Olist**, unchanged, as downloaded from [Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).

- **Author:** Olist
- **Licence:** [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). You may share and adapt it for non-commercial use, with credit and under the same licence.

You do not need to unzip it. `load_data.py` reads the files straight from the zip.

| File | One row is |
|---|---|
| `olist_orders_dataset.csv` | an order, with its purchase, handover, delivery and promised dates |
| `olist_order_items_dataset.csv` | an item in an order, with its seller and shipping limit |
| `olist_order_reviews_dataset.csv` | a customer review, 1 to 5 stars |
| `olist_customers_dataset.csv` | a customer on one order, with state and city |
| `olist_sellers_dataset.csv` | a seller, with state and city |
| `olist_order_payments_dataset.csv` | a payment (loaded, not used) |
| `olist_products_dataset.csv` | a product (loaded, not used) |
| `product_category_name_translation.csv` | a category name in English (loaded, not used) |
| `olist_geolocation_dataset.csv` | a postcode location (not used) |
