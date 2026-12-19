# ----------------------------------------------------------------------
# AI citation: This code was written with help from Claude (Anthropic),
# an AI coding assistant. I reviewed, ran, and tested it myself.
#
# What this file does:
# - mortgage_payment() uses the standard loan formula to get the monthly payment
# - validate_inputs() catches bad inputs (like a negative price) before any math runs
# - analyze() calculates NOI, cash flow, cap rate, cash on cash return, and DSCR
# - verdict() returns BUY (DSCR >= 1.25 and cash on cash >= 8%), MAYBE (positive
#   cash flow), or PASS (negative cash flow)
# - sensitivity_table() reruns analyze() at 5 interest rates and 3 rent levels
# ----------------------------------------------------------------------

# app/calculator.py
# All the rental property math: mortgage payment, metrics, and the buy/pass verdict.


def mortgage_payment(loan, rate, years):
    """Monthly payment on a fixed-rate loan. rate is in percent (6.5 means 6.5%)."""
    r = rate / 100 / 12
    n = years * 12
    if r == 0:
        return loan / n
    return loan * (r * (1 + r) ** n) / ((1 + r) ** n - 1)


def validate_inputs(price, rent, rate, down_pct=0.25, vacancy=0.05):
    """Check the user's inputs. Returns a list of error messages (empty list = all good)."""
    errors = []
    if price <= 0:
        errors.append("Purchase price must be more than $0.")
    if rent <= 0:
        errors.append("Monthly rent must be more than $0.")
    if rate < 0 or rate > 30:
        errors.append("Interest rate must be between 0% and 30%.")
    if down_pct < 0 or down_pct > 1:
        errors.append("Down payment must be between 0% and 100%.")
    if vacancy < 0 or vacancy >= 1:
        errors.append("Vacancy rate must be between 0% and 100%.")
    return errors


def analyze(price, rent, rate, tax, insurance, hoa=0,
            down_pct=0.25, closing_pct=0.03, years=30, vacancy=0.05,
            maintenance=0.08, management=0.08, capex=0.05):
    """Run the full analysis on one property and return the results as a dictionary.

    price, rent (monthly), tax (yearly), insurance (yearly), hoa (monthly) are in dollars.
    maintenance, management, and capex are a percent of rent (0.08 = 8%).
    """
    down = price * down_pct
    closing = price * closing_pct
    cash_in = down + closing
    loan = price - down

    monthly_mortgage = mortgage_payment(loan, rate, years)
    yearly_mortgage = monthly_mortgage * 12

    yearly_rent = rent * 12
    income = yearly_rent * (1 - vacancy)
    expenses = tax + insurance + hoa * 12 + yearly_rent * (maintenance + management + capex)

    noi = income - expenses
    cash_flow = noi - yearly_mortgage

    if yearly_mortgage > 0:
        dscr = noi / yearly_mortgage
    else:
        dscr = None  # no loan, so DSCR doesn't apply

    return {
        "cash_in": cash_in,
        "loan": loan,
        "monthly_mortgage": monthly_mortgage,
        "noi": noi,
        "cash_flow": cash_flow,
        "monthly_cash_flow": cash_flow / 12,
        "cap_rate": noi / price,
        "coc": cash_flow / cash_in,
        "dscr": dscr,
    }


def verdict(results):
    """BUY if DSCR >= 1.25 and cash on cash >= 8%, MAYBE if cash flow is positive, otherwise PASS."""
    dscr = results["dscr"]
    if (dscr is None or dscr >= 1.25) and results["coc"] >= 0.08:
        return "BUY"
    elif results["cash_flow"] > 0:
        return "MAYBE"
    else:
        return "PASS"


def sensitivity_table(price, rent, rate, tax, insurance, hoa=0):
    """Monthly cash flow at different interest rates (rows) and rents (columns).

    Returns a list of rows like: {"rate": 6.0, "cash_flows": [-184, 23, 230]}
    """
    rate_changes = [-1, -0.5, 0, 0.5, 1]
    rent_changes = [0.9, 1.0, 1.1]  # rent -10%, same, +10%

    rows = []
    for change in rate_changes:
        new_rate = rate + change
        cash_flows = []
        for multiplier in rent_changes:
            res = analyze(price, rent * multiplier, new_rate, tax, insurance, hoa)
            cash_flows.append(round(res["monthly_cash_flow"]))
        rows.append({"rate": round(new_rate, 2), "cash_flows": cash_flows})
    return rows
