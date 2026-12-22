# FoodieHub — Python, HTML, CSS and MySQL

A student-friendly DBMS mini-project for online food ordering and delivery. It uses Flask (Python), HTML templates, CSS, and MySQL.

## Features
- Browse food items and search by food or restaurant
- Add items to a session-based cart and update quantities
- Place a sample Cash on Delivery order
- Save customer, order, order items, payment and delivery records in MySQL
- Look up an order by order number
- Team page

## Requirements
- Python 3.10+
- MySQL Server and a MySQL client (MySQL Workbench is optional)
- VS Code (optional)

## Setup

### 1. Create the database
1. Open MySQL Workbench or your MySQL command line.
2. Open `schema.sql`.
3. Run the whole script. It creates the `foodiehub` database, seven tables and sample restaurant/menu rows.

### 2. Set your MySQL password
Open `app.py`. In `DB_CONFIG`, replace the empty password (`""`) with your MySQL root password, or set environment variables:
- `DB_HOST` (default `localhost`)
- `DB_USER` (default `root`)
- `DB_PASSWORD` (your MySQL password)
- `DB_NAME` (default `foodiehub`)

Do not upload your real password to a public repository.

### 3. Install Python packages
Open a terminal in this project folder and run:

Windows:
```powershell
py -m venv .venv
.venv\\Scripts\\activate
py -m pip install -r requirements.txt
```
If `py` is not recognized, try `python` instead.

### 4. Run the website
```powershell
python app.py
```
Open `http://127.0.0.1:5000` in your browser.

## Important notes
- This is an educational prototype, not a production-ready service.
- Checkout creates a customer record for each order; a real system should support customer accounts and avoid duplicate customers.
- Payment is a simulated Cash on Delivery record; no real payments are processed.
- Tracking displays the database status; this project does not provide live GPS tracking.
- Before demoing, make sure MySQL Server is running and the database script has been executed.
