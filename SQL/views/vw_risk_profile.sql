-- ────────────────────────────────────────────
-- VIEW 6: RISK CATEGORY (Volatility buckets)
-- Use in Power BI: Donut chart / slicer
-- ────────────────────────────────────────────

CREATE OR REPLACE VIEW vw_risk_profile AS
SELECT
    commodity,
    commodity_group,
    ROUND(AVG(spread_pct), 2)       AS avg_spread_pct,
    ROUND(AVG(modal_price), 2)      AS avg_modal_price,
    CASE
        WHEN AVG(spread_pct) < 10  THEN 'Low Risk'
        WHEN AVG(spread_pct) < 25  THEN 'Medium Risk'
        ELSE                            'High Risk'
    END AS risk_category,
    ROUND(AVG(arrivals_tonnes), 2)  AS avg_daily_arrivals
FROM agmarket_rampur
WHERE spread_pct IS NOT NULL
GROUP BY commodity, commodity_group
ORDER BY avg_spread_pct DESC;

