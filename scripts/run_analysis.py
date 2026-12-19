import sqlite3
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

RAW = Path("data/raw")
PROCESSED = Path("data/processed")
DOCS = Path("docs")
PROCESSED.mkdir(parents=True, exist_ok=True)
DOCS.mkdir(parents=True, exist_ok=True)

orders = pd.read_csv(RAW / "olist_orders_dataset.csv")
items = pd.read_csv(RAW / "olist_order_items_dataset.csv")
payments = pd.read_csv(RAW / "olist_order_payments_dataset.csv")
reviews = pd.read_csv(RAW / "olist_order_reviews_dataset.csv")
customers = pd.read_csv(RAW / "olist_customers_dataset.csv")
products = pd.read_csv(RAW / "olist_products_dataset.csv")
trans = pd.read_csv(RAW / "product_category_name_translation.csv")

date_cols = [
    "order_purchase_timestamp",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
]
for c in date_cols:
    orders[c] = pd.to_datetime(orders[c], errors="coerce")

orders = orders[orders["order_status"] == "delivered"].dropna(subset=date_cols).copy()
orders["delivery_days"] = (
    orders["order_delivered_customer_date"] - orders["order_purchase_timestamp"]
).dt.days
orders["delay_days"] = (
    orders["order_delivered_customer_date"] - orders["order_estimated_delivery_date"]
).dt.days
orders["is_late"] = (orders["delay_days"] > 0).astype(int)

pay_agg = payments.groupby("order_id", as_index=False)["payment_value"].sum()
rev_agg = reviews.groupby("order_id", as_index=False)["review_score"].mean()

products = products.merge(trans, on="product_category_name", how="left")
items = items.merge(
    products[["product_id", "product_category_name_english"]],
    on="product_id",
    how="left",
)
item_agg = (
    items.groupby("order_id", as_index=False)
    .agg(
        total_price=("price", "sum"),
        total_freight=("freight_value", "sum"),
        item_count=("order_item_id", "count"),
        category=("product_category_name_english", "first"),
    )
)

master = (
    orders.merge(customers[["customer_id", "customer_state"]], on="customer_id", how="left")
    .merge(pay_agg, on="order_id", how="left")
    .merge(rev_agg, on="order_id", how="left")
    .merge(item_agg, on="order_id", how="left")
)
master["category"] = master["category"].fillna("unknown")
master.to_csv(PROCESSED / "olist_master.csv", index=False)

conn = sqlite3.connect(":memory:")
master.to_sql("olist", conn, index=False, if_exists="replace")

q_late = """
SELECT
    is_late,
    COUNT(*) AS orders,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM olist), 2) AS pct_orders,
    ROUND(AVG(review_score), 2) AS avg_review
FROM olist
GROUP BY is_late
"""
df_late = pd.read_sql(q_late, conn)

q_cat = """
SELECT
    category,
    COUNT(*) AS orders,
    ROUND(SUM(payment_value), 2) AS revenue,
    ROUND(100.0 * AVG(is_late), 2) AS late_pct,
    ROUND(AVG(review_score), 2) AS avg_review
FROM olist
WHERE category != 'unknown'
GROUP BY category
HAVING COUNT(*) >= 500
ORDER BY revenue DESC
LIMIT 10
"""
df_cat = pd.read_sql(q_cat, conn)

q_state = """
SELECT
    customer_state AS state,
    COUNT(*) AS orders,
    ROUND(AVG(delivery_days), 1) AS avg_delivery_days,
    ROUND(100.0 * AVG(is_late), 2) AS late_pct
FROM olist
GROUP BY customer_state
ORDER BY avg_delivery_days DESC
LIMIT 10
"""
df_state = pd.read_sql(q_state, conn)
conn.close()

print("\n=== ON-TIME VS LATE ===")
print(df_late.to_string(index=False))
print("\n=== TOP 10 CATEGORIES BY REVENUE ===")
print(df_cat.to_string(index=False))
print("\n=== SLOWEST 10 STATES ===")
print(df_state.to_string(index=False))

sns.set_theme(style="whitegrid")

fig, ax = plt.subplots(figsize=(7, 4.5))
labels = ["On Time", "Late"]
sns.barplot(x=labels, y=df_late["avg_review"], hue=labels, palette=["#2e7d32", "#c62828"], legend=False, ax=ax)
ax.set_ylim(0, 5)
ax.set_title("Average Review Score: On-Time vs Late Deliveries")
ax.set_ylabel("Average Review Score (1-5)")
for i, v in enumerate(df_late["avg_review"]):
    ax.text(i, v + 0.1, f"{v:.2f}", ha="center", fontweight="bold")
plt.tight_layout()
plt.savefig(DOCS / "late_vs_review.png", dpi=150)
plt.close()

fig, ax = plt.subplots(figsize=(9, 5))
sns.barplot(data=df_cat, y="category", x="revenue", color="#1565c0", ax=ax)
ax.set_title("Top 10 Product Categories by Revenue (BRL)")
ax.set_xlabel("Total Revenue (BRL)")
ax.set_ylabel("")
plt.tight_layout()
plt.savefig(DOCS / "top_categories_revenue.png", dpi=150)
plt.close()

print("\nSaved charts to docs/ and master CSV to data/processed/olist_master.csv")
