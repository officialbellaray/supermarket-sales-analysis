-- ============================================================
-- Supermarket Sales Analysis (SQL)
-- Author: Bella Glory Ugochukwu
-- Dialect: SQLite (also runs on MySQL/PostgreSQL with minor date-function changes)
-- Data: data/supermarket_sales_clean.csv (1,000 invoices, Jan-Mar 2019, 3 branches)
--
-- How to run (SQLite):
--   sqlite3 supermarket.db
--   .mode csv
--   .import --skip 1 data/supermarket_sales_clean.csv sales_raw
--   .read sql/supermarket_analysis.sql
-- (or run:  python run_sql.py  to load the CSV and execute everything automatically)
-- ============================================================

-- ------------------------------------------------------------
-- 0. SETUP: typed table built from the imported CSV
-- ------------------------------------------------------------
DROP TABLE IF EXISTS sales;
CREATE TABLE sales AS
SELECT
    "Invoice ID"                    AS invoice_id,
    Branch                          AS branch,
    City                            AS city,
    "Customer type"                 AS customer_type,
    Gender                          AS gender,
    "Product line"                  AS product_line,
    CAST("Unit price" AS REAL)      AS unit_price,
    CAST(Quantity AS INTEGER)       AS quantity,
    CAST("Tax 5%" AS REAL)          AS tax,
    CAST(Total AS REAL)             AS total,
    Date                            AS sale_date,        -- YYYY-MM-DD
    Time                            AS sale_time,        -- HH:MM:SS
    Payment                         AS payment,
    CAST(cogs AS REAL)              AS cogs,
    CAST("gross income" AS REAL)    AS gross_income,
    CAST(Rating AS REAL)            AS rating
FROM sales_raw;

-- ------------------------------------------------------------
-- 1. DATA QUALITY CHECKS (each check should return 0 problem rows)
-- ------------------------------------------------------------
-- 1a. Duplicate invoices
SELECT 'duplicate_invoices' AS check_name,
       COUNT(*) - COUNT(DISTINCT invoice_id) AS problem_rows
FROM sales;

-- 1b. Missing values in key columns
SELECT 'missing_values' AS check_name, COUNT(*) AS problem_rows
FROM sales
WHERE invoice_id IS NULL OR branch IS NULL OR product_line IS NULL
   OR total IS NULL OR sale_date IS NULL OR rating IS NULL;

-- 1c. Arithmetic: unit_price * quantity must equal cogs
SELECT 'price_x_qty_vs_cogs' AS check_name, COUNT(*) AS problem_rows
FROM sales
WHERE ABS(unit_price * quantity - cogs) > 0.01;

-- 1d. Arithmetic: cogs + tax must equal invoice total
SELECT 'cogs_plus_tax_vs_total' AS check_name, COUNT(*) AS problem_rows
FROM sales
WHERE ABS(cogs + tax - total) > 0.01;

-- 1e. IMPORTANT FINDING: "gross income" is identical to the 5% tax field,
--     so it is NOT a verified profit figure. This count should equal 1000.
SELECT 'gross_income_equals_tax' AS check_name, COUNT(*) AS rows_identical
FROM sales
WHERE ABS(gross_income - tax) < 0.0001;

-- ------------------------------------------------------------
-- 2. HEADLINE KPIs
-- ------------------------------------------------------------
SELECT
    COUNT(*)                         AS invoices,
    ROUND(SUM(total), 2)             AS total_sales,
    SUM(quantity)                    AS units_sold,
    ROUND(AVG(total), 2)             AS avg_ticket,
    ROUND(AVG(rating), 2)            AS avg_rating
FROM sales;

-- ------------------------------------------------------------
-- 3. SALES BY PRODUCT LINE (with share of total)
-- ------------------------------------------------------------
SELECT
    product_line,
    COUNT(*)                                             AS invoices,
    ROUND(SUM(total), 2)                                 AS sales,
    ROUND(100.0 * SUM(total) / (SELECT SUM(total) FROM sales), 1) AS pct_of_sales,
    ROUND(AVG(rating), 2)                                AS avg_rating
FROM sales
GROUP BY product_line
ORDER BY sales DESC;

-- ------------------------------------------------------------
-- 4. BRANCH PERFORMANCE
-- ------------------------------------------------------------
SELECT
    branch,
    city,
    COUNT(*)                         AS invoices,
    ROUND(SUM(total), 2)             AS sales,
    ROUND(100.0 * SUM(total) / (SELECT SUM(total) FROM sales), 1) AS pct_of_sales,
    ROUND(AVG(total), 2)             AS avg_ticket,
    ROUND(AVG(rating), 2)            AS avg_rating
FROM sales
GROUP BY branch, city
ORDER BY sales DESC;

-- ------------------------------------------------------------
-- 5. MONTHLY SALES (March ends on the 30th: not a full month, so do not
--    treat the month-on-month change as like-for-like growth)
-- ------------------------------------------------------------
SELECT
    strftime('%Y-%m', sale_date)     AS month,
    COUNT(DISTINCT sale_date)        AS trading_days,
    ROUND(SUM(total), 2)             AS sales,
    ROUND(SUM(total) / COUNT(DISTINCT sale_date), 2) AS sales_per_trading_day
FROM sales
GROUP BY month
ORDER BY month;

-- ------------------------------------------------------------
-- 6. WEEKDAY PERFORMANCE: average sales per calendar occurrence of the day
-- ------------------------------------------------------------
WITH daily AS (
    SELECT sale_date,
           CAST(strftime('%w', sale_date) AS INTEGER) AS dow,   -- 0 = Sunday
           SUM(total) AS day_sales
    FROM sales
    GROUP BY sale_date
)
SELECT
    CASE dow WHEN 0 THEN 'Sunday'   WHEN 1 THEN 'Monday'  WHEN 2 THEN 'Tuesday'
             WHEN 3 THEN 'Wednesday' WHEN 4 THEN 'Thursday' WHEN 5 THEN 'Friday'
             ELSE 'Saturday' END                  AS weekday,
    COUNT(*)                                      AS days_in_data,
    ROUND(AVG(day_sales), 2)                      AS avg_sales_per_day
FROM daily
GROUP BY dow
ORDER BY avg_sales_per_day DESC;

-- ------------------------------------------------------------
-- 7. PEAK HOURS (staffing insight)
-- ------------------------------------------------------------
SELECT
    CAST(substr(sale_time, 1, 2) AS INTEGER)      AS hour_of_day,
    COUNT(*)                                      AS invoices,
    ROUND(SUM(total), 2)                          AS sales,
    ROUND(100.0 * SUM(total) / (SELECT SUM(total) FROM sales), 1) AS pct_of_sales
FROM sales
GROUP BY hour_of_day
ORDER BY sales DESC;

-- ------------------------------------------------------------
-- 8. CUSTOMER TYPE AND PAYMENT MIX
-- ------------------------------------------------------------
SELECT customer_type,
       COUNT(*)                       AS invoices,
       ROUND(SUM(total), 2)           AS sales,
       ROUND(AVG(total), 2)           AS avg_ticket,
       ROUND(AVG(rating), 2)          AS avg_rating
FROM sales
GROUP BY customer_type;

SELECT payment,
       COUNT(*)                       AS invoices,
       ROUND(100.0 * SUM(total) / (SELECT SUM(total) FROM sales), 1) AS pct_of_sales
FROM sales
GROUP BY payment
ORDER BY pct_of_sales DESC;

-- ------------------------------------------------------------
-- 9. BRANCH x PRODUCT LINE: best-selling line in each branch (window function)
-- ------------------------------------------------------------
WITH bp AS (
    SELECT branch, product_line, ROUND(SUM(total), 2) AS sales,
           RANK() OVER (PARTITION BY branch ORDER BY SUM(total) DESC) AS rnk
    FROM sales
    GROUP BY branch, product_line
)
SELECT branch, product_line, sales
FROM bp
WHERE rnk = 1;

-- ------------------------------------------------------------
-- 10. CUSTOMER SATISFACTION: share of low-rated invoices (rating < 5) by branch
-- ------------------------------------------------------------
SELECT
    branch,
    COUNT(*)                                                       AS invoices,
    SUM(CASE WHEN rating < 5 THEN 1 ELSE 0 END)                    AS low_rated,
    ROUND(100.0 * SUM(CASE WHEN rating < 5 THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_low_rated
FROM sales
GROUP BY branch
ORDER BY pct_low_rated DESC;
