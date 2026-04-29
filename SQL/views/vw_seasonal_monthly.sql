-- ────────────────────────────────────────────
-- VIEW 2: MONTHLY SEASONAL PATTERN
-- Use in Power BI: Heat map / line chart by month
-- ────────────────────────────────────────────

CREATE OR REPLACE VIEW vw_seasonal_monthly AS
SELECT
    commodity,
    commodity_group,
    month_val                           AS month_number,
    TO_CHAR(TO_DATE(month_val::TEXT, 'MM'), 'Mon') AS month_name,
    ROUND(AVG(modal_price), 2)          AS avg_modal_price,
    ROUND(STDDEV(modal_price), 2)       AS price_std_dev,
    ROUND(AVG(arrivals_tonnes), 2)      AS avg_arrivals
FROM agmarket_rampur
GROUP BY commodity, commodity_group, month_val
ORDER BY commodity, month_val;
