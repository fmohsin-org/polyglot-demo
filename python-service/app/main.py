import hmac
import os

import requests
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)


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


def _presented_bearer_token():
    scheme, separator, token = request.headers.get("Authorization", "").partition(" ")
    if separator != " " or scheme.lower() != "bearer":
        return None
    token = token.strip()
    return token or None


def _configured_credentials():
    prefix = "ORDER_AUTH_"
    credentials = {}
    for key, value in os.environ.items():
        if not key.startswith(prefix):
            continue
        user = key[len(prefix):].strip().lower()
        token = value.strip()
        if user and token:
            credentials[user] = token
    return credentials


def _credential_matches(presented, expected):
    presented_bytes = presented.encode("utf-8")
    expected_bytes = expected.encode("utf-8")
    if len(presented_bytes) != len(expected_bytes):
        return False
    return hmac.compare_digest(presented_bytes, expected_bytes)


def authenticated_user():
    presented = _presented_bearer_token()
    if presented is None:
        return None
    for user, expected in _configured_credentials().items():
        if _credential_matches(presented, expected):
            return user
    return None


def _order_for_user(user, order_id):
    order = ORDERS.get(order_id)
    if order is None or order.get("owner") != user:
        return None
    return order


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
    if _order_for_user(user, order_id) is None:
        return jsonify(error="not found"), 404
    return jsonify(ORDERS[order_id])


@app.route("/api/orders/<order_id>", methods=["PATCH"])
def update_order(order_id):
    user = authenticated_user()
    if user is None:
        return jsonify(error="authentication required"), 401
    order = _order_for_user(user, order_id)
    if order is None:
        return jsonify(error="not found"), 404
    body = request.get_json(silent=True) or {}
    if "item" in body:
        order["item"] = body["item"]
    if "total" in body:
        order["total"] = body["total"]
    return jsonify(order)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
