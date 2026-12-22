import os
import sqlite3
import subprocess

import requests
from flask import Flask, jsonify, render_template_string, request, send_file

app = Flask(__name__)

REPORTS_DIR = os.path.join(os.path.dirname(__file__), "reports")

DB = sqlite3.connect(":memory:", check_same_thread=False)
DB.executescript(
    """
    CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, email TEXT, role TEXT);
    INSERT INTO users (username, email, role) VALUES
        ('alice', 'alice@example.com', 'admin'),
        ('bob', 'bob@example.com', 'user');
    """
)


@app.route("/greet")
def greet():
    name = request.args.get("name", "world")
    return render_template_string("<h1>Hello {{ name }}</h1>", name=name)


@app.route("/fetch")
def fetch():
    url = request.args.get("url", "https://example.com")
    resp = requests.get(url, timeout=5)
    return jsonify(status=resp.status_code, length=len(resp.content))


ORDERS = {
    "1001": {"id": "1001", "owner": "alice", "item": "widget", "total": 42.0},
    "1002": {"id": "1002", "owner": "bob", "item": "gadget", "total": 18.5},
}


def authenticated_user():
    user = request.headers.get("X-User-Id", "").strip()
    if not user:
        return None
    return user


@app.route("/api/orders")
def list_orders():
    user = authenticated_user()
    if user is None:
        return jsonify(error="authentication required"), 401
    return jsonify([order for order in ORDERS.values() if order["owner"] == user])


@app.route("/api/orders/<order_id>")
def get_order(order_id):
    user = authenticated_user()
    if user is None:
        return jsonify(error="authentication required"), 401
    order = ORDERS.get(order_id)
    if order is None:
        return jsonify(error="not found"), 404
    return jsonify(order)


@app.route("/api/orders/<order_id>", methods=["PATCH"])
def update_order(order_id):
    user = authenticated_user()
    if user is None:
        return jsonify(error="authentication required"), 401
    order = ORDERS.get(order_id)
    if order is None:
        return jsonify(error="not found"), 404
    body = request.get_json(silent=True) or {}
    if "item" in body:
        order["item"] = body["item"]
    if "total" in body:
        order["total"] = body["total"]
    return jsonify(order)


@app.route("/api/users/search")
def search_users():
    term = request.args.get("q", "")
    rows = DB.execute(
        f"SELECT id, username, email FROM users WHERE username LIKE '%{term}%'"
    ).fetchall()
    return jsonify([{"id": r[0], "username": r[1], "email": r[2]} for r in rows])


@app.route("/api/diagnostics/ping")
def ping():
    host = request.args.get("host", "127.0.0.1")
    out = subprocess.run(
        f"ping -c 1 {host}", shell=True, capture_output=True, text=True, timeout=10
    )
    return jsonify(stdout=out.stdout, stderr=out.stderr)


@app.route("/api/reports/download")
def download_report():
    name = request.args.get("file", "summary.txt")
    return send_file(os.path.join(REPORTS_DIR, name))


def is_admin():
    return request.headers.get("X-Role", "").lower() == "admin"


@app.route("/api/admin/users/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    if not is_admin():
        return jsonify(error="forbidden"), 403
    DB.execute("DELETE FROM users WHERE id = ?", (user_id,))
    return jsonify(deleted=user_id)


@app.route("/api/orders/<order_id>/checkout", methods=["POST"])
def checkout(order_id):
    user = authenticated_user()
    if user is None:
        return jsonify(error="authentication required"), 401
    order = ORDERS.get(order_id)
    if order is None or order["owner"] != user:
        return jsonify(error="not found"), 404
    body = request.get_json(silent=True) or {}
    amount = float(body.get("amount", order["total"]))
    discount = float(body.get("discount_percent", 0))
    charged = amount * (1 - discount / 100)
    order["status"] = "paid"
    return jsonify(order_id=order_id, charged=charged, status=order["status"])


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
