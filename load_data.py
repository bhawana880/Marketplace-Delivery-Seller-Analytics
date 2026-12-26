"""Load the Olist files from data/ (.csv, or the .zip files Kaggle gives) into olist.db (SQLite). Run: py -3.13 load_data.py"""
import csv, io, pathlib, sqlite3, sys, zipfile

HERE = pathlib.Path(__file__).parent
FILES = {
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "products": "olist_products_dataset.csv",
    "category_names": "product_category_name_translation.csv",
}
NUMERIC = {"price", "freight_value", "payment_value", "review_score", "order_item_id",
           "payment_installments", "payment_sequential", "product_weight_g"}

def find(name):
    """Return (zip path or None, file name) for a CSV that is plain or inside any zip in data/."""
    if (HERE / "data" / name).exists():
        return None, name
    for z in sorted((HERE / "data").glob("*.zip")):
        if zipfile.is_zipfile(z):
            for member in zipfile.ZipFile(z).namelist():
                if pathlib.PurePosixPath(member).name == name:
                    return z, member
    return None

def open_csv(place):
    z, name = place
    if z is None:
        return open(HERE / "data" / name, encoding="utf-8-sig", newline="")
    return io.TextIOWrapper(zipfile.ZipFile(z).open(name), encoding="utf-8-sig", newline="")

def main():
    places = {f: find(f) for f in FILES.values()}
    missing = [f for f, place in places.items() if place is None]
    if missing:
        sys.exit("Missing from the data folder:\n  " + "\n  ".join(missing))
    con = sqlite3.connect(HERE / "olist.db")
    for table, name in FILES.items():
        with open_csv(places[name]) as f:
            rows = csv.reader(f)
            cols = next(rows)
            types = ", ".join(f'"{c}" {"REAL" if c in NUMERIC else "TEXT"}' for c in cols)
            con.execute(f"DROP TABLE IF EXISTS {table}")
            con.execute(f"CREATE TABLE {table} ({types})")
            # empty text becomes NULL, so missing dates are easy to find
            con.executemany(f"INSERT INTO {table} VALUES ({','.join('?' * len(cols))})",
                            ([v if v != "" else None for v in r] for r in rows))
        print(f"{table:15} {con.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]:>9,} rows")
    for t, c in [("orders", "order_id"), ("order_items", "order_id"), ("order_items", "seller_id"),
                 ("reviews", "order_id"), ("customers", "customer_id")]:
        con.execute(f"CREATE INDEX IF NOT EXISTS ix_{t}_{c} ON {t}({c})")
    con.commit()
    con.close()

if __name__ == "__main__":
    main()
