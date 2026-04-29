# PROJECT REPORT
## Rampur AgMarket Intelligence System
### Agricultural Price Analysis & Decision Support for Rampur District, UP

**Author:** Harsh Gupta  
**District:** Rampur, Uttar Pradesh  
**Data Period:** January 2019 – March 2023  
**Tools:** Python, PostgreSQL, Power BI  
**Data Source:** AgMarknet, Government of India

---

## 1. INTRODUCTION

India is an agrarian economy where over 58% of the rural population depends on agriculture
for livelihood. Yet most farmers make critical decisions — what to grow, when to harvest,
where to sell — based on informal networks and guesswork rather than data.

Government platforms like **AgMarknet** collect daily price and arrival data from thousands
of agricultural markets (mandis) across India. This data is publicly available but largely
unused at the district level because it comes as raw CSV files with no analysis layer on top.

This project addresses that gap for **Rampur district, Uttar Pradesh** — a historically
significant agricultural region on the Ramganga river plains, known for sugarcane, wheat,
and a growing horticulture sector.

---

## 2. OBJECTIVES

1. Build a clean, queryable database of Rampur's 5-year market history
2. Identify which commodities offer the best value and growth trajectory
3. Create a seasonal guide for farmers — best months to sell each crop
4. Profile risk levels for traders and investors
5. Quantify the impact of COVID-19 on local agricultural prices
6. Deliver findings through an interactive Power BI dashboard

---

## 3. DATA

### 3.1 Source
Data was downloaded from AgMarknet (https://agmarknet.gov.in), the official agricultural
marketing portal of the Directorate of Marketing & Inspection, Government of India.
The full national dataset exceeds 200 MB. The Rampur district subset was extracted and
used for this project.

### 3.2 Dataset Characteristics

| Property | Value |
|----------|-------|
| Records | 44,911 transactions |
| Commodities | 54 unique commodities |
| Markets | 4 mandis (Rampur, Milak, Shahabad New Mandi, Tanda) |
| Period | 2019-01-01 to 2023-03-22 |
| Price measure | Modal price in ₹ per Quintal |
| Volume measure | Arrivals in metric tonnes |

### 3.3 Data Quality Issues & Handling
- `min_price` column had non-numeric entries in a small number of rows — coerced to NULL
- `arrivals_unit` is uniformly "NR" (not recorded) — the `arrivals_tonnes` column is used directly
- Zero-arrival records exist (price-only reports) — retained for price analysis, excluded from volume analysis
- No duplicate records found after index_id verification

---

## 4. METHODOLOGY

### 4.1 Data Pipeline
```
AgMarknet (CSV) → PostgreSQL (raw table) → Computed columns + Indexes
→ Analytical Views → Python Analysis → Power BI Dashboard
```

### 4.2 PostgreSQL Design
The raw data was loaded into a single fact table `agmarket_rampur`. Six analytical views
were created on top:
- `vw_yearly_price_summary` — for trend charts
- `vw_seasonal_monthly` — for heatmaps and seasonal guides
- `vw_market_performance` — for mandi comparisons
- `vw_investment_score` — composite scoring model
- `vw_yoy_price_change` — year-over-year KPIs
- `vw_risk_profile` — volatility bucketing

### 4.3 Investment Score Formula
A composite investment score (0–100) was designed with three weighted components:

```
Investment Score =
    (Price Rise Per Year / 500)  × 40    [Trend momentum — 40%]
  + (Seasonal Gap %)              × 30    [Seasonal opportunity — 30%]
  + (Avg Price / Max Avg Price)   × 30    [Absolute market value — 30%]
```

### 4.4 Risk Classification
Daily price spread percentage was used to bucket commodities into risk tiers:
- **Low Risk:** Spread < 10% of modal price
- **Medium Risk:** Spread 10–25%
- **High Risk:** Spread > 25%

### 4.5 Seasonal Analysis
For each commodity, average modal price was computed by month (1–12) across all years.
The month with the highest average became the "peak sell month" and the month with the
lowest became the "best buy month." The gap between them was expressed as a percentage
opportunity.

### 4.6 Trend Analysis (Python)
Linear regression (scipy.stats.linregress) was applied to yearly average prices per
commodity. The slope (₹ per year) and R² (goodness of fit) were reported.

---

## 5. RESULTS

### 5.1 Market Structure
Shahabad (New Mandi) dominates district arrivals with 49% share, followed by Rampur
mandi at 35%. Milak and Tanda are smaller, tehsil-level markets.

The commodity mix is diverse: Cereals dominate by volume, while Oils, Pulses, and Fruits
dominate by price value.

### 5.2 Price Trends
District-wide average modal price rose from ₹2,862/quintal in 2019 to ₹3,837 in 2021 —
a 34% increase. This was followed by a correction to ₹3,256 in 2023. The 2019–2021 rise
reflects a combination of COVID supply disruptions, logistics bottlenecks, and general
food price inflation.

### 5.3 Top Value Commodities
Mustard Oil leads at ₹11,361/quintal average, followed by processed pulses (Urd Dal,
Arhar Dal) at ₹8,000–8,500 range. These represent the highest-earning segment for
farmers and traders who can access processing or value addition.

### 5.4 Seasonal Patterns
The most dramatic seasonal opportunity belongs to Ridge Gourd — a 733% gap between
its peak and trough months. Peas (Wet) show a 494% gap. These extreme seasonal swings
indicate that cold storage or timed selling can dramatically increase farmer income for
vegetables.

Staple crops like Wheat and Rice show much smaller seasonal variation (20–40%) as
their prices are influenced by MSP (Minimum Support Price) policy.

### 5.5 COVID-19 Impact
The sharpest price declines in 2020 hit export-quality and food-service-dependent crops:
- Basmati Paddy: -16.5%
- Green Chilli: -13.0%
- Capsicum: -8.9%

Staple cereals (Wheat, Rice, Common Paddy) were shielded by government procurement.
Most affected commodities recovered to or above 2019 levels by 2021.

### 5.6 Investment Score Leaders
Top scoring commodities based on the composite investment model:
1. Mustard Oil (high absolute value + stable trend)
2. Arhar Dal (strong rising trend + consistent demand)
3. Black Gram Dal (high value)
4. Mustard (oilseed with strong trajectory)
5. Apple (high value, seasonal storage opportunity)

---

## 6. DISCUSSION

### What Makes This Analysis Different
Most agricultural data projects use generic datasets and produce descriptive statistics.
This project is different in three ways:

**Hyper-local focus:** All 44,911 records are from a single district, making the findings
directly actionable for residents of Rampur — not just academically interesting.

**Prescriptive analysis:** Beyond describing what happened, the project answers "what
should you do?" — when to sell, what to grow, where to trade, what risk category each
crop falls into.

**Multi-audience design:** The same dataset is analyzed through three different lenses —
farmer (seasonal strategy), trader (risk/reward), and policymaker (infrastructure gaps).

### Limitations
- Data coverage ends in March 2023 — more recent trends are not captured
- `arrivals_unit` is unrecorded, limiting some volume analyses
- Some commodities appear only in certain years, making trend analysis less reliable for rare crops
- The investment score is a heuristic model, not a guaranteed predictor of future prices

---

## 7. CONCLUSIONS

1. Rampur's agricultural market is dominated by Wheat in volume and Mustard Oil in value
2. Vegetables present the highest seasonal opportunity — cold storage infrastructure would directly increase farmer income
3. COVID-19 disproportionately impacted premium and export crops; staples were protected
4. Pulses represent the best long-term investment direction for farmers in this district
5. Shahabad (New Mandi) is the most important market node — infrastructure investment here has the highest multiplier effect

---

## 8. FUTURE WORK

- Add weather data (rainfall, temperature) to correlate with price movements
- Extend to neighboring districts (Moradabad, Bareilly) for regional comparison
- Create a mobile-friendly web app for farmers to query seasonal guides
- Integrate with real-time AgMarknet API for live dashboard updates

---

## 9. REFERENCES

1. AgMarknet — Directorate of Marketing & Inspection, GoI. https://agmarknet.gov.in
2. NDSAP — National Data Sharing and Accessibility Policy, Government of India
3. McKinsey Global Institute. *Digital India: Technology to transform a connected nation.* 2019
4. NABARD. *All India Rural Financial Inclusion Survey.* 2021

---

*This report was prepared as part of a data analytics project on agricultural market intelligence.*
*All data sourced from publicly available government records.*
