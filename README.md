# SmoothBilling

A lightweight invoicing and billing web application for Canadian freelancers and small businesses.

## Author
* Vincent Nguyen (Solo Project)

## Tech Stack
* **Front End:** Semantic HTML5, Responsive CSS, Vanilla JavaScript
* **Back End:** Python (Flask)
* **Storage:** Local JSON files (`users.json`, `invoices.json`)

## Features
* **User Authentication:** Secure registration, login, and session-based per-user access control.
* **Canadian Provincial Tax Selector:** Built-in dropdown for all 13 Canadian provinces and territories with automatic tax rates (GST, HST, QST, PST/RST) and a compact display mode.
* **Live Invoice Calculator:** Real-time subtotal, tax, and grand total updates as line items are added or edited.
* **Invoice Management:** Create invoices with multiple line items, toggle Paid/Unpaid status, delete invoices, and print clean invoice layouts.

## Setup & Run
1. Clone the repository and open the project folder.
2. Create a virtual environment:
   `python -m venv venv`
3. Activate the virtual environment:
   * **Windows (PowerShell):** `.\venv\Scripts\Activate.ps1`
   * **macOS / Linux:** `source venv/bin/activate`
4. Install dependencies:
   `pip install -r requirements.txt`
5. Create a `.env` file in the project root with:
   `SECRET_KEY=your_secret_key`
   `FLASK_DEBUG=False`
6. Run the application:
   `python app.py`
7. Open `http://127.0.0.1:5000` in your browser.