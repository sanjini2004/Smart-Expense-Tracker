import os
import sqlite3
from datetime import date
from flask import Flask, render_template, request, redirect, url_for, flash, g

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-this-secret")
DATABASE = os.environ.get("DATABASE_PATH", "expenses.db")
CATEGORIES = ["Food", "Travel", "Shopping", "Education", "Bills", "Health", "Other"]

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(_error):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def init_db():
    db = get_db()
    db.execute("""CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        amount REAL NOT NULL CHECK(amount > 0),
        category TEXT NOT NULL,
        expense_date TEXT NOT NULL,
        notes TEXT DEFAULT ''
    )""")
    db.commit()

@app.before_request
def prepare_database():
    init_db()

@app.route("/")
def index():
    db = get_db()
    month = date.today().strftime("%Y-%m")
    total = db.execute("SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE substr(expense_date, 1, 7) = ?", (month,)).fetchone()[0]
    count = db.execute("SELECT COUNT(*) FROM expenses").fetchone()[0]
    categories = db.execute("SELECT category, SUM(amount) AS total FROM expenses WHERE substr(expense_date, 1, 7) = ? GROUP BY category ORDER BY total DESC", (month,)).fetchall()
    expenses = db.execute("SELECT * FROM expenses ORDER BY expense_date DESC, id DESC LIMIT 8").fetchall()
    return render_template("index.html", total=total, count=count, categories=categories, expenses=expenses, month_label=date.today().strftime("%B %Y"))

@app.route("/expenses")
def expenses():
    rows = get_db().execute("SELECT * FROM expenses ORDER BY expense_date DESC, id DESC").fetchall()
    return render_template("expenses.html", expenses=rows)

@app.route("/add", methods=["POST"])
def add_expense():
    title = request.form.get("title", "").strip()
    amount_text = request.form.get("amount", "").strip()
    category = request.form.get("category", "")
    expense_date = request.form.get("expense_date", "")
    notes = request.form.get("notes", "").strip()
    try:
        amount = float(amount_text)
        if amount <= 0:
            raise ValueError
    except ValueError:
        flash("Enter an amount greater than zero.", "error")
        return redirect(url_for("index"))
    try:
        date.fromisoformat(expense_date)
    except ValueError:
        flash("Choose a valid expense date.", "error")
        return redirect(url_for("index"))
    if not title or len(title) > 80 or category not in CATEGORIES:
        flash("Please enter a valid title and category.", "error")
        return redirect(url_for("index"))
    db = get_db()
    db.execute("INSERT INTO expenses (title, amount, category, expense_date, notes) VALUES (?, ?, ?, ?, ?)", (title, amount, category, expense_date, notes[:250]))
    db.commit()
    flash("Expense added successfully.", "success")
    return redirect(url_for("index"))

@app.route("/delete/<int:expense_id>", methods=["POST"])
def delete_expense(expense_id):
    db = get_db()
    db.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    db.commit()
    flash("Expense deleted.", "success")
    return redirect(url_for("expenses"))

@app.context_processor
def inject_globals():
    return {"categories_list": CATEGORIES, "today": date.today().isoformat()}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
