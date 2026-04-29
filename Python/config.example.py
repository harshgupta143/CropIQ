# ─────────────────────────────────────────────────────────────
#  config.example.py  — TEMPLATE ONLY, safe to commit
#
#  HOW TO USE:
#    1. Copy this file:  cp config.example.py config.py
#    2. Fill in your real values in config.py
#    3. config.py is in .gitignore — it will NEVER be pushed
# ─────────────────────────────────────────────────────────────

# PostgreSQL connection details
DB_HOST     = "localhost"
DB_PORT     = 5432
DB_NAME     = "your_database_name"       # e.g. "agmarket_rampur"
DB_USER     = "your_postgres_username"   # e.g. "postgres"
DB_PASSWORD = "your_password_here"

# Path to your raw CSV data file
DATA_PATH   = "DATA\rampurdata_yearwise"

# Output directory for charts and CSVs
OUTPUT_DIR  = "outputs"
