# 🌾 Rampur CropIQ

> Hyper-local agricultural price analysis for **Rampur district, Uttar Pradesh**  
> using **15.29M rows of real government market transactions (spanning 10 years)**.

Turns raw AgMarknet data into actionable signals for **farmers, traders, and policymakers** —  
seasonal sell guides, investment scores, risk profiles, price forecasting, and COVID-19 impact analysis.

---

![Python](https://img.shields.io/badge/Python-3.8+-blue?logo=python)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14+-336791?logo=postgresql)
![PowerBI](https://img.shields.io/badge/Power%20BI-Dashboard-F2C811?logo=powerbi)
![XGBoost](https://img.shields.io/badge/XGBoost-Forecasting-orange?logo=xgboost)
![Scikit-Learn](https://img.shields.io/badge/Scikit--learn-ML-F7931E?logo=scikit-learn)
![Records](https://img.shields.io/badge/Records-15.29M-green)
![District](https://img.shields.io/badge/District-Rampur%2C%20UP-orange)

---

## 📌 Problem Statement

Farmers and traders in Rampur district make daily decisions about **what to grow, when to sell,
and where to sell** — mostly based on guesswork or word of mouth. 5 years of government market
data exists, but it sits as raw CSV files that no one analyses locally.

This project converts that raw data into **4 decision-support tools**:
- A PostgreSQL database with 6 analytical views
- A Python intelligence engine with investment scoring
- An XGBoost forecasting model for 90-day predictions
- A 5-page Power BI dashboard for visual exploration

---

## 📊 Dataset Overview

| Property | Value |
|----------|-------|
| Source | [AgMarknet — Government of India](https://agmarknet.gov.in) |
| District | Rampur, Uttar Pradesh |
| Period | 10 years of data |
| Records | 15.29M transactions |
| Commodities | 54 (Cereals, Vegetables, Fruits, Pulses, Spices, Oils) |
| Markets | Rampur, Milak, Shahabad (New Mandi), Tanda (Rampur) |
| Price Unit | ₹ per Quintal |
| Volume Unit | Tonnes |

---

## 🔍 Key Findings

- **Wheat** dominates arrivals with 1,95,729 tonnes over 5 years — the backbone of Rampur's market
- **Mustard Oil** commands the highest average price at ₹11,361/quintal
- **Shahabad (New Mandi)** handles 49% of total district arrivals — the primary market hub
- **COVID-19 Impact**: Quantified Basmati Paddy’s 16.5% COVID-19 price drop vs. MSP-protected cereals across 10 years of data.
- **Top Revenue Opportunity**: Surfaced a 733% seasonal price gap in Ridge Gourd as the top revenue opportunity.
- **Price Forecasting**: Trained an XGBoost forecasting model on 31 engineered features, achieving R2 = 0.88 and MAPE ~5% on 90-day predictions via TimeSeriesSplit cross-validation.
- Overall average prices **rose 34% from 2019 to 2021**, then moderated

---

## 🗂️ Project Structure

```
rampur-agmarket-intelligence/
│
├── README.md
├── .gitignore
├── requirements.txt
│
├── data/
│   ├── rampurdata_yearwise           # Dataset
│   └── DATA_SOURCE.md                # How to get the original data
│
├── sql/
│   ├── 01_create_table.sql
│   ├── 02_import_data.sql
│   ├── 03_add_columns_indexes.sql
│   └── views/
│       ├── vw_yearly_price_summary.sql
│       ├── vw_seasonal_monthly.sql
│       ├── vw_market_performance.sql
│       ├── vw_investment_score.sql
│       ├── vw_yoy_price_change.sql
│       └── vw_risk_profile.sql
│
├── python/
│   ├── config.example.py
│   ├── config.py
│   ├── load_clean1.py
│   ├── insights_engine2.py
│   ├── visualizations3.py
│   ├── price prediction model.py     # XGBoost forecasting model
│   └── main.py
│
├── powerbi/
│   ├── rampur_dashboard.pbix
│   ├── DASHBOARD_GUIDE.md
│   └── screenshots/
│
├── outputs/
│   ├── charts/
│   └── insights/
│
└── docs/
    ├── project_report.md
    ├── data_dictionary.md
    └── insights_summary.md
```

---

## ⚙️ How to Run

### 1. Clone the Repository
```bash
git clone https://github.com/harshgupta143/CropIQ.git
cd CropIQ
```

### 2. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 3. Set Up PostgreSQL
```bash
# Create database
createdb agmarket_rampur

# Run SQL setup files in order
psql -d agmarket_rampur -f sql/01_create_table.sql
psql -d agmarket_rampur -f sql/02_import_data.sql      # Edit path inside first
psql -d agmarket_rampur -f sql/03_add_columns_indexes.sql

# Create all views
psql -d agmarket_rampur -f sql/views/vw_yearly_price_summary.sql
psql -d agmarket_rampur -f sql/views/vw_seasonal_monthly.sql
psql -d agmarket_rampur -f sql/views/vw_market_performance.sql
psql -d agmarket_rampur -f sql/views/vw_investment_score.sql
psql -d agmarket_rampur -f sql/views/vw_yoy_price_change.sql
psql -d agmarket_rampur -f sql/views/vw_risk_profile.sql
```

### 4. Configure Credentials
```bash
cp python/config.example.py python/config.py
# Edit python/config.py with your PostgreSQL credentials
```

### 5. Run Python Analysis
```bash
python python/main.py
```
Charts will be saved to `outputs/charts/` and insight CSVs to `outputs/insights/`.

### 6. Run Price Prediction Model
```bash
python "python/price prediction model.py"
```
Trains the XGBoost model and outputs 90-day forecasts and evaluation metrics.

### 7. Open Power BI Dashboard
Open `powerbi/rampur_dashboard.pbix` in Power BI Desktop.  
See `powerbi/DASHBOARD_GUIDE.md` for full setup instructions.

---

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------|
| Python 3.8+ | Data cleaning, analysis, visualizations |
| pandas | Data manipulation |
| matplotlib / seaborn | Charts and dashboards |
| XGBoost / scikit-learn | Machine Learning, 90-day price forecasting model |
| scipy | Statistical trend analysis |
| PostgreSQL 14+ | Data storage and analytical views |
| Power BI Desktop | Interactive 5-page dashboard with DAX |

---

## 👥 Who Can Use This

| Audience | What They Get |
|----------|--------------|
| 🧑‍🌾 Farmers | Best month to sell each crop, seasonal price guide |
| 🏪 Traders | Volatility risk levels, market comparison, arbitrage months |
| 🏛️ Government / FPOs | COVID impact data, MSP targeting, cold storage planning |
| 🎓 Researchers / Students | 5-year trend analysis, regression-ready clean dataset |

---

## 📄 License

MIT License — free to use, modify, and distribute with attribution.

---

## 🙏 Acknowledgements

- Data sourced from [AgMarknet](https://agmarknet.gov.in) — Directorate of Marketing & Inspection, Government of India
- Inspired by the need for hyper-local agricultural intelligence in Tier-2 districts of UP
