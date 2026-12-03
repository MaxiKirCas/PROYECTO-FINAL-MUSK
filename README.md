# Customer & Sales Analysis — Escuela MUSK final project

[![CI](https://github.com/MaxiKirCas/PROYECTO-FINAL-MUSK/actions/workflows/ci.yml/badge.svg)](https://github.com/MaxiKirCas/PROYECTO-FINAL-MUSK/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.12-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-0A9EDC?logo=pytest&logoColor=white)

Command-line tool that reads a customer list (JSON) and a sales ledger (CSV), checks that both files agree with each other, computes **10 business metrics** and writes them to a single JSON report.

Final project of the Python Developer programme at Escuela MUSK. The brief asked for object-oriented and functional programming, pandas, automated tests and continuous integration in one small, readable codebase.

## What it looks like

```text
$ python src/analyze.py
Informe guardado en .../final_report.json
Clientes: 3 | Ventas: 7 | Ingresos totales: 3039.44
Cliente con más ventas en Electronics: Alice (2 ventas)
Clientes con gasto superior a 500.00: 2 (Alice, Bob)
```

An excerpt of the generated [`final_report.json`](final_report.json):

```json
{
    "summary": { "total_clients": 3, "total_sales": 7, "total_revenue": 3039.44 },
    "sales_by_category": { "Electronics": 2699.47, "Accessories": 339.97 },
    "high_spending_clients": ["Alice", "Bob"],
    "monthly_sales": { "2023-07": 3039.44 }
}
```

## Tech stack

| Area | Tools |
| --- | --- |
| Language | Python 3.10+ (type hints, dataclasses) |
| Data | pandas (joins, group-by, monthly periods), `csv` and `json` from the standard library |
| Quality | pytest, GitHub Actions on Python 3.10 and 3.12 |
| Interface | `argparse` command-line options |

## Run it locally (under 2 minutes)

You only need Python 3.10 or newer.

```bash
git clone https://github.com/MaxiKirCas/PROYECTO-FINAL-MUSK.git
cd PROYECTO-FINAL-MUSK
python -m venv .venv
# Windows: .venv\Scripts\activate    ·    macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt

python src/analyze.py      # writes final_report.json
python -m pytest -q        # runs the test suite
```

No environment variables, database or network access are needed: the sample data lives in [`data/`](data).

### Options

| Option | Default | Purpose |
| --- | --- | --- |
| `--clients` | `data/clients.json` | customer file |
| `--sales` | `data/sales.csv` | sales file |
| `--output` | `final_report.json` | where the report is written |
| `--threshold` | `500` | spending limit for metric 9 |
| `--category` | `Electronics` | category for metric 8 |

Example: `python src/analyze.py --threshold 1000 --category Accessories --output build/report.json`

## The 10 metrics

| # | Metric | How |
| --- | --- | --- |
| 1 | Total customers | collection size |
| 2 | Total sales | collection size |
| 3 | Total spent per customer | domain methods |
| 4 | Number of sales per customer | domain methods |
| 5 | Average sale per customer | domain methods |
| 6 | Top-spending customer in each country | loop over countries |
| 7 | Revenue per category | pandas `groupby` |
| 8 | Customer with most sales in a category | pure functions + `Counter` |
| 9 | Customers above a spending threshold | conditional filter |
| 10 | Revenue per month | pandas monthly periods |

## Project structure

```text
src/
├── client.py             # Client: immutable domain model with validation
├── sale.py               # Sale: immutable domain model with validation
├── client_collection.py  # loads clients.json, lookups by id and country
├── sales_collection.py   # loads sales.csv, per-customer and per-category queries
├── functional_utils.py   # pure functions: filter, count, sum, round
└── analyze.py            # the 10 metrics, report building and the CLI
tests/                    # pytest: models, collections and an end-to-end check of the 10 metrics
data/                     # sample input: clients.json and sales.csv
docs/                     # full project write-up (Spanish, .docx)
.github/workflows/ci.yml  # tests + report check on every push
```

Models, data access, pure helpers and the entry point live in separate modules, so each piece can be tested on its own and the CLI stays thin.

## Design decisions

- **Immutable models (`@dataclass(frozen=True)`).** A client or a sale cannot change after it is loaded, so no metric can corrupt the data another metric reads. Validation runs in `__post_init__`: an empty name or a bad date fails at load time, not halfway through a calculation.
- **Fail loudly on inconsistent data.** Sales and customers are joined with `pandas.merge(validate="many_to_one", indicator=True)`. A sale whose customer does not exist raises `DataIntegrityError` with the offending `sale_id`s instead of silently dropping revenue. Duplicate `sale_id`s are rejected too.
- **Pure functions for the functional part.** `functional_utils.py` never mutates its inputs; it returns new lists and values, which makes it trivial to test.
- **pandas only where it pays off.** Group-by and monthly periods are clearer in pandas; simple lookups stay in plain Python objects so the domain logic is readable without pandas knowledge.
- **Deterministic output.** Ties are broken by `client_id`, so the same input always produces exactly the same report, which CI relies on.
- **Useful exit codes.** Bad input prints a clear error and returns exit code 1, so the tool can run inside other scripts.

## Tests and continuous integration

Every push runs [GitHub Actions](.github/workflows/ci.yml) on Python 3.10 and 3.12:

1. installs the dependencies from `requirements.txt`,
2. runs the pytest suite, including an end-to-end test that checks all 10 metrics against hand-computed values,
3. regenerates the report from the raw data and fails if the committed `final_report.json` is out of date.

## Author

**Maximilian Kirschberg Castillo** · Backend & AI Engineer · Málaga, Spain
[GitHub](https://github.com/MaxiKirCas) · [LinkedIn](https://www.linkedin.com/in/maximilian-kirschberg-castillo/) · [Portfolio](https://team.kramaru.es/en/maxi/)
