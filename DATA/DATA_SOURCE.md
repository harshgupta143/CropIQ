# DATA SOURCE GUIDE

## Where This Data Comes From

The dataset used in this project is sourced from **AgMarknet** — the official agricultural
marketing information network maintained by the **Directorate of Marketing & Inspection,
Ministry of Agriculture & Farmers Welfare, Government of India**.

🔗 Website: https://agmarknet.gov.in

---

## How to Download the Original Data

1. Go to https://agmarknet.gov.in
2. Click on **"Price & Arrival Data"** in the top navigation
3. Select filters:
   - **State:** Uttar Pradesh
   - **District:** Rampur
   - **Date Range:** 01-Jan-2019 to 22-Mar-2023
   - **Commodity:** All
4. Export as CSV
5. The full dataset (all India) is over **200 MB** — filter by district to get the Rampur slice

---

## About This Dataset

| Property | Detail |
|----------|--------|
| File used | `rampurdata_yearwise` |
| Format | CSV (comma-separated) |
| Size | ~44,911 rows after Rampur filter |
| Records represent | Daily price & arrival reports per commodity per market |
| Geography | Rampur District, Uttar Pradesh (4 mandis) |
| Time period | 2019-01-01 to 2023-03-22 |

---

## Why Raw Data Is Not in This Repository

The original full dataset from AgMarknet is **over 200 MB** and contains data for
all districts across India. GitHub has a 100 MB per-file limit and it is bad practice
to store large raw data files in version control.

The **processed insight CSVs** in `outputs/insights/` are derived summaries and are
small enough to commit — they are included in the repository.

To recreate the full analysis:
1. Download the Rampur slice from AgMarknet (instructions above)
2. Place it at `data/raw/rampurdata_yearwise`
3. Run `python python/main.py`

---

## Data License

AgMarknet data is published by the Government of India under the
**National Data Sharing and Accessibility Policy (NDSAP)** and is free for
public, research, and non-commercial use with attribution.

Please cite as:
> AgMarknet, Directorate of Marketing & Inspection, Ministry of Agriculture & Farmers Welfare,
> Government of India. https://agmarknet.gov.in
