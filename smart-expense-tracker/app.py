from datetime import date
import sqlite3
from flask import Flask, flash, redirect, render_template_string, request, url_for

app = Flask(__name__)
app.secret_key = "change-this-for-deployment"
DB = "expenses.db"

def connect():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL CHECK(amount > 0),
            category TEXT NOT NULL,
            spent_on TEXT NOT NULL,
            description TEXT DEFAULT ''
        )""")

PAGE = """
<!doctype html><title>Smart Expense Tracker</title>
<h1>Smart Expense Tracker</h1>
<form method="post" action="/add">
  <input name="amount" type="number" step="0.01" min="0.01" placeholder="Amount" required>
  <input name="category" placeholder="Category" required>
  <input name="spent_on" type="date" value="{{ today }}" required>
  <input name="description" placeholder="Description">
  <button>Add expense</button>
</form>
{% for message in get_flashed_messages() %}<p>{{ message }}</p>{% endfor %}
<h2>Total: ₹{{ '%.2f'|format(total) }}</h2>
<h3>By category</h3><ul>{% for row in categories %}<li>{{ row.category }}: ₹{{ '%.2f'|format(row.total) }}</li>{% endfor %}</ul>
<h3>Recent expenses</h3><table border="1" cellpadding="6"><tr><th>Date</th><th>Category</th><th>Description</th><th>Amount</th></tr>
{% for e in expenses %}<tr><td>{{ e.spent_on }}</td><td>{{ e.category }}</td><td>{{ e.description }}</td><td>₹{{ '%.2f'|format(e.amount) }}</td></tr>{% endfor %}</table>
"""

@app.get("/")
def index():
    with connect() as db:
        expenses = db.execute("SELECT * FROM expenses ORDER BY spent_on DESC, id DESC").fetchall()
        categories = db.execute("SELECT category, SUM(amount) AS total FROM expenses GROUP BY category ORDER BY total DESC").fetchall()
        total = db.execute("SELECT COALESCE(SUM(amount), 0) FROM expenses").fetchone()[0]
    return render_template_string(PAGE, expenses=expenses, categories=categories, total=total, today=date.today().isoformat())

@app.post("/add")
def add():
    try:
        amount = float(request.form["amount"])
        category = request.form["category"].strip()[:40]
        spent_on = request.form["spent_on"]
        description = request.form.get("description", "").strip()[:200]
        date.fromisoformat(spent_on)
        if amount <= 0 or not category:
            raise ValueError
    except (ValueError, KeyError):
        flash("Enter a positive amount, category, and valid date.")
        return redirect(url_for("index"))
    with connect() as db:
        db.execute("INSERT INTO expenses(amount, category, spent_on, description) VALUES (?, ?, ?, ?)",
                   (amount, category, spent_on, description))
    flash("Expense saved.")
    return redirect(url_for("index"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
