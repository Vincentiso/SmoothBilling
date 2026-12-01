import json
import os
import uuid
from dotenv import load_dotenv
from flask import Flask, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "fallback-dev-key")

USERS_FILE = os.path.join("data", "users.json")
INVOICES_FILE = os.path.join("data", "invoices.json")


def load_json(filepath):
    if not os.path.exists(filepath):
        return []
    with open(filepath, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def save_json(filepath, data):
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


@app.route("/")
def index():
    if "user_email" in session:
        return redirect(url_for("dashboard"))
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or len(password) < 6:
            return render_template("register.html", error="Valid email and password (min 6 chars) required.")

        users = load_json(USERS_FILE)
        if any(u["email"] == email for u in users):
            return render_template("register.html", error="An account with that email already exists.")

        users.append({
            "email": email,
            "password_hash": generate_password_hash(password)
        })
        save_json(USERS_FILE, users)

        session["user_email"] = email
        return redirect(url_for("dashboard"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        users = load_json(USERS_FILE)
        user = next((u for u in users if u["email"] == email), None)

        if not user or not check_password_hash(user["password_hash"], password):
            return render_template("login.html", error="Invalid email or password.")

        session["user_email"] = email
        return redirect(url_for("dashboard"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/dashboard")
def dashboard():
    if "user_email" not in session:
        return redirect(url_for("login"))

    all_invoices = load_json(INVOICES_FILE)
    user_invoices = [inv for inv in all_invoices if inv["user_email"] == session["user_email"]]
    return render_template("dashboard.html", user_email=session["user_email"], invoices=user_invoices)


@app.route("/invoices", methods=["POST"])
def create_invoice():
    if "user_email" not in session:
        return redirect(url_for("login"))

    client_name = request.form.get("client_name", "").strip()
    descriptions = request.form.getlist("description[]")
    quantities = request.form.getlist("quantity[]")
    prices = request.form.getlist("price[]")

    # Helper to reload dashboard with an error message if input is invalid
    def render_error(msg):
        all_invoices = load_json(INVOICES_FILE)
        user_invoices = [inv for inv in all_invoices if inv["user_email"] == session["user_email"]]
        return render_template("dashboard.html", user_email=session["user_email"], invoices=user_invoices, error=msg)

    if not client_name:
        return render_error("Client name is required.")

    try:
        tax_rate = float(request.form.get("tax_rate", 0) or 0)
        if tax_rate < 0:
            return render_error("Tax rate cannot be negative.")
    except ValueError:
        return render_error("Tax rate must be a valid number.")

    items = []
    subtotal = 0.0
    for desc, qty, price in zip(descriptions, quantities, prices):
        try:
            q = float(qty or 0)
            p = float(price or 0)
        except ValueError:
            return render_error("Quantity and price must be valid numbers.")

        if desc.strip() and q > 0 and p >= 0:
            items.append({"description": desc.strip(), "quantity": q, "price": p})
            subtotal += q * p

    if not items:
        return render_error("Please add at least one valid line item.")

    tax_amount = subtotal * (tax_rate / 100.0)
    total = subtotal + tax_amount

    invoices = load_json(INVOICES_FILE)
    invoices.append({
        "id": str(uuid.uuid4())[:8],
        "user_email": session["user_email"],
        "client_name": client_name,
        "items": items,
        "subtotal": round(subtotal, 2),
        "tax_rate": tax_rate,
        "tax_amount": round(tax_amount, 2),
        "total": round(total, 2),
        "status": "Unpaid"
    })
    save_json(INVOICES_FILE, invoices)

    return redirect(url_for("dashboard"))


@app.route("/invoices/<invoice_id>/toggle", methods=["POST"])
def toggle_invoice_status(invoice_id):
    if "user_email" not in session:
        return redirect(url_for("login"))

    invoices = load_json(INVOICES_FILE)
    for inv in invoices:
        # Per-user authorization check: only the owner can update it
        if inv["id"] == invoice_id and inv["user_email"] == session["user_email"]:
            inv["status"] = "Paid" if inv["status"] == "Unpaid" else "Unpaid"
            break

    save_json(INVOICES_FILE, invoices)
    return redirect(url_for("dashboard"))


@app.route("/invoices/<invoice_id>/delete", methods=["POST"])
def delete_invoice(invoice_id):
    if "user_email" not in session:
        return redirect(url_for("login"))

    invoices = load_json(INVOICES_FILE)
    # Keep every invoice EXCEPT the one matching both the ID and the logged-in user
    updated_invoices = [
        inv for inv in invoices
        if not (inv["id"] == invoice_id and inv["user_email"] == session["user_email"])
    ]
    save_json(INVOICES_FILE, updated_invoices)
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    debug_mode = os.getenv("FLASK_DEBUG", "False").lower() == "true"
    app.run(debug=debug_mode)
