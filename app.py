import os
from decimal import Decimal
from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key")

DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "localhost"),
    "user": os.environ.get("DB_USER", "root"),
    "password": os.environ.get("DB_PASSWORD", ""),
    "database": os.environ.get("DB_NAME", "foodiehub"),
}

def get_db():
    return mysql.connector.connect(**DB_CONFIG)

def query_all(sql, params=()):
    conn = get_db()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params)
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()

def query_one(sql, params=()):
    rows = query_all(sql, params)
    return rows[0] if rows else None

@app.route("/")
def index():
    term = request.args.get("q", "").strip()
    try:
        if term:
            foods = query_all("""
                SELECT f.food_item_id, f.name, f.description, f.price, f.image_url,
                       r.name AS restaurant_name
                FROM Food_Item f JOIN Restaurant r ON f.restaurant_id = r.restaurant_id
                WHERE f.is_available = 1 AND (f.name LIKE %s OR r.name LIKE %s)
                ORDER BY f.name
            """, (f"%{term}%", f"%{term}%"))
        else:
            foods = query_all("""
                SELECT f.food_item_id, f.name, f.description, f.price, f.image_url,
                       r.name AS restaurant_name
                FROM Food_Item f JOIN Restaurant r ON f.restaurant_id = r.restaurant_id
                WHERE f.is_available = 1 ORDER BY r.name, f.name
            """)
        return render_template("index.html", foods=foods, term=term)
    except Error as e:
        return render_template("setup_needed.html", error=str(e))

@app.post("/cart/add/<int:food_id>")
def add_to_cart(food_id):
    food = query_one("SELECT food_item_id, name, price FROM Food_Item WHERE food_item_id=%s AND is_available=1", (food_id,))
    if not food:
        flash("That item is currently unavailable.", "error")
        return redirect(url_for("index"))
    cart = session.get("cart", {})
    key = str(food_id)
    cart[key] = int(cart.get(key, 0)) + 1
    session["cart"] = cart
    flash(f'{food["name"]} added to your cart.', "success")
    return redirect(url_for("index"))

@app.route("/cart", methods=["GET", "POST"])
def cart():
    cart_data = session.get("cart", {})
    items, total = [], Decimal("0.00")
    if cart_data:
        ids = [int(k) for k in cart_data.keys()]
        placeholders = ",".join(["%s"] * len(ids))
        foods = query_all(
            f"SELECT food_item_id, name, price FROM Food_Item WHERE food_item_id IN ({placeholders})",
            tuple(ids)
        )
        for food in foods:
            qty = int(cart_data.get(str(food["food_item_id"]), 0))
            subtotal = Decimal(str(food["price"])) * qty
            total += subtotal
            items.append({"id": food["food_item_id"], "name": food["name"], "price": food["price"], "qty": qty, "subtotal": subtotal})
    if request.method == "POST":
        action = request.form.get("action")
        if action == "clear":
            session["cart"] = {}
            flash("Cart cleared.", "success")
            return redirect(url_for("cart"))
        if action == "update":
            updated = {}
            for item in items:
                try:
                    qty = max(0, min(20, int(request.form.get(f'qty_{item["id"]}', item["qty"]))))
                except ValueError:
                    qty = item["qty"]
                if qty:
                    updated[str(item["id"])] = qty
            session["cart"] = updated
            return redirect(url_for("cart"))
    return render_template("cart.html", items=items, total=total)

@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    cart_data = session.get("cart", {})
    if not cart_data:
        flash("Your cart is empty.", "error")
        return redirect(url_for("cart"))
    items = []
    total = Decimal("0.00")
    try:
        ids = [int(k) for k in cart_data]
        placeholders = ",".join(["%s"] * len(ids))
        foods = query_all(
            f"SELECT food_item_id, name, price FROM Food_Item WHERE food_item_id IN ({placeholders}) AND is_available=1",
            tuple(ids)
        )
        for food in foods:
            qty = int(cart_data.get(str(food["food_item_id"]), 0))
            subtotal = Decimal(str(food["price"])) * qty
            total += subtotal
            items.append({"id": food["food_item_id"], "name": food["name"], "price": food["price"], "qty": qty, "subtotal": subtotal})
    except Error as e:
        flash(f"Database error: {e}", "error")
        return redirect(url_for("cart"))

    if request.method == "POST":
        name = request.form.get("customer_name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()
        if not all([name, email, phone, address]):
            flash("Please fill in every field.", "error")
            return render_template("checkout.html", items=items, total=total)
        conn = None
        cur = None
        try:
            conn = get_db()
            cur = conn.cursor()
            cur.execute("INSERT INTO Customer (name, email, phone, address) VALUES (%s,%s,%s,%s)",
                        (name, email, phone, address))
            customer_id = cur.lastrowid
            cur.execute("INSERT INTO Orders (customer_id, order_date, total_amount, status, delivery_address) VALUES (%s,NOW(),%s,'Placed',%s)",
                        (customer_id, total, address))
            order_id = cur.lastrowid
            for item in items:
                cur.execute("INSERT INTO Order_Item (order_id, food_item_id, quantity, unit_price) VALUES (%s,%s,%s,%s)",
                            (order_id, item["id"], item["qty"], item["price"]))
            cur.execute("INSERT INTO Payment (order_id, amount, payment_method, payment_status, payment_date) VALUES (%s,%s,'Cash on Delivery','Pending',NULL)",
                        (order_id, total))
            cur.execute("INSERT INTO Delivery (order_id, delivery_status, delivery_address) VALUES (%s,'Preparing',%s)",
                        (order_id, address))
            conn.commit()
            session["cart"] = {}
            return render_template("success.html", order_id=order_id, total=total)
        except Error as e:
            if conn:
                conn.rollback()
            flash(f"Could not place order. Check the database setup. Details: {e}", "error")
        finally:
            if cur:
                cur.close()
            if conn:
                conn.close()
    return render_template("checkout.html", items=items, total=total)

@app.route("/track", methods=["GET", "POST"])
def track():
    order = None
    if request.method == "POST":
        try:
            order_id = int(request.form.get("order_id", "0"))
            order = query_one("""
                SELECT o.order_id, o.status AS order_status, o.order_date, o.total_amount,
                       d.delivery_status, d.delivery_person
                FROM Orders o LEFT JOIN Delivery d ON o.order_id=d.order_id
                WHERE o.order_id=%s
            """, (order_id,))
            if not order:
                flash("No order found with that number.", "error")
        except (ValueError, Error) as e:
            flash(f"Unable to search for order: {e}", "error")
    return render_template("track.html", order=order)

@app.route("/team")
def team():
    return render_template("team.html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
    