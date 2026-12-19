import os
import sqlite3
from flask import Flask, request, jsonify

app = Flask(__name__)
DB_PATH = os.environ.get("DB_PATH", "app.db")

# intentional flaw 1 (demo): hardcoded fake secret
API_KEY = "5KYZdUEo39z3FPrtuX2QbbwGnNP5zTd7yyr2SC1j299sBCnWjss"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT)")
    conn.execute("DELETE FROM users")
    conn.execute("INSERT INTO users (name) VALUES ('alice')")
    conn.execute("INSERT INTO users (name) VALUES ('bob')")
    conn.commit()
    conn.close()


@app.get("/")
def index():
    return jsonify({"service": "flask-appsec-gate", "status": "ok"})


@app.get("/health")
def health():
    return jsonify({"ok": True})


@app.get("/user")
def get_user():
    name = request.args.get("name", "")
    conn = get_db()
    # intentional flaw 2 (demo): SQL injection
    query = f"SELECT id, name FROM users WHERE name = '{name}'"
    rows = conn.execute(query).fetchall()
    conn.close()
    return jsonify({"results": [dict(r) for r in rows]})


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
