-- ========================================
-- Basic SQL Queries for Stock Data Analysis
-- ========================================

-- 1. View first 10 rows
SELECT *
FROM stock_data
LIMIT 10;

-- 2. Check data summary (count, min, max, avg)
SELECT 
    COUNT(*) AS total_rows,
    MIN(open) AS min_open,
    MAX(open) AS max_open,
    AVG(open) AS avg_open,
    MIN(close) AS min_close,
    MAX(close) AS max_close,
    AVG(close) AS avg_close
FROM stock_data;

-- 3. Get highest closing price
SELECT date, close
FROM stock_data
ORDER BY close DESC
LIMIT 1;

-- 4. Get lowest closing price
SELECT date, close
FROM stock_data
ORDER BY close ASC
LIMIT 1;

-- 5. Daily return statistics
SELECT 
    MIN(daily_return) AS min_return,
    MAX(daily_return) AS max_return,
    AVG(daily_return) AS avg_return
FROM stock_data;

-- 6. Top 5 days with highest trading volume
SELECT date, volume
FROM stock_data
ORDER BY volume DESC
LIMIT 5;

-- 7. Moving average trends
SELECT date, "7day_ma", "30day_ma"
FROM stock_data
ORDER BY date;

-- 8. High-Low range analysis
SELECT date, hl_range
FROM stock_data
ORDER BY hl_range DESC
LIMIT 10;

-- 9. Count of positive vs negative daily returns
SELECT
    SUM(CASE WHEN daily_return > 0 THEN 1 ELSE 0 END) AS positive_days,
    SUM(CASE WHEN daily_return < 0 THEN 1 ELSE 0 END) AS negative_days
FROM stock_data;

-- 10. Average volume for positive vs negative return days
SELECT
    CASE WHEN daily_return > 0 THEN 'Positive' ELSE 'Negative' END AS return_type,
    AVG(volume) AS avg_volume
FROM stock_data
GROUP BY return_type;


-- ========================================
-- Advanced SQL Queries for Stock Data Analysis
-- ========================================

-- 11. Highest close per month
SELECT 
    DATE_TRUNC('month', date) AS month,
    MAX(close) AS max_close
FROM stock_data
GROUP BY month
ORDER BY month;

-- 12. Lowest close per month
SELECT 
    DATE_TRUNC('month', date) AS month,
    MIN(close) AS min_close
FROM stock_data
GROUP BY month
ORDER BY month;

-- 13. Average daily return per month
SELECT 
    DATE_TRUNC('month', date) AS month,
    AVG(daily_return) AS avg_daily_return
FROM stock_data
GROUP BY month
ORDER BY month;

-- 14. Average volume per month
SELECT 
    DATE_TRUNC('month', date) AS month,
    AVG(volume) AS avg_volume
FROM stock_data
GROUP BY month
ORDER BY month;

-- 15. Days where close > 7-day moving average
SELECT *
FROM stock_data
WHERE close > "7day_ma"
ORDER BY date;

-- 16. Days where close > 30-day moving average
SELECT *
FROM stock_data
WHERE close > "30day_ma"
ORDER BY date;

-- 17. Longest consecutive positive return streak
WITH streaks AS (
    SELECT date, daily_return,
           SUM(CASE WHEN daily_return <= 0 THEN 1 ELSE 0 END) 
           OVER (ORDER BY date ROWS UNBOUNDED PRECEDING) AS grp
    FROM stock_data
)
SELECT MAX(count) AS longest_positive_streak
FROM (
    SELECT grp, COUNT(*) AS count
    FROM streaks
    WHERE daily_return > 0
    GROUP BY grp
) t;

-- 18. Rolling 7-day volatility (std deviation of daily returns)
SELECT date,
       STDDEV(daily_return) OVER (ORDER BY date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS rolling_7day_volatility
FROM stock_data
ORDER BY date;

-- 19. Price range (high - low) per month
SELECT 
    DATE_TRUNC('month', date) AS month,
    MAX(high - low) AS max_range
FROM stock_data
GROUP BY month
ORDER BY month;

-- 20. Cumulative return over time
SELECT date,
       EXP(SUM(LN(1 + daily_return)) OVER (ORDER BY date)) - 1 AS cumulative_return
FROM stock_data
ORDER BY date;

-- 21. Average high-low range per month
SELECT 
    DATE_TRUNC('month', date) AS month,
    AVG(hl_range) AS avg_hl_range
FROM stock_data
GROUP BY month
ORDER BY month;

-- 22. Days with top 10 daily returns
SELECT *
FROM stock_data
ORDER BY daily_return DESC
LIMIT 10;

-- 23. Days with bottom 10 daily returns
SELECT *
FROM stock_data
ORDER BY daily_return ASC
LIMIT 10;

-- 24. Compare 7-day vs 30-day moving average
SELECT date, "7day_ma", "30day_ma",
       CASE WHEN "7day_ma" > "30day_ma" THEN 'Bullish' ELSE 'Bearish' END AS trend
FROM stock_data
ORDER BY date;

-- 25. Month-over-month return
SELECT DATE_TRUNC('month', date) AS month,
       (MAX(close) - MIN(close)) / MIN(close) AS mom_return
FROM stock_data
GROUP BY month
ORDER BY month;

-- 26. Max volume per month
SELECT DATE_TRUNC('month', date) AS month,
       MAX(volume) AS max_volume
FROM stock_data
GROUP BY month
ORDER BY month;

-- 27. Min volume per month
SELECT DATE_TRUNC('month', date) AS month,
       MIN(volume) AS min_volume
FROM stock_data
GROUP BY month
ORDER BY month;

-- 28. Days where daily_return > average daily return
WITH avg_return AS (
    SELECT AVG(daily_return) AS avg_daily_return
    FROM stock_data
)
SELECT *
FROM stock_data, avg_return
WHERE daily_return > avg_daily_return
ORDER BY date;

-- 29. Days where daily_return < average daily return
WITH avg_return AS (
    SELECT AVG(daily_return) AS avg_daily_return
    FROM stock_data
)
SELECT *
FROM stock_data, avg_return
WHERE daily_return < avg_daily_return
ORDER BY date;

-- 30. Correlation between daily_return and volume
SELECT CORR(daily_return, volume) AS return_volume_correlation
FROM stock_data;
