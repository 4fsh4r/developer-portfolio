# Smart Expense Tracker

A small Flask application to record expenses and review spending by category.

## Run
```bash
cd smart-expense-tracker
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000. SQLite database is created automatically.

## Features
- Add expenses with amount, category, date, and description.
- View recent entries and total spending by category.
- Server-side validation and parameterized SQL.
