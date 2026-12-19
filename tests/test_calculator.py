# ----------------------------------------------------------------------
# AI citation: This code was written with help from Claude (Anthropic),
# an AI coding assistant. I reviewed, ran, and tested it myself.
#
# What this file does:
# - Checks the mortgage formula against a known example ($100,000 at 6% for
#   30 years = $599.55 a month)
# - Checks input validation, the main metrics, all three verdicts, and the
#   size of the sensitivity table
# ----------------------------------------------------------------------

from app.calculator import mortgage_payment, validate_inputs, analyze, verdict, sensitivity_table


def test_mortgage_payment():
    # $100,000 at 6% for 30 years is a known example: about $599.55 a month
    assert round(mortgage_payment(100000, 6, 30), 2) == 599.55


def test_mortgage_payment_zero_rate():
    # with no interest you just split the loan evenly
    assert mortgage_payment(120000, 0, 10) == 1000


def test_validate_good_inputs():
    assert validate_inputs(350000, 2800, 6.5) == []


def test_validate_bad_inputs():
    errors = validate_inputs(-100, 0, 6.5)
    assert len(errors) == 2
    assert "Purchase price must be more than $0." in errors


def test_validate_bad_rate():
    assert validate_inputs(350000, 2800, 45) == ["Interest rate must be between 0% and 30%."]


def test_analyze_numbers():
    results = analyze(350000, 2800, 6.5, tax=4200, insurance=1500)
    assert results["cash_in"] == 98000
    assert results["loan"] == 262500
    assert round(results["noi"]) == 19164
    assert round(results["cap_rate"], 4) == 0.0548


def test_verdict_pass():
    results = analyze(350000, 2800, 6.5, tax=4200, insurance=1500)
    assert verdict(results) == "PASS"


def test_verdict_maybe():
    results = analyze(350000, 3000, 6.5, tax=4200, insurance=1500)
    assert verdict(results) == "MAYBE"


def test_verdict_buy():
    results = analyze(200000, 2300, 6.5, tax=2400, insurance=1500)
    assert verdict(results) == "BUY"


def test_sensitivity_table():
    table = sensitivity_table(350000, 2800, 6.5, tax=4200, insurance=1500)
    assert len(table) == 5                 # 5 interest rates
    assert len(table[0]["cash_flows"]) == 3  # 3 rent levels
    assert table[2]["rate"] == 6.5         # middle row is the current rate
