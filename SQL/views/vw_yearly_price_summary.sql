-- ────────────────────────────────────────────
-- VIEW 1: YEARLY PRICE SUMMARY PER COMMODITY
-- Use in Power BI: Line chart — price trend over years
-- ────────────────────────────────────────────

CREATE OR REPLACE VIEW vw_yearly_price_summary AS
SELECT
    commodity,
    commodity_group,
    year_val                            AS year,
    ROUND(AVG(modal_price), 2)          AS avg_modal_price,
    ROUND(AVG(min_price),   2)          AS avg_min_price,
    ROUND(AVG(max_price),   2)          AS avg_max_price,
    ROUND(AVG(price_spread),2)          AS avg_spread,
    ROUND(SUM(arrivals_tonnes), 2)      AS total_arrivals_tonnes,
    COUNT(*)                            AS record_count
FROM agmarket_rampur
GROUP BY commodity, commodity_group, year_val
ORDER BY commodity, year_val;
