# ----------------------------------------------------------------------
# AI citation: This code was written with help from Claude (Anthropic),
# an AI coding assistant. I reviewed, ran, and tested it myself.
#
# What this file does:
# - Uses pytest's monkeypatch to replace requests.get with fake responses, so
#   the tests don't need internet and always give the same result
# - Checks that the data gets cleaned and that the backup rate is used when
#   FRED is down, blocks the request (403), or takes too long
# ----------------------------------------------------------------------

# These tests don't actually call FRED. We replace requests.get with fake
# versions (using pytest's monkeypatch) so the tests are fast and don't need internet.

import pytest
import requests
from app import fred

FAKE_CSV = """observation_date,MORTGAGE30US
2026-11-26,6.20
2026-12-03,.
2026-12-10,6.15
"""  # FRED uses "." for missing values


class FakeResponse:
    def __init__(self, text, status=200):
        self.text = text
        self.status = status

    def raise_for_status(self):
        if self.status != 200:
            raise requests.HTTPError(f"{self.status} error")


def fake_get(url, headers=None, timeout=None):
    assert timeout == fred.TIMEOUT  # make sure we always set a time limit
    return FakeResponse(FAKE_CSV)


def no_internet(url, headers=None, timeout=None):
    raise requests.ConnectionError("no internet")


def too_slow(url, headers=None, timeout=None):
    raise requests.Timeout("FRED took too long")


def blocked(url, headers=None, timeout=None):
    return FakeResponse("Forbidden", status=403)


def test_fetch_rates_cleans_data(monkeypatch):
    monkeypatch.setattr(fred.requests, "get", fake_get)
    rates = fred.fetch_rates()
    assert list(rates.columns) == ["date", "rate"]
    assert len(rates) == 2  # the "." row got dropped


def test_get_current_rate(monkeypatch):
    monkeypatch.setattr(fred.requests, "get", fake_get)
    rate, date = fred.get_current_rate()
    assert rate == 6.15
    assert date == "December 10, 2026"


def test_get_current_rate_backup(monkeypatch):
    # every way FRED can fail should give the backup rate instead of crashing
    for failure in [no_internet, too_slow, blocked]:
        monkeypatch.setattr(fred.requests, "get", failure)
        rate, date = fred.get_current_rate()
        assert rate == fred.BACKUP_RATE
        assert date is None
