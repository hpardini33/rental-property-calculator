# ----------------------------------------------------------------------
# AI citation: This code was written with help from Claude (Anthropic),
# an AI coding assistant. I reviewed, ran, and tested it myself.
#
# What this file does:
# - Uses Flask's test client to load pages without running a server
# - Replaces the FRED rate with a fake one so no internet is needed
# - Checks the home page, the results page, and the error message for bad input
# ----------------------------------------------------------------------

# Tests for the Flask web app. get_current_rate is replaced with a fake
# so the tests don't call FRED.

from app import web


def fake_rate():
    return 6.5, "December 11, 2026"


def make_client(monkeypatch):
    monkeypatch.setattr(web, "get_current_rate", fake_rate)
    app = web.create_app()
    app.config["TESTING"] = True
    return app.test_client()


def test_home_page(monkeypatch):
    client = make_client(monkeypatch)
    response = client.get("/")
    assert response.status_code == 200
    assert b"Rental Property Calculator" in response.data
    assert b"December 11, 2026" in response.data


def test_results_page(monkeypatch):
    client = make_client(monkeypatch)
    response = client.post("/results", data={
        "price": "350000", "rent": "2800", "rate": "6.5", "down_pct": "25",
        "tax": "4200", "insurance": "1500", "hoa": "0",
    })
    assert response.status_code == 200
    assert b"PASS" in response.data
    assert b"What if rates or rent change?" in response.data


def test_results_bad_input(monkeypatch):
    client = make_client(monkeypatch)
    response = client.post("/results", data={"price": "-5", "rent": "2800", "rate": "6.5"})
    assert response.status_code == 200
    assert b"Purchase price must be more than $0." in response.data
