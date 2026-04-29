-- ================================================================
--  RAMPUR AGMARKET INTELLIGENCE — PostgreSQL Code
--  District: Rampur, Uttar Pradesh | Data: AgMarknet 2019–2023
-- ================================================================


-- ────────────────────────────────────────────
-- STEP 1: CREATE TABLE
-- ────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS agmarket_rampur (
    index_id        INTEGER,
    report_date     DATE,
    state_name      VARCHAR(100),
    state_code      INTEGER,
    district_name   VARCHAR(100),
    district_code   INTEGER,
    market_center   VARCHAR(100),
    market_code     INTEGER,
    latitude        NUMERIC(10, 6),
    longitude       NUMERIC(10, 6),
    commodity_group VARCHAR(100),
    commodity       VARCHAR(150),
    variety         VARCHAR(150),
    arrivals_unit   VARCHAR(20),
    arrivals_tonnes NUMERIC(12, 3),
    min_price       NUMERIC(12, 2),
    max_price       NUMERIC(12, 2),
    modal_price     NUMERIC(12, 2),
    measure_names   NUMERIC(12, 2),    -- Rs/Quintal
    extra_data      VARCHAR(50)
);

