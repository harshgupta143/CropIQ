-- ────────────────────────────────────────────
-- VIEW 4: INVESTMENT OPPORTUNITY SCORE
-- Score = weighted combo of price, trend, seasonal gap
-- Use in Power BI: Ranked table / funnel chart
-- ────────────────────────────────────────────

CREATE OR REPLACE VIEW vw_investment_score AS
WITH price_stats AS (
    SELECT
        commodity,
        commodity_group,
        ROUND(AVG(modal_price), 2)          AS avg_price,
        ROUND(MAX(modal_price), 2)          AS max_price_ever,
        ROUND(MIN(modal_price), 2)          AS min_price_ever,
        ROUND(STDDEV(modal_price), 2)       AS price_volatility,
        ROUND(SUM(arrivals_tonnes), 2)      AS total_arrivals
    FROM agmarket_rampur
    GROUP BY commodity, commodity_group
),
seasonal_gap AS (
    SELECT
        commodity,
        ROUND(MAX(monthly_avg) - MIN(monthly_avg), 2) AS seasonal_price_gap,
        ROUND(
            (MAX(monthly_avg) - MIN(monthly_avg)) / NULLIF(MIN(monthly_avg), 0) * 100,
        2) AS seasonal_gap_pct
    FROM (
        SELECT commodity, month_val, AVG(modal_price) AS monthly_avg
        FROM agmarket_rampur
        GROUP BY commodity, month_val
    ) m
    GROUP BY commodity
),
trend_calc AS (
    -- Simple linear trend proxy: (last_year_avg - first_year_avg) / years
    SELECT
        commodity,
        ROUND(
            (MAX(CASE WHEN year_val = (SELECT MAX(year_val) FROM agmarket_rampur) THEN avg_y END)
           - MAX(CASE WHEN year_val = (SELECT MIN(year_val) FROM agmarket_rampur) THEN avg_y END))
           / NULLIF((SELECT MAX(year_val) - MIN(year_val) FROM agmarket_rampur), 0),
        2) AS price_rise_per_year
    FROM (
        SELECT commodity, year_val, AVG(modal_price) AS avg_y
        FROM agmarket_rampur
        GROUP BY commodity, year_val
    ) y
    GROUP BY commodity
)
SELECT
    p.commodity,
    p.commodity_group,
    p.avg_price,
    p.total_arrivals,
    p.price_volatility,
    s.seasonal_gap_pct,
    t.price_rise_per_year,
    -- Investment Score (0–100)
    ROUND(
        LEAST(GREATEST(
            (COALESCE(t.price_rise_per_year, 0) / 500.0) * 40 +   -- trend weight 40%
            (COALESCE(s.seasonal_gap_pct, 0)  / 100.0) * 30 +     -- seasonal weight 30%
            (p.avg_price / (SELECT MAX(avg_price) FROM price_stats)) * 30 -- value weight 30%
        , 0), 100) * 100,
    1) AS investment_score
FROM price_stats p
LEFT JOIN seasonal_gap s ON p.commodity = s.commodity
LEFT JOIN trend_calc   t ON p.commodity = t.commodity
ORDER BY investment_score DESC;

