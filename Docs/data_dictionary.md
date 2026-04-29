# DATA DICTIONARY
## Rampur AgMarket Dataset — Column Reference

Every column in the `agmarket_rampur` table explained.

---

## Table: `agmarket_rampur`

| Column | Data Type | Example Value | Description |
|--------|-----------|---------------|-------------|
| `index_id` | INTEGER | 645 | Unique row identifier from AgMarknet |
| `report_date` | DATE | 2019-01-01 | Date of the market price report |
| `state_name` | VARCHAR | Uttar Pradesh | Name of the state |
| `state_code` | INTEGER | 9 | Numeric state code (UP = 9) |
| `district_name` | VARCHAR | Rampur | Name of the district |
| `district_code` | INTEGER | 176 | Numeric district code |
| `market_center` | VARCHAR | Milak | Name of the local market / mandi |
| `market_code` | INTEGER | 12690 | Unique code for the market center |
| `latitude` | NUMERIC | 28.61416 | GPS latitude of the market center |
| `longitude` | NUMERIC | 79.16774 | GPS longitude of the market center |
| `commodity_group` | VARCHAR | Cereals | Broad category of the commodity |
| `commodity` | VARCHAR | Wheat | Specific crop / product name |
| `variety` | VARCHAR | Basumathi | Variety or grade of the commodity |
| `arrivals_unit` | VARCHAR | NR | Unit of arrivals (NR = Not Recorded in raw data) |
| `arrivals_tonnes` | NUMERIC | 26.5 | Quantity arrived at market in **metric tonnes** |
| `min_price` | NUMERIC | 1800.00 | Lowest price recorded that day (₹/Quintal) |
| `max_price` | NUMERIC | 2000.00 | Highest price recorded that day (₹/Quintal) |
| `modal_price` | NUMERIC | 1900.00 | Most common / dominant price that day (₹/Quintal) |
| `measure_names` | NUMERIC | — | Raw numeric field from source (maps to Rs/Quintal) |
| `extra_data` | VARCHAR | Rs/Quintal | Price unit label from AgMarknet |

---

## Derived / Computed Columns

These columns are added during the PostgreSQL setup (`03_add_columns_indexes.sql`):

| Column | Formula | Description |
|--------|---------|-------------|
| `year_val` | `EXTRACT(YEAR FROM report_date)` | Year as integer (2019–2023) |
| `month_val` | `EXTRACT(MONTH FROM report_date)` | Month as integer (1–12) |
| `price_spread` | `max_price - min_price` | Daily price range — proxy for market volatility |
| `spread_pct` | `(price_spread / modal_price) × 100` | Price spread as % of modal price |

---

## Commodity Groups Reference

| Group | Examples |
|-------|---------|
| Cereals | Wheat, Rice, Maize, Paddy (Basmati & Common) |
| Vegetables | Potato, Onion, Tomato, Brinjal, Bottle Gourd, Green Chilli |
| Fruits | Apple, Banana, Mango, Papaya, Karbuja (Musk Melon) |
| Pulses | Bengal Gram, Arhar Dal, Black Gram, Green Gram, Masoor |
| Oil Seeds | Mustard, Groundnut, Soyabean |
| Oils and Fats | Mustard Oil |
| Spices | Garlic, Ginger, Turmeric |
| Other | Gur (Jaggery), Sugar |
| Forest Products | Firewood |

---

## Market Centers Reference

| Market Center | Latitude | Longitude | Notes |
|--------------|----------|-----------|-------|
| Rampur | 28.80904 | 79.02896 | District headquarters mandi |
| Shahabad (New Mandi) | — | — | Largest by arrival volume (49% share) |
| Milak | 28.61416 | 79.16774 | Tehsil-level market |
| Tanda (Rampur) | — | — | Smallest mandi in dataset |

---

## Notes on Data Quality

- `arrivals_unit` is uniformly `NR` (Not Recorded) across all rows — use `arrivals_tonnes` directly
- `min_price` has a small number of non-numeric entries in the raw CSV — coerced to NULL during cleaning
- Prices are in **₹ per Quintal** (1 Quintal = 100 kg)
- Arrivals are in **metric tonnes** as converted by AgMarknet
- A few commodity entries have `arrivals_tonnes = 0` — these represent price-only reports with no arrivals recorded
