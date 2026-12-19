# ----------------------------------------------------------------------
# AI citation: This code was written with help from Claude (Anthropic),
# an AI coding assistant. I reviewed, ran, and tested it myself.
#
# What this file does:
# - Downloads weekly 30 year mortgage rates from FRED as a CSV using pandas
#   (no API key needed)
# - Cleans the data: renames columns, converts dates, drops missing "." values
# - get_current_rate() returns the latest rate, or a 6.5% backup rate if the
#   download fails so the app still works
# ----------------------------------------------------------------------

# app/fred.py
# Gets 30 year mortgage rates from FRED (Federal Reserve Economic Data).
# The CSV link doesn't need an API key.

import pandas as pd

FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=MORTGAGE30US"
BACKUP_RATE = 6.5  # used if FRED can't be reached


def fetch_rates():
    """Download the weekly mortgage rate data. Returns a DataFrame with 'date' and 'rate' columns."""
    rates = pd.read_csv(FRED_URL)
    rates.columns = ["date", "rate"]
    rates["date"] = pd.to_datetime(rates["date"])
    rates["rate"] = pd.to_numeric(rates["rate"], errors="coerce")
    return rates.dropna()


def get_current_rate():
    """Return (rate, date) for the most recent week. Falls back to BACKUP_RATE if the download fails."""
    try:
        rates = fetch_rates()
        latest = rates.iloc[-1]
        return float(latest["rate"]), latest["date"].strftime("%B %d, %Y")
    except Exception:
        return BACKUP_RATE, None
