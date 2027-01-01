# Selenium + Python – SauceDemo E2E Automation

End-to-end test suite for [SauceDemo](https://www.saucedemo.com) using **Selenium 4**, **pytest**, and **pytest-html**.

## What's covered

| Test class | Scenarios |
|---|---|
| `TestLogin` | Valid login, locked-out user, wrong password, empty credentials |
| `TestAddToCart` | Cart badge increments, item appears in cart |
| `TestCheckout` | Full flow (login → add → cart → info → summary → complete), missing-info validation |

## Project structure

```
selenium+python/
├── conftest.py          # Shared fixtures (WebDriver setup)
├── pytest.ini           # pytest config & HTML report settings
├── requirements.txt
├── pages/               # Page Object Model classes
│   ├── login_page.py
│   ├── inventory_page.py
│   ├── cart_page.py
│   └── checkout_page.py
├── tests/
│   └── test_saucedemo.py
└── reports/             # Generated HTML report lands here
```

## Setup

```bash
# 1. Create and activate a virtual environment (recommended)
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt
```

> ChromeDriver is managed automatically by Selenium's built-in **selenium-manager** (Selenium ≥4.6) – no manual download needed.

## Running the tests

```bash
# Run all tests (headed, HTML report saved to reports/report.html)
pytest

# Run headless (useful for CI)
pytest --headless

# Run a single test class
pytest tests/test_saucedemo.py::TestCheckout -v
```

## HTML Report

After a test run, open `reports/report.html` in any browser to see a full
pass/fail breakdown with timestamps and captured error messages.

## CI / GitHub Actions

A workflow file is included at `.github/workflows/ci.yml`.  
It runs the full suite headlessly on every push and pull request.
