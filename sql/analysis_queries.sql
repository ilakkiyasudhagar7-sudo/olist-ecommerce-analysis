-- Olist E-Commerce Delivery & Revenue Analysis (SQLite / Standard SQL)

-- 1. On-Time vs Late Delivery Impact on Review Scores
SELECT
    CASE WHEN is_late = 1 THEN 'Late' ELSE 'On Time' END AS delivery_status,
    COUNT(*) AS total_orders,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_orders,
    ROUND(AVG(review_score), 2) AS avg_review_score,
    ROUND(AVG(delivery_days), 1) AS avg_delivery_days
FROM olist
GROUP BY is_late;

-- 2. Review Score Degradation by Delay Severity Bucket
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
SELECT
    delay_bucket,
    COUNT(*) AS orders,
    ROUND(AVG(review_score), 2) AS avg_review_score
FROM bucketed
GROUP BY delay_bucket, sort_order
ORDER BY sort_order;

-- 3. Top 10 Product Categories by Revenue with Delay & Freight Metrics
SELECT
    category,
    COUNT(*) AS orders,
    ROUND(SUM(payment_value), 2) AS total_revenue_brl,
    ROUND(AVG(payment_value), 2) AS avg_order_value_brl,
    ROUND(100.0 * AVG(is_late), 2) AS late_rate_pct,
    ROUND(AVG(review_score), 2) AS avg_review_score,
    ROUND(100.0 * SUM(total_freight) / NULLIF(SUM(total_price), 0), 2) AS freight_to_price_pct
FROM olist
WHERE category != 'unknown'
GROUP BY category
HAVING COUNT(*) >= 500
ORDER BY total_revenue_brl DESC
LIMIT 10;

-- 4. Regional Logistics Bottlenecks (States with >= 250 Orders)
SELECT
    customer_state AS state,
    COUNT(*) AS orders,
    ROUND(AVG(delivery_days), 1) AS avg_delivery_days,
    ROUND(100.0 * AVG(is_late), 2) AS late_rate_pct,
    ROUND(AVG(review_score), 2) AS avg_review_score
FROM olist
GROUP BY customer_state
HAVING COUNT(*) >= 250
ORDER BY late_rate_pct DESC
LIMIT 10;

-- 5. Monthly Order Volume vs Late Delivery Rate
SELECT
    SUBSTR(order_purchase_timestamp, 1, 7) AS order_month,
    COUNT(*) AS orders,
    ROUND(SUM(payment_value), 2) AS revenue_brl,
    ROUND(100.0 * AVG(is_late), 2) AS late_rate_pct
FROM olist
GROUP BY order_month
HAVING COUNT(*) >= 500
ORDER BY order_month;
