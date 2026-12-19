# ----------------------------------------------------------------------
# AI citation: This code was written with help from Claude (Anthropic),
# an AI coding assistant. I reviewed, ran, and tested it myself.
#
# What this file does:
# - Flask app with two pages: "/" shows the form with today's rate filled in,
#   and "/results" runs the analysis and shows the verdict
# - to_number() turns form text into numbers (handles commas and $ signs)
# - If an input is invalid, the user goes back to the form with error messages
#   and their other values kept
# - The Flask secret key is loaded from the .env file with python-dotenv
# ----------------------------------------------------------------------

# app/web.py
# The Flask web app. Run it with:  flask --app app.web run

import os

from dotenv import load_dotenv
from flask import Flask, render_template, request

from app.calculator import analyze, verdict, validate_inputs, sensitivity_table
from app.fred import get_current_rate

load_dotenv()


def to_number(value, default=0.0):
    """Turn a form value into a float. Blank or bad values become the default."""
    try:
        return float(str(value).replace(",", "").replace("$", ""))
    except ValueError:
        return default


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev")

    @app.route("/")
    def index():
        rate, rate_date = get_current_rate()
        return render_template("index.html", rate=rate, rate_date=rate_date, errors=[], form={})

    @app.route("/results", methods=["POST"])
    def results():
        form = request.form
        price = to_number(form.get("price"), -1)
        rent = to_number(form.get("rent"), -1)
        rate = to_number(form.get("rate"), -1)
        tax = to_number(form.get("tax"))
        insurance = to_number(form.get("insurance"))
        hoa = to_number(form.get("hoa"))
        down_pct = to_number(form.get("down_pct"), 25) / 100

        errors = validate_inputs(price, rent, rate, down_pct=down_pct)
        if errors:
            # send them back to the form with their values still filled in
            rate_now, rate_date = get_current_rate()
            return render_template("index.html", rate=rate_now, rate_date=rate_date, errors=errors, form=form)

        res = analyze(price, rent, rate, tax, insurance, hoa, down_pct=down_pct)
        table = sensitivity_table(price, rent, rate, tax, insurance, hoa)
        return render_template("results.html", res=res, verdict=verdict(res), table=table,
                               price=price, rent=rent, rate=rate)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
