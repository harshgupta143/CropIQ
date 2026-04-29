# ─────────────────────────────────────────────
# 2. INSIGHT ENGINE — ACTIONABLE SIGNALS
# ─────────────────────────────────────────────
import pandas as pd
import numpy as np
from scipy import stats

def generate_insights(df):
    """
    Returns a dictionary of DataFrames, each representing a
    specific actionable insight for farmers, traders, or policy makers.
    """
    insights = {}

    # ── 2a. TOP COMMODITIES BY AVERAGE MODAL PRICE (Investment value) ──
    top_value = (df.groupby('commodity')
                   .agg(avg_modal_price=('modal_price', 'mean'),
                        avg_arrivals=('arrivals_tonnes', 'mean'),
                        total_arrivals=('arrivals_tonnes', 'sum'),
                        records=('modal_price', 'count'))
                   .reset_index()
                   .sort_values('avg_modal_price', ascending=False))
    insights['top_value_commodities'] = top_value

    # ── 2b. PRICE TREND MOMENTUM (2019→2023 linear slope) ──
    trend_rows = []
    for commodity, grp in df.groupby('commodity'):
        grp_yearly = grp.groupby('year')['modal_price'].mean().reset_index()
        if len(grp_yearly) >= 3:
            slope, intercept, r, p, se = stats.linregress(grp_yearly['year'],
                                                           grp_yearly['modal_price'])
            trend_rows.append({
                'commodity':       commodity,
                'slope_per_year':  round(slope, 1),
                'r_squared':       round(r**2, 3),
                'trend_direction': '📈 Rising' if slope > 50 else ('📉 Falling' if slope < -50 else '➡️ Stable'),
                'avg_price':       round(grp_yearly['modal_price'].mean(), 1),
            })
    insights['price_trends'] = pd.DataFrame(trend_rows).sort_values('slope_per_year', ascending=False)

    # ── 2c. SEASONAL BEST MONTHS TO SELL ──
    seasonal = (df.groupby(['commodity', 'month', 'month_name'])['modal_price']
                  .mean()
                  .reset_index())
    # For each commodity, find peak and trough month
    peak_months = (seasonal.loc[seasonal.groupby('commodity')['modal_price'].idxmax()]
                            [['commodity', 'month_name', 'modal_price']]
                            .rename(columns={'month_name': 'peak_sell_month',
                                             'modal_price': 'peak_price'}))
    trough_months = (seasonal.loc[seasonal.groupby('commodity')['modal_price'].idxmin()]
                              [['commodity', 'month_name', 'modal_price']]
                              .rename(columns={'month_name': 'best_buy_month',
                                               'modal_price': 'trough_price'}))
    seasonal_guide = peak_months.merge(trough_months, on='commodity')
    seasonal_guide['price_opportunity_pct'] = (
        (seasonal_guide['peak_price'] - seasonal_guide['trough_price'])
        / seasonal_guide['trough_price'] * 100
    ).round(1)
    seasonal_guide = seasonal_guide.sort_values('price_opportunity_pct', ascending=False)
    insights['seasonal_guide'] = seasonal_guide

    # ── 2d. MARKET VOLATILITY (high spread = risky but potentially profitable) ──
    volatility = (df.groupby('commodity')
                    .agg(avg_spread_pct=('spread_pct', 'mean'),
                         avg_modal=('modal_price', 'mean'))
                    .reset_index()
                    .dropna()
                    .sort_values('avg_spread_pct', ascending=False))
    volatility['risk_category'] = pd.cut(volatility['avg_spread_pct'],
                                          bins=[0, 10, 25, 100],
                                          labels=['Low Risk', 'Medium Risk', 'High Risk'])
    insights['volatility'] = volatility

    # ── 2e. MARKET-WISE ARRIVALS (which mandi handles most volume) ──
    market_volume = (df.groupby(['market_center', 'commodity_group'])
                       .agg(total_arrivals=('arrivals_tonnes', 'sum'),
                            avg_price=('modal_price', 'mean'))
                       .reset_index()
                       .sort_values('total_arrivals', ascending=False))
    insights['market_volume'] = market_volume

    # ── 2f. COVID IMPACT ANALYSIS (2019→2020 drop) ──
    covid = (df[df['year'].isin([2019, 2020, 2021])]
               .groupby(['commodity', 'year'])['modal_price']
               .mean()
               .unstack('year')
               .reset_index()
               .dropna())
    covid.columns.name = None
    if 2019 in covid.columns and 2020 in covid.columns:
        covid['covid_drop_pct'] = ((covid[2020] - covid[2019]) / covid[2019] * 100).round(1)
        covid['recovery_pct']   = ((covid[2021] - covid[2020]) / covid[2020] * 100).round(1) \
                                    if 2021 in covid.columns else np.nan
        covid = covid.sort_values('covid_drop_pct')
    insights['covid_impact'] = covid

    # ── 2g. TOP 5 INVESTMENT OPPORTUNITIES (high price + rising + seasonal gap) ──
    merged = (insights['price_trends']
              .merge(insights['seasonal_guide'][['commodity', 'price_opportunity_pct']], on='commodity', how='left')
              .merge(insights['top_value_commodities'][['commodity', 'avg_modal_price', 'avg_arrivals']], on='commodity', how='left'))
    merged['investment_score'] = (
        merged['slope_per_year'].clip(lower=0) * 0.4 +
        merged['price_opportunity_pct'].fillna(0) * 0.3 +
        (merged['avg_modal_price'] / merged['avg_modal_price'].max()) * 100 * 0.3
    ).round(1)
    insights['investment_opportunities'] = merged.sort_values('investment_score', ascending=False).head(15)

    return insights
