# Rental Property Calculator

![Run tests](https://github.com/hpardini33/rental-property-calculator/actions/workflows/python-app.yml/badge.svg)

A web app that tells you if a rental property is a good investment. You enter the price, rent, and expenses, and the app pulls the current 30 year mortgage rate from FRED, calculates the key underwriting metrics (NOI, cash flow, cap rate, cash on cash return, and DSCR), and gives a **Buy / Maybe / Pass** verdict. It also shows how monthly cash flow changes if interest rates or rents move.

I got the idea from my internship at a property management company, where we underwrote properties by hand in Excel.

## Features

- Pulls the latest 30 year fixed mortgage rate from FRED (series `MORTGAGE30US`), with a backup rate if FRED can't be reached
- Calculates monthly mortgage, NOI, monthly cash flow, cap rate, cash on cash return, and DSCR
- Buy / Maybe / Pass recommendation
- Sensitivity table showing cash flow at different interest rates and rents
- Input validation with friendly error messages

## Project Structure

```
app/
  calculator.py    # all the math: mortgage payment, metrics, verdict, sensitivity table
  fred.py          # downloads mortgage rates from FRED
  web.py           # Flask web app (routes)
  templates/       # HTML pages (form and results)
tests/             # pytest tests for the calculator, FRED module, and web app
.github/workflows/ # GitHub Actions workflow that runs the tests on every push
```

## Setup

### 1. Clone the repo

```sh
git clone https://github.com/hpardini33/rental-property-calculator.git
cd rental-property-calculator
```

### 2. Create and activate a virtual environment (Anaconda)

```sh
conda create -n rental-env python=3.11
conda activate rental-env
```

### 3. Install the packages

```sh
pip install -r requirements.txt
```

### 4. Set up environment variables

The app uses a `.env` file for its Flask secret key. This file is listed in `.gitignore` so it never gets committed.

Copy the example file:

```sh
cp .env.example .env
```

Then make a random secret key:

```sh
python -c "import secrets; print(secrets.token_hex(16))"
```

Open `.env` and replace `change-me` with that key:

```
SECRET_KEY="your-random-key-here"
```

No API key is needed for FRED. The app uses FRED's public CSV download link.

## Usage

### Run the web app

```sh
flask --app app.web run
```

Then open http://127.0.0.1:5000 in your browser. Enter a property's info and click **Analyze**.

Press `Ctrl+C` in the terminal to stop the app.

### Try the calculator from the command line

```sh
python -c "from app.calculator import analyze, verdict; r = analyze(350000, 2800, 6.5, 4200, 1500); print(round(r['monthly_cash_flow'], 2), verdict(r))"
```

## Testing

Run the tests with pytest:

```sh
python -m pytest
```

The tests don't need internet. The FRED download is replaced with fake data using pytest's `monkeypatch`, so the tests are fast and always give the same results.

Tests also run automatically on GitHub Actions every time code is pushed or a pull request is opened.

## How the Verdict Works

| Verdict | Rule |
|---|---|
| **BUY** | DSCR is at least 1.25 and cash on cash return is at least 8% |
| **MAYBE** | Cash flow is positive, but it doesn't meet both BUY rules |
| **PASS** | Cash flow is negative |

The app assumes 3% closing costs, a 30 year loan, 5% vacancy, and 21% of rent set aside for maintenance (8%), property management (8%), and big repairs (5%). These are simplified rules of thumb, not financial advice.

## Future Ideas

- Compare several properties side by side
- Email a summary of the results
- Multi-year projections with rent growth and appreciation
- Estimate market rent from an address using a rental listings API

## AI Use

This project was built with help from Claude (Anthropic), an AI coding assistant, which helped write the code, tests, and documentation. I reviewed, ran, and tested everything myself. Each Python file has a comment at the top citing this and summarizing what the file does.

## License

MIT, see [LICENSE](LICENSE).
