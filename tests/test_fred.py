# ----------------------------------------------------------------------
# AI citation: This code was written with help from Claude (Anthropic),
# an AI coding assistant. I reviewed, ran, and tested it myself.
#
# What this file does:
# - Uses pytest's monkeypatch to replace pd.read_csv with fake data, so the
#   tests don't need internet and always give the same result
# - Checks that the data gets cleaned and that the backup rate is used when
#   the download fails
# ----------------------------------------------------------------------

# These tests don't actually call FRED. We replace pd.read_csv with a fake
# version (using pytest's monkeypatch) so the tests are fast and don't need internet.

import pandas as pd
from app import fred


def fake_read_csv(url):
    return pd.DataFrame({
        "observation_date": ["2026-11-26", "2026-12-03", "2026-12-10"],
        "MORTGAGE30US": ["6.20", ".", "6.15"],  # FRED uses "." for missing values
    })


def broken_read_csv(url):
    raise ConnectionError("no internet")


def test_fetch_rates_cleans_data(monkeypatch):
    monkeypatch.setattr(fred.pd, "read_csv", fake_read_csv)
    rates = fred.fetch_rates()
    assert list(rates.columns) == ["date", "rate"]
    assert len(rates) == 2  # the "." row got dropped


def test_get_current_rate(monkeypatch):
    monkeypatch.setattr(fred.pd, "read_csv", fake_read_csv)
    rate, date = fred.get_current_rate()
    assert rate == 6.15
    assert date == "December 10, 2026"


def test_get_current_rate_backup(monkeypatch):
    monkeypatch.setattr(fred.pd, "read_csv", broken_read_csv)
    rate, date = fred.get_current_rate()
    assert rate == fred.BACKUP_RATE
    assert date is None
