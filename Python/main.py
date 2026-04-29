# ─────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


DATA_PATH  = r"C:\agmarket\Python\rampurdata_yearwise"
OUTPUT_DIR = r"C:\agmarket\Python\rampur_outputs"

from load_clean1 import load_data
from insights_engine2   import generate_insights
from visualizations3    import plot_price_dashboard, plot_seasonal_strategy, plot_volatility_risk, print_recommendations, export_insights

if __name__ == "__main__":

    print("\n🌾 Loading Rampur AgMarket Data...")
    df = load_data(DATA_PATH)

    print("\n🧠 Generating Insights...")
    insights = generate_insights(df)

    print("\n📊 Creating Visualizations...")
    plot_price_dashboard(df, insights)
    plot_seasonal_strategy(df)
    plot_volatility_risk(df, insights)

    print("\n💡 Recommendations:")
    print_recommendations(insights)

    print("\n📁 Exporting Insight Tables...")
    export_insights(insights)

    print("\n✅ DONE! Check the rampur_outputs folder.")