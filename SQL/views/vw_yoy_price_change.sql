-- ────────────────────────────────────────────
-- VIEW 5: YoY PRICE CHANGE (for Power BI KPI cards)
-- ────────────────────────────────────────────

CREATE OR REPLACE VIEW vw_yoy_price_change AS
WITH yearly AS (
    SELECT
        commodity,
        year_val,
        ROUND(AVG(modal_price), 2) AS avg_price
    FROM agmarket_rampur
    GROUP BY commodity, year_val
)
SELECT
    curr.commodity,
    curr.year_val                           AS current_year,
    curr.avg_price                          AS current_avg_price,
    prev.avg_price                          AS prev_avg_price,
    ROUND(curr.avg_price - prev.avg_price, 2) AS price_change,
    ROUND(
        (curr.avg_price - prev.avg_price) / NULLIF(prev.avg_price, 0) * 100,
    2) AS pct_change,
    CASE
        WHEN curr.avg_price > prev.avg_price THEN '↑ Rising'
        WHEN curr.avg_price < prev.avg_price THEN '↓ Falling'
        ELSE '→ Stable'
    END AS direction
FROM yearly curr
LEFT JOIN yearly prev
    ON curr.commodity = prev.commodity
    AND curr.year_val = prev.year_val + 1
ORDER BY curr.commodity, curr.year_val;

