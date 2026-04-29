"""
==========================================================
  RAMPUR AGMARKET INTELLIGENCE SYSTEM
  District: Rampur, Uttar Pradesh | Data: 2019–2023
  Source: AgMarknet | Author: Harsh Gupta
==========================================================

PURPOSE:
  This script provides actionable agricultural market insights
  for Rampur district — price trends, seasonal patterns,
  investment signals, and market recommendations.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.ticker as mticker
import seaborn as sns
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────
DATA_PATH = "C:\\agmarket\\DATA\\rampurdata_yearwise"   # change to your file path
OUTPUT_DIR = "rampur_outputs"       # folder where charts will be saved

import os
os.makedirs(OUTPUT_DIR, exist_ok=True)

PALETTE = {
    'primary':   '#1B4F72',
    'secondary': '#2E86AB',
    'accent':    '#F18F01',
    'positive':  '#2D6A4F',
    'negative':  '#D62828',
    'light':     '#EAF4FB',
}

plt.rcParams.update({
    'figure.facecolor': 'white',
    'axes.facecolor':   '#F9FBFC',
    'axes.grid':        True,
    'grid.alpha':       0.3,
    'font.family':      'DejaVu Sans',
})

# ─────────────────────────────────────────────
# 1. LOAD & CLEAN DATA
# ─────────────────────────────────────────────

def load_data(path):
    df = pd.read_csv(path)

    # Parse dates
    df['report_date'] = pd.to_datetime(df['report_date'])
    df['year']        = df['report_date'].dt.year
    df['month']       = df['report_date'].dt.month
    df['month_name']  = df['report_date'].dt.strftime('%b')
    df['yearmonth']   = df['report_date'].dt.to_period('M')

    # Clean prices — some rows have min_price as string
    df['min_price'] = pd.to_numeric(df['min_price'], errors='coerce')

    # Price spread (market volatility proxy)
    df['price_spread'] = df['max_price'] - df['min_price']
    df['spread_pct']   = (df['price_spread'] / df['modal_price'].replace(0, np.nan)) * 100

    # YoY price change per commodity
    yearly_modal = (df.groupby(['commodity', 'year'])['modal_price']
                      .mean()
                      .reset_index()
                      .sort_values(['commodity', 'year']))
    yearly_modal['yoy_change_pct'] = (yearly_modal.groupby('commodity')['modal_price']
                                        .pct_change() * 100)
    df = df.merge(yearly_modal[['commodity', 'year', 'yoy_change_pct']],
                  on=['commodity', 'year'], how='left')

    print(f"✅ Loaded {len(df):,} records | {df['commodity'].nunique()} commodities "
          f"| {df['market_center'].nunique()} markets | {df['year'].min()}–{df['year'].max()}")
    return df
