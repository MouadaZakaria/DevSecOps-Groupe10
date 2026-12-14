import ast
import hashlib
import ipaddress
import operator
import os
import sqlite3
import subprocess

from flask import Flask, jsonify, request

app = Flask(__name__)

# Secret loaded from the environment, never hardcoded
DB_PASSWORD = os.getenv("DB_PASSWORD")

# SQLite file used by /user (path can be overridden, e.g. in tests)
DB_PATH = os.getenv("USERS_DB", "users.db")


def init_db():
    """Create the users table if it does not exist, so /user never fails with a 500."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT NOT NULL)"
    )
    if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        conn.execute("INSERT INTO users (username) VALUES (?)", ("demo",))
    conn.commit()
    conn.close()


init_db()


@app.after_request
def add_security_headers(response):
    """Headers reported as missing by the OWASP ZAP baseline scan."""
    response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
    response.headers["Permissions-Policy"] = "geolocation=(), camera=(), microphone=()"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Cache-Control"] = "no-store"
    return response


# Home page with static links: gives the ZAP spider real endpoints to crawl
@app.route("/")
def index():
    return (
        "<!doctype html><title>DevSecOps Groupe 10</title><h1>API de demonstration</h1><ul>"
        '<li><a href="/hello?name=Zaki">/hello</a></li>'
        '<li><a href="/calc?expr=1%2B1">/calc</a></li>'
        '<li><a href="/ping?ip=127.0.0.1">/ping</a></li>'
        '<li><a href="/user?username=demo">/user</a></li>'
        "</ul>"
    )

# Only these operators are allowed in /calc
_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def safe_eval(node):
    """Evaluate a basic arithmetic expression without eval()."""
    if isinstance(node, ast.Expression):
        return safe_eval(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](safe_eval(node.left), safe_eval(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](safe_eval(node.operand))
    raise ValueError("unsupported expression")


# Parameterized query prevents SQL injection (CWE-89)
@app.route("/user")
def get_user():
    username = request.args.get("username", "")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    rows = cursor.fetchall()
    conn.close()
    return jsonify(rows)


# The input must be a valid IP address, so it can never be read as an option
@app.route("/ping")
def ping():
    ip = request.args.get("ip", "127.0.0.1")
    try:
        ip = str(ipaddress.ip_address(ip))
    except ValueError:
        return jsonify({"error": "invalid IP address"}), 400
    subprocess.run(["ping", "-c", "1", "-W", "2", ip], check=False, timeout=5)
    return jsonify({"status": "Ping executed"})


# jsonify avoids manual HTML concatenation (XSS safe)
@app.route("/hello")
def hello():
    name = request.args.get("name", "Guest")
    return jsonify({"message": f"Hello {name}"})


# Arithmetic like 1+1 works; anything else returns a clean 400 error
@app.route("/calc")
def calc():
    expr = request.args.get("expr", "1")
    if len(expr) > 100:
        return jsonify({"error": "expression too long"}), 400
    try:
        result = safe_eval(ast.parse(expr, mode="eval"))
    except (ValueError, SyntaxError, ZeroDivisionError):
        return jsonify({"error": "invalid expression"}), 400
    strong_hash = hashlib.sha256(b"sensitive_data").hexdigest()
    return jsonify({"result": result, "hash": strong_hash})


if __name__ == "__main__":
    app.run(debug=False)
