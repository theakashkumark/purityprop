# PurityProp: Property Investment & Rental Yield Analyzer

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Flask](https://img.shields.io/badge/Flask-web%20app-black)
![SQLite](https://img.shields.io/badge/SQLite-local%20database-003B57)

A local web app that estimates the **gross and net rental yield** of a property from your own inputs. It shows
the formulas with your numbers plugged in, saves every analysis, charts the results, and produces a printable
investment summary (browser print or PDF).

> [!IMPORTANT]
> Every figure is an **estimate based on assumptions you enter**. Nothing here is a guaranteed return or
> profit, and the app contains no machine-learning model or price prediction. It is a standalone prototype
> and is not connected to any live service.


## Contents

[Features](#features) · [Tech stack](#tech-stack) · [Getting started](#getting-started) · [How the numbers work](#how-the-numbers-work) · [Architecture](#architecture) · [Testing](#testing) · [Limitations](#limitations) · [Roadmap](#roadmap) · [Credits](#credits-and-references)

## Features

- **Property form** with type, locality, purchase price, area, and purchase date or *planned* purchase date
- **Recurring expenses** you can add and remove freely (monthly or yearly), with **optional expenses** that
  an *Include* switch turns on and off
- **Gross yield** and **net yield**, each with its formula, the real numbers, and what is included
- **Charts:** a horizontal bar chart (gross vs net yield) and a donut chart of where the annual expenses go
- **Saved records** in SQLite: view, edit (updates the same row), download the PDF, or delete
- **Investment summary** as a print-ready page and a downloadable PDF
- **Validation** that reports every problem at once, next to the field that caused it

## Tech stack

| | |
|---|---|
| Language | Python 3.10+ |
| Web | Flask, Jinja2 templates, plain CSS and a little JavaScript |
| Database | SQLite (standard-library `sqlite3`, no ORM) |
| PDF | fpdf2 |
| Charts | Chart.js (loaded from a CDN) |

## Getting started

```bash
git clone https://github.com/theakashkumark/purityprop.git
cd purityprop

python -m venv .venv
.venv\Scripts\activate            # Windows
# source .venv/bin/activate       # macOS / Linux

pip install -r requirements.txt
python run.py
```

Open **http://127.0.0.1:5000**. The database file `data/purityprop.db` is created on first run (delete it to
start fresh). The charts need an internet connection because Chart.js loads from a CDN; everything else works offline.

**Try it:** click **Load demo data**, then **Calculate & save**. You should see **6.00% gross** and **4.80% net**.

## How the numbers work

**Calculation period: annual (12 months).** Monthly amounts are converted to annual amounts first.

| Quantity | Formula |
|---|---|
| Annual gross rental income | monthly rent × 12 |
| Annual expenses | sum of every **counted** expense (monthly × 12, yearly × 1) |
| Annual net rental income | annual gross income − annual expenses |
| **Gross rental yield** | annual gross income ÷ purchase price × 100 |
| **Net rental yield** | annual net income ÷ purchase price × 100 |

Gross uses the rent only; net also subtracts the expenses. A normal expense always counts, and an optional
expense counts only while its *Include* switch is on. Expenses larger than rent give a negative net yield.

**Worked example** (illustrative values, not real market data):

| | |
|---|---|
| Purchase price / monthly rent | ₹50,00,000 / ₹25,000 |
| Expenses | 30,000 + 12,000 + 6,000 + 12,000 = ₹60,000 a year |
| Gross | 25,000 × 12 = ₹3,00,000, so 3,00,000 ÷ 50,00,000 × 100 = **6.00%** |
| Net | 3,00,000 − 60,000 = ₹2,40,000, so 2,40,000 ÷ 50,00,000 × 100 = **4.80%** |

All money uses `Decimal`, so there is no floating-point error. Values keep full precision and are rounded
(half-up, two decimals) only for display.

## Architecture

MVC-style layers, with one rule: **models never import controllers or views**, so the calculation can be run and
checked without a web server.

| Layer | Files | Job |
|---|---|---|
| Model | `entities.py`, `calculations.py`, `database.py`, `validators.py` | data shapes, the maths, SQLite storage, validate |
| Controller | `routes.py`, `intake.py` | read the form, call the model, pick the page |
| View | `formatters.py`, `charts.py`, `contents.py`, `pdf.py`, templates, CSS | ₹ formatting, formula text, chart data, HTML, PDF |

```mermaid
flowchart LR
    A["Browser form"] --> B["routes.parse_form"]
    B --> C["intake + validators"]
    C --> D["calculations.calculate"]
    D --> E[("SQLite")]
    E --> F["Results page / PDF"]
```

A saved record is **recalculated from its stored inputs** each time it is opened, so the results page always
matches the current formulas.

<details>
<summary><b>Project structure</b></summary>

```
purityprop/
├── app/
│   ├── __init__.py              # create_app(): config, database setup, template filters
│   ├── models/
│   │   ├── entities.py          # Expense, PropertyInput, YieldResult
│   │   ├── calculations.py      # gross / net income and yield
│   │   └── database.py          # schema, save, update, get, list, delete
│   ├── controllers/
│   │   ├── routes.py            # pages and form handling
│   │   ├── intake.py            # raw form data -> validated PropertyInput
│   │   └── validators.py        # field checks, collects every error
│   └── views/
│       ├── formatters.py        # ₹ with Indian digit grouping, %, formula text
│       ├── charts.py            # chart data
│       ├── contents.py          # disclaimer and limitations wording
│       ├── pdf.py               # PDF summary
│       ├── templates/           # base, form, results, records
│       └── static/style.css
├── data/                        # purityprop.db is created here
├── tests/
│   ├── check_calculation.py     # hand-checked calculation examples           
│   └── check_db.py              # SQLite round-trip check
├── requirements.txt
└── run.py
```

</details>

<details>
<summary><b>Routes</b></summary>

| URL | Purpose |
|---|---|
| `GET /` | blank form (`/?demo=1` loads the sample data) |
| `POST /` | validate, calculate, then insert a new row, or update one when an `edit_id` is present |
| `GET /records` | table of saved records |
| `GET /analysis/<id>` | results, charts, formulas, assumptions |
| `GET /analysis/<id>/edit` | form pre-filled from the stored record |
| `GET /analysis/<id>/report.pdf` | PDF summary |
| `POST /analysis/<id>/delete` | delete a record and its expenses (POST only) |

</details>

## Limitations

- **Everything is an assumption.** Rent and expenses are your estimates, and the app does not check whether a rent
  is realistic. No external data is used.
- **Yield is on the purchase price only.** Stamp duty, registration, brokerage and renovation costs are not added.
- **No vacancy, rent growth or expense inflation.** It is a one-year snapshot at constant values.
- **No financing and no tax.** Loan interest, income tax on rent and capital gains are not modelled.
- The PDF uses a built-in font that cannot draw `₹`, so it prints `Rs.`, and it does not include the charts.
- Built for local desktop use: no user accounts, and the Flask development server is not for deployment.

<details>
<summary><b>What I learned building it</b></summary>

- **Float vs Decimal:** `0.1 + 0.2` is `0.30000000000000004` in float. All money uses `Decimal`, built from text.
- **SQLite foreign keys were silently off.** `ON DELETE CASCADE` did nothing until `PRAGMA foreign_keys = ON` ran on
  every connection. Turning the pragma off in a check made it fail, which showed the check works.
- **A key-name mismatch hid a bug.** The form sent `optional` while the model read `is_optional`, so the *Include*
  switch did nothing. A hand check (net yield should change to 5.04%) exposed it.
- **Session to database:** results first lived in the Flask session (one record, lost with the cookie). Moving to
  SQLite put the id in the URL, so pages survive a refresh and can be bookmarked.
- **`Decimal("NaN")` parses without error**, and `NaN < 0` is false, so it passes a "not negative" check.
  The validator rejects non-finite numbers explicitly.
</details> 
<br>AI assistance: I used Claude (Anthropic) for design discussions, explanations and code drafts, which I retyped, changed and tested myself.

## Author

Built by [Akash Kumar](https://github.com/theakashkumark).
