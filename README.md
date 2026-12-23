# SpendWise – Personal Expense Tracker

SpendWise is a local personal finance workspace for recording income and expenses, planning monthly category budgets, and exploring financial reports. The dashboard uses records stored in SQLite. An empty installation starts with no transactions and ten expense categories.

## Features

- Responsive dashboard with date filters, all-time net balance, period totals, monthly activity and category charts
- Add, edit and delete income and expenses
- Search, filter, sort and paginate transaction history
- Create, rename and delete categories, with deletion blocked while a category is used
- Monthly category budgets with 80% warnings and over-budget alerts
- Daily, weekly, monthly and yearly reports, category breakdowns and CSV export
- Workspace name and display currency settings, with INR as the default

## Scope

This version is a single-user local workspace. Registration, login, logout, password changes, per-user data isolation and CSRF protection are not implemented. Do not use it as a shared or publicly hosted service. Currency changes alter display units without converting existing amounts.

## Technology

Python, Flask, Jinja2, Flask-SQLAlchemy, SQLAlchemy, SQLite, HTML, CSS, JavaScript and a locally bundled Chart.js distribution. Interface icons use Lucide SVGs.

## Project layout

```text
SpendWise/
  app.py                 Application factory and startup
  config.py              Database configuration
  models.py              Database models
  requirements.txt       Python dependencies
  instance/              SQLite database created at startup
  routes/                Dashboard, transactions, categories, budgets,
                         reports and settings routes
  templates/             Jinja templates and shared components
  static/css/            Styles
  static/js/             Interface scripts and Chart.js
  static/images/         Image assets
  tests/                 Automated workflow tests
```

## Windows installation

Install Python 3.11 or later, then open PowerShell in the SpendWise folder.

```powershell
cd "C:\Users\pavan\OneDrive\Desktop\Personal Expense Tracker\SpendWise"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 in your browser. Press Ctrl+C to stop the server.

If virtual environment creation or activation fails, you can use the installed Python directly:

```powershell
python -m pip install -r requirements.txt
python app.py
```

## Database

The application creates `instance/spendwise.db` and seeds default categories on first startup. Records persist across restarts. Back up the database file while the application is stopped. This project uses SQLAlchemy table creation for initial setup and does not include schema migrations.

## Tests

From the SpendWise directory run:

```powershell
python -m pytest -q
```

Tests use temporary databases and leave the workspace database unchanged.

