-- ────────────────────────────────────────────
-- VIEW 3: MARKET CENTER PERFORMANCE
-- Use in Power BI: Bar chart / map visual
-- ────────────────────────────────────────────

CREATE OR REPLACE VIEW vw_market_performance AS
SELECT
    market_center,
    latitude,
    longitude,
    commodity_group,
    ROUND(SUM(arrivals_tonnes), 2)      AS total_arrivals,
    ROUND(AVG(modal_price), 2)          AS avg_price,
    COUNT(DISTINCT commodity)           AS num_commodities,
    COUNT(*)                            AS record_count
FROM agmarket_rampur
GROUP BY market_center, latitude, longitude, commodity_group
ORDER BY total_arrivals DESC;
