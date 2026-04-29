"""
================================================================
  RAMPUR AGMARKET — PRICE PREDICTION MODEL (MVP)
  Algorithm: XGBoost with Lag Features + Seasonality
  Predicts: Next 30/60/90 day modal price per commodity
================================================================

INSTALL DEPENDENCIES:
    pip install xgboost scikit-learn pandas numpy matplotlib seaborn

RUN:
    python rampur_price_predictor.py
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


from xgboost import XGBRegressor
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.preprocessing import LabelEncoder

# ─────────────────────────────────────────────
# CONFIG — change these
# ─────────────────────────────────────────────
DATA_PATH      = r"C:\agmarket\Python\rampurdata_yearwise"   # your file path
OUTPUT_DIR     = "model_outputs"
PREDICT_DAYS   = 90        # forecast horizon (30, 60, or 90)
TARGET_CROPS   = [         # crops to build models for
    "Wheat", "Potato", "Onion", "Mustard", "Tomato", "Rice"
]

import os
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ─────────────────────────────────────────────
# STEP 1: LOAD & PREPARE DATA
# ─────────────────────────────────────────────

def load_and_prepare(path):
    df = pd.read_csv(path)
    df['report_date'] = pd.to_datetime(df['report_date'])
    df['min_price']   = pd.to_numeric(df['min_price'], errors='coerce')
    df = df[df['modal_price'] > 0].copy()

    # Date features
    df['year']       = df['report_date'].dt.year
    df['month']      = df['report_date'].dt.month
    df['day']        = df['report_date'].dt.day
    df['dayofweek']  = df['report_date'].dt.dayofweek
    df['dayofyear']  = df['report_date'].dt.dayofyear
    df['quarter']    = df['report_date'].dt.quarter

    # Cyclic month encoding (captures Jan ↔ Dec similarity)
    df['month_sin']  = np.sin(2 * np.pi * df['month'] / 12)
    df['month_cos']  = np.cos(2 * np.pi * df['month'] / 12)

    # Crop season
    df['crop_season'] = df['month'].apply(
        lambda m: 0 if m in [12,1,2] else (1 if m in [3,4,5] else 2)
    )  # 0=Rabi, 1=Zaid, 2=Kharif

    # Encode market center
    le_market = LabelEncoder()
    df['market_encoded'] = le_market.fit_transform(df['market_center'])

    print(f"✅ Loaded {len(df):,} clean records")
    return df, le_market


def build_crop_features(df, crop):
    """
    Build lag features + rolling stats for a single crop.
    Uses daily average across all markets for that crop.
    """
    sub = (df[df['commodity'] == crop]
             .groupby('report_date')
             .agg(
                 modal_price     = ('modal_price',     'mean'),
                 arrivals_tonnes = ('arrivals_tonnes',  'sum'),
                 price_spread    = ('modal_price',      lambda x: x.max()-x.min()),
             )
             .reset_index()
             .sort_values('report_date'))

    # Fill date gaps (XGBoost needs a consistent feature, not perfect dates)
    date_range = pd.date_range(sub['report_date'].min(), sub['report_date'].max(), freq='D')
    sub = sub.set_index('report_date').reindex(date_range).reset_index()
    sub.columns = ['report_date'] + list(sub.columns[1:])

    # Forward fill gaps (market closed on holidays)
    sub['modal_price']     = sub['modal_price'].ffill()
    sub['arrivals_tonnes'] = sub['arrivals_tonnes'].fillna(0)
    sub['price_spread']    = sub['price_spread'].fillna(0)

    # Date features
    sub['year']      = sub['report_date'].dt.year
    sub['month']     = sub['report_date'].dt.month
    sub['day']       = sub['report_date'].dt.day
    sub['dayofweek'] = sub['report_date'].dt.dayofweek
    sub['dayofyear'] = sub['report_date'].dt.dayofyear
    sub['quarter']   = sub['report_date'].dt.quarter
    sub['month_sin'] = np.sin(2 * np.pi * sub['month'] / 12)
    sub['month_cos'] = np.cos(2 * np.pi * sub['month'] / 12)
    sub['crop_season'] = sub['month'].apply(
        lambda m: 0 if m in [12,1,2] else (1 if m in [3,4,5] else 2)
    )

    # ── LAG FEATURES (the most powerful predictors) ──
    for lag in [1, 3, 7, 14, 30, 60, 90]:
        sub[f'lag_{lag}'] = sub['modal_price'].shift(lag)

    # ── ROLLING WINDOW STATISTICS ──
    for window in [7, 14, 30]:
        sub[f'roll_mean_{window}'] = sub['modal_price'].shift(1).rolling(window).mean()
        sub[f'roll_std_{window}']  = sub['modal_price'].shift(1).rolling(window).std()
        sub[f'roll_min_{window}']  = sub['modal_price'].shift(1).rolling(window).min()
        sub[f'roll_max_{window}']  = sub['modal_price'].shift(1).rolling(window).max()

    # Momentum features
    sub['price_change_7d']  = sub['lag_1'] - sub['lag_7']
    sub['price_change_30d'] = sub['lag_1'] - sub['lag_30']
    sub['price_pct_7d']     = (sub['price_change_7d'] / sub['lag_7'].replace(0, np.nan)) * 100

    # Drop rows without enough lag history
    sub = sub.dropna().reset_index(drop=True)
    return sub


# ─────────────────────────────────────────────
# STEP 2: TRAIN MODEL
# ─────────────────────────────────────────────

FEATURE_COLS = [
    'year', 'month', 'day', 'dayofweek', 'dayofyear', 'quarter',
    'month_sin', 'month_cos', 'crop_season',
    'arrivals_tonnes', 'price_spread',
    'lag_1', 'lag_3', 'lag_7', 'lag_14', 'lag_30', 'lag_60', 'lag_90',
    'roll_mean_7',  'roll_std_7',  'roll_min_7',  'roll_max_7',
    'roll_mean_14', 'roll_std_14', 'roll_min_14', 'roll_max_14',
    'roll_mean_30', 'roll_std_30', 'roll_min_30', 'roll_max_30',
    'price_change_7d', 'price_change_30d', 'price_pct_7d',
]


def train_model(sub, crop):
    X = sub[FEATURE_COLS]
    y = sub['modal_price']

    # Time-series split (never shuffle time series data!)
    tscv   = TimeSeriesSplit(n_splits=4)
    splits = list(tscv.split(X))
    train_idx, test_idx = splits[-1]   # Use last split as held-out test

    X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
    y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]

    model = XGBRegressor(
        n_estimators      = 500,
        learning_rate     = 0.05,
        max_depth         = 6,
        subsample         = 0.8,
        colsample_bytree  = 0.8,
        min_child_weight  = 3,
        reg_alpha         = 0.1,   # L1 regularization
        reg_lambda        = 1.0,   # L2 regularization
        random_state      = 42,
        n_jobs            = -1,
        early_stopping_rounds = 30,
        eval_metric       = 'mae',
        verbosity         = 0,
    )

    model.fit(
        X_train, y_train,
        eval_set=[(X_test, y_test)],
        verbose=False
    )

    # Metrics
    y_pred = model.predict(X_test)
    mae    = mean_absolute_error(y_test, y_pred)
    rmse   = np.sqrt(mean_squared_error(y_test, y_pred))
    r2     = r2_score(y_test, y_pred)
    mape   = np.mean(np.abs((y_test - y_pred) / y_test.replace(0, np.nan))) * 100

    print(f"\n  📊 {crop} Model Performance:")
    print(f"     MAE  : ₹{mae:.0f}/quintal   (avg error)")
    print(f"     RMSE : ₹{rmse:.0f}/quintal")
    print(f"     R²   : {r2:.3f}          (1.0 = perfect)")
    print(f"     MAPE : {mape:.1f}%        (% error)")

    dates_test   = sub['report_date'].iloc[test_idx]
    return model, X_test, y_test, y_pred, dates_test, {'mae': mae, 'rmse': rmse, 'r2': r2, 'mape': mape}


# ─────────────────────────────────────────────
# STEP 3: FORECAST FUTURE PRICES
# ─────────────────────────────────────────────

def forecast_future(model, sub, days=90):
    """
    Recursive multi-step forecast:
    Predict day+1, add to history, predict day+2, etc.
    This is how you make real forecasts beyond the training data.
    """
    history = sub.copy()
    last_date = history['report_date'].max()
    forecasts = []

    for i in range(1, days + 1):
        future_date = last_date + pd.Timedelta(days=i)

        # Build one row of features using latest history
        last_row = history.iloc[-1].copy()

        row = {
            'year':            future_date.year,
            'month':           future_date.month,
            'day':             future_date.day,
            'dayofweek':       future_date.dayofweek,
            'dayofyear':       future_date.dayofyear,
            'quarter':         future_date.quarter,
            'month_sin':       np.sin(2 * np.pi * future_date.month / 12),
            'month_cos':       np.cos(2 * np.pi * future_date.month / 12),
            'crop_season':     0 if future_date.month in [12,1,2] else (1 if future_date.month in [3,4,5] else 2),
            'arrivals_tonnes': history['arrivals_tonnes'].tail(30).mean(),  # avg recent arrivals
            'price_spread':    history['price_spread'].tail(30).mean(),
            'lag_1':           history['modal_price'].iloc[-1],
            'lag_3':           history['modal_price'].iloc[-3],
            'lag_7':           history['modal_price'].iloc[-7],
            'lag_14':          history['modal_price'].iloc[-14],
            'lag_30':          history['modal_price'].iloc[-30],
            'lag_60':          history['modal_price'].iloc[-60],
            'lag_90':          history['modal_price'].iloc[-90],
            'roll_mean_7':     history['modal_price'].iloc[-7:].mean(),
            'roll_std_7':      history['modal_price'].iloc[-7:].std(),
            'roll_min_7':      history['modal_price'].iloc[-7:].min(),
            'roll_max_7':      history['modal_price'].iloc[-7:].max(),
            'roll_mean_14':    history['modal_price'].iloc[-14:].mean(),
            'roll_std_14':     history['modal_price'].iloc[-14:].std(),
            'roll_min_14':     history['modal_price'].iloc[-14:].min(),
            'roll_max_14':     history['modal_price'].iloc[-14:].max(),
            'roll_mean_30':    history['modal_price'].iloc[-30:].mean(),
            'roll_std_30':     history['modal_price'].iloc[-30:].std(),
            'roll_min_30':     history['modal_price'].iloc[-30:].min(),
            'roll_max_30':     history['modal_price'].iloc[-30:].max(),
            'price_change_7d':  history['modal_price'].iloc[-1] - history['modal_price'].iloc[-7],
            'price_change_30d': history['modal_price'].iloc[-1] - history['modal_price'].iloc[-30],
            'price_pct_7d':    ((history['modal_price'].iloc[-1] - history['modal_price'].iloc[-7])
                                / history['modal_price'].iloc[-7]) * 100,
        }

        X_future = pd.DataFrame([row])[FEATURE_COLS]
        pred_price = model.predict(X_future)[0]

        # Simple confidence interval: ± rolling std of recent residuals
        confidence = history['modal_price'].tail(30).std() * 0.5

        forecasts.append({
            'date':       future_date,
            'predicted':  pred_price,
            'lower':      pred_price - confidence,
            'upper':      pred_price + confidence,
        })

        # Add prediction to history for next iteration
        new_row = pd.DataFrame([{
            'report_date':    future_date,
            'modal_price':    pred_price,
            'arrivals_tonnes': row['arrivals_tonnes'],
            'price_spread':   row['price_spread'],
        }])
        history = pd.concat([history, new_row], ignore_index=True)

    return pd.DataFrame(forecasts)


# ─────────────────────────────────────────────
# STEP 4: VISUALIZATIONS
# ─────────────────────────────────────────────

def plot_results(sub, y_test, y_pred, dates_test, forecast_df, crop, metrics):
    fig, axes = plt.subplots(2, 2, figsize=(16, 10))
    fig.suptitle(f'Price Prediction Model — {crop}\nRampur District | XGBoost',
                 fontsize=14, fontweight='bold')

    # ── Panel 1: Actual vs Predicted (test set) ──
    ax1 = axes[0, 0]
    ax1.plot(dates_test.values, y_test.values,
             label='Actual', color='#1B4F72', linewidth=1.5, alpha=0.9)
    ax1.plot(dates_test.values, y_pred,
             label='Predicted', color='#F18F01', linewidth=1.5, linestyle='--', alpha=0.9)
    ax1.set_title(f'Actual vs Predicted (Test Set)\nR²={metrics["r2"]:.3f}  MAE=₹{metrics["mae"]:.0f}')
    ax1.set_ylabel('Modal Price (₹/Quintal)')
    ax1.legend()
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'₹{x:,.0f}'))
    ax1.tick_params(axis='x', rotation=30)

    # ── Panel 2: Future Forecast ──
    ax2 = axes[0, 1]
    last_60 = sub.tail(60)
    ax2.plot(last_60['report_date'], last_60['modal_price'],
             color='#1B4F72', linewidth=1.5, label='Historical (last 60 days)')
    ax2.plot(forecast_df['date'], forecast_df['predicted'],
             color='#2D6A4F', linewidth=2, label=f'{PREDICT_DAYS}-day Forecast')
    ax2.fill_between(forecast_df['date'],
                     forecast_df['lower'], forecast_df['upper'],
                     alpha=0.2, color='#2D6A4F', label='Confidence range')
    ax2.axvline(sub['report_date'].max(), color='grey', linestyle=':', alpha=0.7)
    ax2.set_title(f'Price Forecast — Next {PREDICT_DAYS} Days')
    ax2.set_ylabel('Modal Price (₹/Quintal)')
    ax2.legend(fontsize=8)
    ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'₹{x:,.0f}'))
    ax2.tick_params(axis='x', rotation=30)

    # ── Panel 3: Feature Importance ──
    ax3 = axes[1, 0]
    feat_imp = pd.Series(
        model.feature_importances_, index=FEATURE_COLS
    ).sort_values(ascending=True).tail(15)
    feat_imp.plot(kind='barh', ax=ax3, color='#2E86AB', edgecolor='white')
    ax3.set_title('Top 15 Features Driving Price')
    ax3.set_xlabel('Importance Score')
    ax3.tick_params(axis='y', labelsize=9)

    # ── Panel 4: Residuals ──
    ax4 = axes[1, 1]
    residuals = y_test.values - y_pred
    ax4.scatter(y_pred, residuals, alpha=0.4, color='#2E86AB', s=20)
    ax4.axhline(0, color='red', linestyle='--', linewidth=1)
    ax4.set_xlabel('Predicted Price (₹/Quintal)')
    ax4.set_ylabel('Residual (Actual - Predicted)')
    ax4.set_title(f'Residuals Plot\nMAPE={metrics["mape"]:.1f}%')
    ax4.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'₹{x:,.0f}'))

    plt.tight_layout()
    path = f'{OUTPUT_DIR}/prediction_{crop.replace(" ", "_").replace("/", "_")}.png'
    plt.savefig(path, dpi=130, bbox_inches='tight')
    print(f"  ✅ Saved chart: {path}")
    plt.show()


def plot_model_comparison(results_summary):
    """Compare R² and MAPE across all crops."""
    df_r = pd.DataFrame(results_summary).T
    df_r = df_r.sort_values('r2', ascending=False)

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.suptitle('Model Performance Across Crops — Rampur District',
                 fontsize=13, fontweight='bold')

    colors_r2   = ['#2D6A4F' if v > 0.8 else '#F18F01' if v > 0.6 else '#D62828'
                   for v in df_r['r2']]
    colors_mape = ['#2D6A4F' if v < 10 else '#F18F01' if v < 20 else '#D62828'
                   for v in df_r['mape']]

    axes[0].barh(df_r.index, df_r['r2'].astype(float), color=colors_r2, edgecolor='white')
    axes[0].axvline(0.8, color='green', linestyle='--', alpha=0.5, label='Good (0.8+)')
    axes[0].axvline(0.6, color='orange', linestyle='--', alpha=0.5, label='Acceptable (0.6+)')
    axes[0].set_title('R² Score (higher = better, max 1.0)')
    axes[0].set_xlabel('R² Score')
    axes[0].legend(fontsize=8)
    axes[0].bar_label(axes[0].containers[0], fmt='%.3f', padding=3, fontsize=9)

    axes[1].barh(df_r.index, df_r['mape'].astype(float), color=colors_mape, edgecolor='white')
    axes[1].axvline(10, color='green', linestyle='--', alpha=0.5, label='Good (<10%)')
    axes[1].axvline(20, color='orange', linestyle='--', alpha=0.5, label='Acceptable (<20%)')
    axes[1].set_title('MAPE % (lower = better, closer to 0)')
    axes[1].set_xlabel('MAPE %')
    axes[1].legend(fontsize=8)
    axes[1].bar_label(axes[1].containers[0], fmt='%.1f%%', padding=3, fontsize=9)

    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/model_comparison.png', dpi=130, bbox_inches='tight')
    print(f"\n✅ Saved comparison chart: {OUTPUT_DIR}/model_comparison.png")
    plt.show()


def print_forecast_summary(crop, forecast_df, last_price):
    last_forecast = forecast_df['predicted'].iloc[-1]
    change_pct    = ((last_forecast - last_price) / last_price) * 100
    direction     = "📈 RISE" if change_pct > 2 else ("📉 FALL" if change_pct < -2 else "➡️  STABLE")

    print(f"\n  🔮 {crop} — {PREDICT_DAYS}-Day Forecast Summary:")
    print(f"     Current price : ₹{last_price:.0f}/quintal")
    print(f"     Forecast price: ₹{last_forecast:.0f}/quintal ({change_pct:+.1f}%)")
    print(f"     Direction     : {direction}")
    print(f"     Forecast range: ₹{forecast_df['lower'].min():.0f} – ₹{forecast_df['upper'].max():.0f}")
    print(f"     Peak forecast : ₹{forecast_df['predicted'].max():.0f} on {forecast_df.loc[forecast_df['predicted'].idxmax(), 'date'].strftime('%d %b %Y')}")


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 60)
    print("  RAMPUR AGMARKET — PRICE PREDICTION MODEL")
    print("=" * 60)

    print("\n📂 Loading data...")
    df, le_market = load_and_prepare(DATA_PATH)

    results_summary = {}

    for crop in TARGET_CROPS:
        if crop not in df['commodity'].unique():
            print(f"\n⚠️  {crop} not found in dataset, skipping.")
            continue

        print(f"\n{'─'*50}")
        print(f"🌾 Building model for: {crop}")

        # Build features
        sub = build_crop_features(df, crop)
        print(f"   Feature rows: {len(sub):,}")

        # Train
        model, X_test, y_test, y_pred, dates_test, metrics = train_model(sub, crop)
        results_summary[crop] = metrics

        # Forecast
        forecast_df = forecast_future(model, sub, days=PREDICT_DAYS)
        last_price  = sub['modal_price'].iloc[-1]
        print_forecast_summary(crop, forecast_df, last_price)

        # Save forecast CSV
        forecast_df.to_csv(
            f"{OUTPUT_DIR}/forecast_{crop.replace(' ','_').replace('/','_')}.csv",
            index=False
        )

        # Plot
        plot_results(sub, y_test, y_pred, dates_test, forecast_df, crop, metrics)

    # Summary comparison
    print(f"\n{'='*60}")
    print("  MODEL PERFORMANCE SUMMARY")
    print(f"{'='*60}")
    print(f"{'Crop':<35} {'R²':>6}  {'MAE':>8}  {'MAPE':>6}")
    print("-" * 60)
    for crop, m in results_summary.items():
        grade = "🟢" if m['r2'] > 0.8 else ("🟡" if m['r2'] > 0.6 else "🔴")
        print(f"{grade} {crop:<33} {m['r2']:>6.3f}  ₹{m['mae']:>6.0f}  {m['mape']:>5.1f}%")

    plot_model_comparison(results_summary)

    print(f"\n✅ All outputs saved to: {OUTPUT_DIR}/")
    print("✅ DONE!")