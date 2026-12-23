import requests
from flask import Flask, jsonify, render_template_string, request

from app.accounts import accounts

app = Flask(__name__)
app.register_blueprint(accounts)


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


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
