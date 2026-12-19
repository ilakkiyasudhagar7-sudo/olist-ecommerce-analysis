# Olist E-Commerce Delivery & Revenue Analysis

End-to-end data analysis of the Brazilian E-Commerce Public Dataset by Olist using **Python (pandas, sqlite3, matplotlib, seaborn)** and **SQL**. This project quantifies how delivery delays affect customer satisfaction, identifies high-revenue category hotspots, isolates regional shipping bottlenecks, and tracks monthly volume versus late-delivery trends.

---

## Executive Summary

* **Late deliveries cause a severe satisfaction cliff:** Across **96,470** delivered orders, **6.77%** (6,534 orders) arrived past the estimated delivery date. Late orders averaged **2.27 / 5.0** compared to **4.29 / 5.0** for on-time orders — a **2.02-star drop**.
* **Revenue concentration in delay-prone categories:** `health_beauty` (**BRL 1,410,846.79**, 7.54% late), `watches_gifts` (**BRL 1,261,634.89**, 7.42% late), and `bed_bath_table` (**BRL 1,225,127.59**, 7.51% late) led revenue among top categories, while `housewares` achieved the lowest late rate among the top 10 (**5.39%**).
* **Regional logistics bottlenecks:** **RR** recorded the slowest average delivery at **29.0 days** (12.20% late), while **AL** had the highest late rate at **21.41%** (24.0 avg days), followed by **MA** (**17.43%**) and **SE** (**15.22%**).

---

## Visual Analysis

### 1. On-Time vs. Late Delivery Review Impact
![Average Review Score: On-Time vs Late Deliveries](docs/late_vs_review.png)

### 2. Review Score Degradation by Delay Severity
![Review Score Degradation by Delivery Delay Bucket](docs/delay_buckets_review.png)

### 3. Top 10 Product Categories by Revenue (BRL)
![Top 10 Product Categories by Revenue](docs/top_categories_revenue.png)

### 4. Regional Late Delivery Rates
![Top 10 States by Late Delivery Rate](docs/state_late_rate.png)

### 5. Monthly Order Volume vs. Late Delivery Rate
![Monthly Order Volume vs Late Delivery Rate](docs/monthly_trend.png)

---

## Key Recommendations

1. **Buffer delivery estimates for North/Northeast routes (AL, MA, SE, RR):** Adjusting promised delivery windows on high-delay lanes can align expectations and protect review scores before physical carrier transit times improve.
2. **Prioritize seller SLA monitoring in top-3 revenue categories:** Reducing late rates in `health_beauty`, `watches_gifts`, and `bed_bath_table` down toward the `housewares` benchmark (**5.39%**) protects the largest share of marketplace revenue and customer retention.
3. **Trigger proactive delay alerts at Day 1 late:** Because customer sentiment drops sharply once an order passes its promised date, automated notifications and small goodwill credits during the first 1-3 days late can help mitigate 1-star reviews.

---

## Project Structure

* `scripts/run_analysis.py` — Cleans raw Olist CSVs, builds `data/processed/olist_master.csv`, runs core SQLite aggregations, and generates baseline charts.
* `scripts/advanced_analysis.py` — Runs delay-bucket, monthly trend, and regional bottleneck SQLite queries and generates advanced charts.
* `sql/analysis_queries.sql` — Standalone SQL queries (CTEs, window functions, `HAVING` filters) used across the analysis.
* `docs/` — Generated publication-ready charts embedded in this README.

## How to Reproduce

1. Download the Brazilian E-Commerce Public Dataset by Olist (Kaggle) and extract the CSVs into `data/raw/`.
2. Create and activate a virtual environment, then install dependencies:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install pandas matplotlib seaborn