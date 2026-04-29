-- ────────────────────────────────────────────
-- STEP 3: ADD HELPER COLUMNS (run once)
-- ────────────────────────────────────────────

ALTER TABLE agmarket_rampur
    ADD COLUMN IF NOT EXISTS year_val    INTEGER,
    ADD COLUMN IF NOT EXISTS month_val   INTEGER,
    ADD COLUMN IF NOT EXISTS price_spread NUMERIC(12, 2),
    ADD COLUMN IF NOT EXISTS spread_pct   NUMERIC(8, 2);

UPDATE agmarket_rampur SET
    year_val     = EXTRACT(YEAR  FROM report_date),
    month_val    = EXTRACT(MONTH FROM report_date),
    price_spread = max_price - min_price,
    spread_pct   = CASE WHEN modal_price > 0
                        THEN ROUND(((max_price - min_price) / modal_price) * 100, 2)
                        ELSE NULL END;

-- Create index for performance
CREATE INDEX IF NOT EXISTS idx_commodity  ON agmarket_rampur(commodity);
CREATE INDEX IF NOT EXISTS idx_year       ON agmarket_rampur(year_val);
CREATE INDEX IF NOT EXISTS idx_market     ON agmarket_rampur(market_center);
CREATE INDEX IF NOT EXISTS idx_date       ON agmarket_rampur(report_date);
