-- Best month to sell Wheat in Rampur:
SELECT
    TO_CHAR(TO_DATE(month_val::TEXT, 'MM'), 'Month') AS month,
    ROUND(AVG(modal_price), 0) AS avg_price
FROM agmarket_rampur
WHERE commodity = 'Wheat'
GROUP BY month_val
ORDER BY avg_price DESC;

-- Which commodity had the biggest COVID price drop (2019 vs 2020)?
SELECT
    commodity,
    ROUND(AVG(CASE WHEN year_val = 2019 THEN modal_price END), 0) AS price_2019,
    ROUND(AVG(CASE WHEN year_val = 2020 THEN modal_price END), 0) AS price_2020,
    ROUND(
        (AVG(CASE WHEN year_val = 2020 THEN modal_price END)
       - AVG(CASE WHEN year_val = 2019 THEN modal_price END))
       / NULLIF(AVG(CASE WHEN year_val = 2019 THEN modal_price END), 0) * 100,
    1) AS covid_impact_pct
FROM agmarket_rampur
GROUP BY commodity
HAVING AVG(CASE WHEN year_val = 2019 THEN modal_price END) IS NOT NULL
   AND AVG(CASE WHEN year_val = 2020 THEN modal_price END) IS NOT NULL
ORDER BY covid_impact_pct ASC
LIMIT 10;

-- Rampur vs Milak: Which mandi pays more on average?
SELECT
    market_center,
    commodity,
    ROUND(AVG(modal_price), 0) AS avg_price
FROM agmarket_rampur
GROUP BY market_center, commodity
ORDER BY commodity, avg_price DESC;

-- Top 5 high-arrival days (logistics planning):
SELECT
    report_date,
    market_center,
    commodity,
    arrivals_tonnes
FROM agmarket_rampur
ORDER BY arrivals_tonnes DESC
LIMIT 10;
