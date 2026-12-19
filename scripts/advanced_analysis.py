import sqlite3
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

PROCESSED = Path("data/processed")
DOCS = Path("docs")
DOCS.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(PROCESSED / "olist_master.csv")
conn = sqlite3.connect(":memory:")
df.to_sql("olist", conn, index=False, if_exists="replace")

q_buckets = """
WITH bucketed AS (
    SELECT
        review_score,
        CASE
            WHEN delay_days <= 0 THEN 'On Time / Early'
            WHEN delay_days BETWEEN 1 AND 3 THEN '1-3 Days Late'
            WHEN delay_days BETWEEN 4 AND 7 THEN '4-7 Days Late'
            WHEN delay_days BETWEEN 8 AND 14 THEN '8-14 Days Late'
            ELSE '15+ Days Late'
        END AS delay_bucket,
        CASE
            WHEN delay_days <= 0 THEN 1
            WHEN delay_days BETWEEN 1 AND 3 THEN 2
            WHEN delay_days BETWEEN 4 AND 7 THEN 3
            WHEN delay_days BETWEEN 8 AND 14 THEN 4
            ELSE 5
        END AS sort_order
    FROM olist
)
SELECT delay_bucket, COUNT(*) AS orders, ROUND(AVG(review_score), 2) AS avg_review
FROM bucketed
GROUP BY delay_bucket, sort_order
ORDER BY sort_order
"""
df_buckets = pd.read_sql(q_buckets, conn)

q_monthly = """
SELECT
    SUBSTR(order_purchase_timestamp, 1, 7) AS order_month,
    COUNT(*) AS orders,
    ROUND(SUM(payment_value), 2) AS revenue_brl,
    ROUND(100.0 * AVG(is_late), 2) AS late_pct
FROM olist
GROUP BY order_month
HAVING COUNT(*) >= 500
ORDER BY order_month
"""
df_monthly = pd.read_sql(q_monthly, conn)

q_state_late = """
SELECT
    customer_state AS state,
    COUNT(*) AS orders,
    ROUND(AVG(delivery_days), 1) AS avg_delivery_days,
    ROUND(100.0 * AVG(is_late), 2) AS late_pct,
    ROUND(AVG(review_score), 2) AS avg_review
FROM olist
GROUP BY customer_state
HAVING COUNT(*) >= 250
ORDER BY late_pct DESC
LIMIT 10
"""
df_state_late = pd.read_sql(q_state_late, conn)
conn.close()

sns.set_theme(style="whitegrid")

fig, ax = plt.subplots(figsize=(8.5, 4.8))
colors = ["#2e7d32", "#f9a825", "#ef6c00", "#d84315", "#b71c1c"]
sns.barplot(data=df_buckets, x="delay_bucket", y="avg_review", hue="delay_bucket", palette=colors, legend=False, ax=ax)
ax.set_ylim(0, 5.1)
ax.set_title("Review Score Degradation by Delivery Delay Bucket", fontsize=13, fontweight="bold")
ax.set_xlabel("Delivery Delay")
ax.set_ylabel("Average Review Score (1-5)")
for i, row in df_buckets.iterrows():
    ax.text(i, row["avg_review"] + 0.1, f"{row['avg_review']:.2f}\n(n={int(row['orders'])})", ha="center", fontsize=9, fontweight="bold")
plt.tight_layout()
plt.savefig(DOCS / "delay_buckets_review.png", dpi=160)
plt.close()

fig, ax1 = plt.subplots(figsize=(10, 4.8))
ax1.bar(df_monthly["order_month"], df_monthly["orders"], color="#90caf9", label="Order Volume")
ax1.set_ylabel("Monthly Delivered Orders", color="#1565c0", fontweight="bold")
ax1.tick_params(axis="x", rotation=45)
ax2 = ax1.twinx()
ax2.plot(df_monthly["order_month"], df_monthly["late_pct"], color="#c62828", marker="o", linewidth=2.2, label="Late Rate (%)")
ax2.set_ylabel("Late Delivery Rate (%)", color="#c62828", fontweight="bold")
ax1.set_title("Monthly Order Volume vs. Late Delivery Rate", fontsize=13, fontweight="bold")
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")
plt.tight_layout()
plt.savefig(DOCS / "monthly_trend.png", dpi=160)
plt.close()

fig, ax = plt.subplots(figsize=(8.5, 4.8))
sns.barplot(data=df_state_late, x="late_pct", y="state", color="#c62828", ax=ax)
ax.set_title("Top 10 States by Late Delivery Rate (States with >= 250 Orders)", fontsize=13, fontweight="bold")
ax.set_xlabel("Late Delivery Rate (%)")
ax.set_ylabel("Customer State")
for i, row in df_state_late.iterrows():
    ax.text(row["late_pct"] + 0.3, i, f"{row['late_pct']:.1f}% ({row['avg_delivery_days']:.1f}d)", va="center", fontsize=9)
plt.tight_layout()
plt.savefig(DOCS / "state_late_rate.png", dpi=160)
plt.close()

print("\n=== DELAY BUCKETS ===")
print(df_buckets.to_string(index=False))
print("\n=== TOP 10 STATES BY LATE RATE (>=250 ORDERS) ===")
print(df_state_late.to_string(index=False))
print("\n=== MONTHLY TREND (LAST 6 MONTHS) ===")
print(df_monthly.tail(6).to_string(index=False))
print("\nGenerated 3 advanced charts in docs/")
