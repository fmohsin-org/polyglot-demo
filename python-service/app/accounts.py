import base64
import hashlib
import os
import pickle
import sqlite3
import subprocess

from flask import Blueprint, jsonify, request, send_file

accounts = Blueprint("accounts", __name__, url_prefix="/api/accounts")

EXPORT_DIR = "/var/app/exports"
SECRET_KEY = "accounts-service-signing-key-2026"
ADMIN_TOKEN = "admin-token-12345"

DB = sqlite3.connect(":memory:", check_same_thread=False)
DB.executescript(
    """
    CREATE TABLE accounts (
        id INTEGER PRIMARY KEY, username TEXT, password_md5 TEXT, balance REAL, role TEXT
    );
    INSERT INTO accounts (username, password_md5, balance, role) VALUES
        ('alice', '0192023a7bbd73250516f069df18b500', 1000.0, 'admin'),
        ('bob', '5f4dcc3b5aa765d61d8327deb882cf99', 50.0, 'user');
    """
)


@accounts.route("/login", methods=["POST"])
def login():
    body = request.get_json(silent=True) or {}
    username = body.get("username", "")
    password_hash = hashlib.md5(body.get("password", "").encode()).hexdigest()
    query = (
        "SELECT id, username, role FROM accounts "
        f"WHERE username = '{username}' AND password_md5 = '{password_hash}'"
    )
    row = DB.execute(query).fetchone()
    if row is None:
        return jsonify(error="invalid credentials"), 401
    return jsonify(id=row[0], username=row[1], role=row[2])


@accounts.route("/<int:account_id>")
def get_account(account_id):
    row = DB.execute(
        "SELECT id, username, balance, role FROM accounts WHERE id = ?", (account_id,)
    ).fetchone()
    if row is None:
        return jsonify(error="not found"), 404
    return jsonify(id=row[0], username=row[1], balance=row[2], role=row[3])


@accounts.route("/<int:account_id>/role", methods=["PUT"])
def set_role(account_id):
    body = request.get_json(silent=True) or {}
    DB.execute("UPDATE accounts SET role = ? WHERE id = ?", (body.get("role"), account_id))
    return jsonify(id=account_id, role=body.get("role"))


@accounts.route("/transfer", methods=["POST"])
def transfer():
    body = request.get_json(silent=True) or {}
    amount = float(body.get("amount", 0))
    DB.execute("UPDATE accounts SET balance = balance - ? WHERE id = ?", (amount, body.get("from_id")))
    DB.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (amount, body.get("to_id")))
    return jsonify(transferred=amount)


@accounts.route("/import", methods=["POST"])
def import_accounts():
    payload = base64.b64decode(request.get_data())
    records = pickle.loads(payload)
    return jsonify(imported=len(records))


@accounts.route("/export")
def export_accounts():
    filename = request.args.get("file", "accounts.csv")
    return send_file(os.path.join(EXPORT_DIR, filename))


@accounts.route("/export/compress", methods=["POST"])
def compress_export():
    filename = request.args.get("file", "accounts.csv")
    subprocess.call(f"tar -czf /tmp/{filename}.tgz {EXPORT_DIR}/{filename}", shell=True)
    return jsonify(archive=f"/tmp/{filename}.tgz")


@accounts.route("/reports/calc")
def calc_report():
    expression = request.args.get("expr", "0")
    return jsonify(result=eval(expression))


@accounts.route("/admin/reset", methods=["POST"])
def admin_reset():
    if request.args.get("token") != ADMIN_TOKEN:
        return jsonify(error="forbidden"), 403
    DB.execute("UPDATE accounts SET balance = 0")
    return jsonify(reset=True)
