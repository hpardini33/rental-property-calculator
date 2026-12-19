# ----------------------------------------------------------------------
# AI citation: This code was written with help from Claude (Anthropic),
# an AI coding assistant. I reviewed, ran, and tested it myself.
#
# What this file does:
# - Downloads weekly 30 year mortgage rates from FRED as a CSV with requests
#   (no API key needed), then reads it with pandas
# - Sends a browser-style User-Agent header because FRED can block requests
#   that look like scripts, and gives up after 5 seconds so the page never hangs
# - Cleans the data: renames columns, converts dates, drops missing "." values
# - get_current_rate() returns the latest rate, or a 6.5% backup rate if the
#   download fails so the app still works
# ----------------------------------------------------------------------

# app/fred.py
# Gets 30 year mortgage rates from FRED (Federal Reserve Economic Data).
# The CSV link doesn't need an API key.

import io

import pandas as pd
import requests

FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=MORTGAGE30US"
BACKUP_RATE = 6.5  # used if FRED can't be reached
HEADERS = {"User-Agent": "Mozilla/5.0"}  # FRED sometimes blocks the default Python one
TIMEOUT = 5  # seconds to wait for FRED before using the backup rate


def download_csv():
    """Download the raw CSV text from FRED. Raises an error if it fails or takes too long."""
    response = requests.get(FRED_URL, headers=HEADERS, timeout=TIMEOUT)
    response.raise_for_status()  # turns a 403 or 500 into an error
    return response.text


def fetch_rates():
    """Download the weekly mortgage rate data. Returns a DataFrame with 'date' and 'rate' columns."""
    rates = pd.read_csv(io.StringIO(download_csv()))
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
