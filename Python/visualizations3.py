# ─────────────────────────────────────────────
# 3. VISUALIZATIONS
# ─────────────────────────────────────────────
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.ticker as mticker
import seaborn as sns
from load_clean1 import PALETTE
import os

OUTPUT_DIR = r"C:\agmarket\Python\rampur_outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def plot_price_dashboard(df, insights):
    """Master dashboard with 6 key panels."""
    fig = plt.figure(figsize=(20, 14))
    fig.suptitle('RAMPUR DISTRICT — AGRICULTURAL MARKET INTELLIGENCE DASHBOARD\n2019–2023 | Source: AgMarknet',
                 fontsize=16, fontweight='bold', color=PALETTE['primary'], y=0.98)
    gs = gridspec.GridSpec(3, 3, figure=fig, hspace=0.45, wspace=0.35)

    # ── Panel 1: Top 10 Commodities by Price ──
    ax1 = fig.add_subplot(gs[0, :2])
    top10 = insights['top_value_commodities'].head(10)
    bars = ax1.barh(top10['commodity'], top10['avg_modal_price'],
                    color=PALETTE['secondary'], edgecolor='white')
    ax1.bar_label(bars, fmt='₹%.0f', padding=3, fontsize=9)
    ax1.set_title('Top 10 Commodities by Average Modal Price (₹/Quintal)', fontweight='bold')
    ax1.set_xlabel('Average Modal Price (₹/Quintal)')
    ax1.invert_yaxis()

    # ── Panel 2: Commodity Group Pie ──
    ax2 = fig.add_subplot(gs[0, 2])
    group_vol = df.groupby('commodity_group')['arrivals_tonnes'].sum()
    wedges, texts, autotexts = ax2.pie(
        group_vol, labels=group_vol.index, autopct='%1.0f%%',
        startangle=90, pctdistance=0.8,
        colors=sns.color_palette('Blues_d', len(group_vol)))
    ax2.set_title('Market Volume\nby Commodity Group', fontweight='bold')

    # ── Panel 3: Year-wise trend for top 5 commodities ──
    ax3 = fig.add_subplot(gs[1, :2])
    top5 = insights['top_value_commodities'].head(5)['commodity'].tolist()
    yearly = df[df['commodity'].isin(top5)].groupby(['year', 'commodity'])['modal_price'].mean().reset_index()
    for i, comm in enumerate(top5):
        sub = yearly[yearly['commodity'] == comm]
        ax3.plot(sub['year'], sub['modal_price'], marker='o', linewidth=2,
                 label=comm, color=sns.color_palette('tab10', 10)[i])
    ax3.set_title('Year-wise Price Trend — Top 5 Commodities', fontweight='bold')
    ax3.set_xlabel('Year')
    ax3.set_ylabel('Modal Price (₹/Quintal)')
    ax3.legend(fontsize=8, ncol=2)
    ax3.xaxis.set_major_locator(mticker.MaxNLocator(integer=True))

    # ── Panel 4: Market Volume by Mandi ──
    ax4 = fig.add_subplot(gs[1, 2])
    mandi_vol = df.groupby('market_center')['arrivals_tonnes'].sum().sort_values(ascending=True)
    ax4.barh(mandi_vol.index, mandi_vol.values, color=PALETTE['accent'])
    ax4.set_title('Total Arrivals\nby Market Center', fontweight='bold')
    ax4.set_xlabel('Tonnes')
    ax4.bar_label(ax4.containers[0], fmt='%.0f', padding=3, fontsize=9)

    # ── Panel 5: Seasonal Heatmap (avg price by month) ──
    ax5 = fig.add_subplot(gs[2, :2])
    top8 = insights['top_value_commodities'].head(8)['commodity'].tolist()
    pivot = df[df['commodity'].isin(top8)].pivot_table(
        index='commodity', columns='month', values='modal_price', aggfunc='mean')
    pivot.columns = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][:len(pivot.columns)]
    sns.heatmap(pivot, ax=ax5, cmap='YlOrRd', fmt='.0f', annot=True,
                linewidths=0.5, cbar_kws={'label': '₹/Quintal'}, annot_kws={'size': 7})
    ax5.set_title('Seasonal Price Heatmap — Best Months to Sell (₹/Quintal)', fontweight='bold')
    ax5.set_ylabel('')

    # ── Panel 6: Investment Score ──
    ax6 = fig.add_subplot(gs[2, 2])
    inv = insights['investment_opportunities'].head(8)
    colors = [PALETTE['positive'] if s > 50 else PALETTE['accent']
              for s in inv['investment_score']]
    ax6.barh(inv['commodity'], inv['investment_score'], color=colors)
    ax6.set_title('Investment\nOpportunity Score', fontweight='bold')
    ax6.set_xlabel('Score (0–100)')
    ax6.invert_yaxis()
    ax6.bar_label(ax6.containers[0], fmt='%.0f', padding=2, fontsize=9)

    plt.savefig(f'{OUTPUT_DIR}/01_master_dashboard.png', dpi=150, bbox_inches='tight')
    print(f"✅ Saved: {OUTPUT_DIR}/01_master_dashboard.png")
    plt.show()


def plot_seasonal_strategy(df):
    """Monthly price pattern for selected key crops."""
    crops = ['Wheat', 'Potato', 'Onion', 'Mustard', 'Tomato', 'Rice']
    crops = [c for c in crops if c in df['commodity'].unique()]

    fig, axes = plt.subplots(2, 3, figsize=(18, 10))
    fig.suptitle('SEASONAL PRICE PATTERNS — WHEN TO SELL FOR MAXIMUM PROFIT\nRampur District (2019–2023)',
                 fontsize=14, fontweight='bold', color=PALETTE['primary'])
    axes = axes.flatten()

    for i, crop in enumerate(crops):
        ax = axes[i]
        sub = df[df['commodity'] == crop]
        monthly = sub.groupby('month')['modal_price'].agg(['mean', 'std']).reset_index()
        monthly['month_name'] = pd.to_datetime(monthly['month'], format='%m').dt.strftime('%b')

        ax.fill_between(monthly['month'],
                        monthly['mean'] - monthly['std'],
                        monthly['mean'] + monthly['std'],
                        alpha=0.2, color=PALETTE['secondary'])
        ax.plot(monthly['month'], monthly['mean'], color=PALETTE['primary'],
                marker='o', linewidth=2.5, markersize=6)

        peak_idx = monthly['mean'].idxmax()
        ax.annotate(f"SELL: {monthly.loc[peak_idx, 'month_name']}",
                    xy=(monthly.loc[peak_idx, 'month'], monthly.loc[peak_idx, 'mean']),
                    xytext=(0, 10), textcoords='offset points',
                    fontsize=8, color=PALETTE['positive'],
                    fontweight='bold', ha='center',
                    arrowprops=dict(arrowstyle='->', color=PALETTE['positive']))

        ax.set_title(crop, fontweight='bold', fontsize=12)
        ax.set_xlabel('Month')
        ax.set_ylabel('Modal Price (₹/Quintal)')
        ax.set_xticks(monthly['month'])
        ax.set_xticklabels(monthly['month_name'], fontsize=8)
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'₹{x:,.0f}'))

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.savefig(f'{OUTPUT_DIR}/02_seasonal_strategy.png', dpi=150, bbox_inches='tight')
    print(f"✅ Saved: {OUTPUT_DIR}/02_seasonal_strategy.png")
    plt.show()


def plot_volatility_risk(df, insights):
    """Risk vs Reward scatter plot."""
    vol = insights['volatility'].merge(
        insights['price_trends'][['commodity', 'slope_per_year', 'trend_direction']],
        on='commodity', how='left'
    ).dropna(subset=['avg_spread_pct', 'avg_modal'])

    fig, ax = plt.subplots(figsize=(14, 9))

    color_map = {'Low Risk': PALETTE['positive'],
                 'Medium Risk': PALETTE['accent'],
                 'High Risk': PALETTE['negative']}

    for risk_cat, grp in vol.groupby('risk_category', observed=True):
        ax.scatter(grp['avg_spread_pct'], grp['avg_modal'],
                   label=risk_cat, color=color_map.get(str(risk_cat), 'grey'),
                   s=100, alpha=0.8, edgecolors='white', linewidths=0.8)

    for _, row in vol.iterrows():
        ax.annotate(row['commodity'],
                    (row['avg_spread_pct'], row['avg_modal']),
                    fontsize=7, alpha=0.8,
                    xytext=(3, 3), textcoords='offset points')

    ax.axvline(10, color='grey', linestyle='--', alpha=0.5, label='Low/Med Risk boundary')
    ax.axvline(25, color='grey', linestyle=':', alpha=0.5, label='Med/High Risk boundary')

    ax.set_title('RISK vs REWARD — Price Volatility vs Market Value\nRampur Agricultural Commodities 2019–2023',
                 fontweight='bold', fontsize=13)
    ax.set_xlabel('Average Price Spread % (Higher = More Volatile/Risky)', fontsize=11)
    ax.set_ylabel('Average Modal Price ₹/Quintal (Higher = More Valuable)', fontsize=11)
    ax.legend(fontsize=10)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'₹{x:,.0f}'))

    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/03_risk_vs_reward.png', dpi=150, bbox_inches='tight')
    print(f"✅ Saved: {OUTPUT_DIR}/03_risk_vs_reward.png")
    plt.show()


# ─────────────────────────────────────────────
# 4. RECOMMENDATION ENGINE — TEXT OUTPUT
# ─────────────────────────────────────────────

def print_recommendations(insights):
    divider = "=" * 65

    print(f"\n{divider}")
    print("  RAMPUR AGMARKET — ACTIONABLE INTELLIGENCE REPORT")
    print(divider)

    # ─ A. Investment Opportunities ─
    print("\n📊 TOP INVESTMENT OPPORTUNITIES (by Score)")
    print("-" * 50)
    inv = insights['investment_opportunities'].head(8)
    for _, r in inv.iterrows():
        direction = r.get('trend_direction', '➡️ Stable')
        print(f"  {r['commodity']:<35} Score: {r['investment_score']:>5.1f}  {direction}")

    # ─ B. Seasonal Selling Guide ─
    print(f"\n📅 SEASONAL SELLING GUIDE — Best & Worst Months")
    print("-" * 50)
    sg = insights['seasonal_guide'].head(10)
    for _, r in sg.iterrows():
        print(f"  {r['commodity']:<30} "
              f"SELL in {r['peak_sell_month']:>4}  |  "
              f"BUY in {r['best_buy_month']:>4}  |  "
              f"Opportunity: {r['price_opportunity_pct']:>5.1f}%")

    # ─ C. Price Trend Winners ─
    print(f"\n📈 FASTEST GROWING COMMODITIES (₹/year price increase)")
    print("-" * 50)
    pt = insights['price_trends'][insights['price_trends']['slope_per_year'] > 0].head(8)
    for _, r in pt.iterrows():
        print(f"  {r['commodity']:<35} +₹{r['slope_per_year']:>6.0f}/yr  R²={r['r_squared']:.2f}")

    # ─ D. Who Should Do What ─
    print(f"\n🧑‍🌾 WHO BENEFITS FROM THIS DATA?")
    print("-" * 50)
    print("""
  FARMERS:
  → Use seasonal guide to plan harvest timing
  → Sell in peak months to maximize income
  → Diversify toward high-value rising crops

  TRADERS / COMMISSION AGENTS:
  → Use volatility chart to manage risk
  → Track arrival volumes to plan logistics
  → Identify arbitrage months (buy low, sell high)

  GOVERNMENT / FPOs:
  → Target MSP support for falling commodities
  → Plan cold storage investment for high-gap crops
  → Identify markets with thin arrivals needing support

  RESEARCHERS / STUDENTS:
  → Year-over-year trend analysis for thesis work
  → COVID-19 impact on agricultural prices
  → Seasonal regression modeling for forecasting
    """)

    print(divider)
    print("  END OF REPORT")
    print(divider)


# ─────────────────────────────────────────────
# 5. EXPORT INSIGHT TABLES TO CSV
# ─────────────────────────────────────────────

def export_insights(insights):
    exports = {
        'investment_opportunities': 'Investment Score & Trend',
        'seasonal_guide':           'Seasonal Buy-Sell Guide',
        'price_trends':             'Price Trend (Slope & Direction)',
        'volatility':               'Risk Category by Commodity',
        'top_value_commodities':    'Top Commodities by Price',
    }
    for key, label in exports.items():
        path = f"{OUTPUT_DIR}/{key}.csv"
        insights[key].to_csv(path, index=False)
        print(f"✅ Exported [{label}] → {path}")

