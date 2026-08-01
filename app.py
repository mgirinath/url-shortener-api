#!/usr/bin/env python3
"""
url-shortener-api - A minimal REST API for shortening URLs, built with Flask + SQLite.

Endpoints:
    POST /shorten        { "url": "https://example.com" }  -> { "code": "abc123", "short_url": "/abc123" }
    GET  /<code>          Redirects to the original URL
    GET  /stats/<code>    Returns click count and original URL
"""

import sqlite3
import string
import random
from pathlib import Path

from flask import Flask, jsonify, redirect, request

app = Flask(__name__)
DB_PATH = Path(__file__).parent / "urls.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS urls (
            code TEXT PRIMARY KEY,
            original_url TEXT NOT NULL,
            clicks INTEGER DEFAULT 0
        )
        """
    )
    conn.commit()
    conn.close()


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def generate_code(length=6):
    chars = string.ascii_letters + string.digits
    return "".join(random.choice(chars) for _ in range(length))


@app.route("/shorten", methods=["POST"])
def shorten():
    body = request.get_json(silent=True) or {}
    url = body.get("url")

    if not url or not (url.startswith("http://") or url.startswith("https://")):
        return jsonify({"error": "A valid 'url' field (starting with http:// or https://) is required"}), 400

    conn = get_db()
    code = generate_code()
    while conn.execute("SELECT 1 FROM urls WHERE code = ?", (code,)).fetchone():
        code = generate_code()

    conn.execute("INSERT INTO urls (code, original_url) VALUES (?, ?)", (code, url))
    conn.commit()
    conn.close()

    return jsonify({"code": code, "short_url": f"/{code}"}), 201


@app.route("/<code>")
def redirect_to_original(code):
    conn = get_db()
    row = conn.execute("SELECT * FROM urls WHERE code = ?", (code,)).fetchone()

    if row is None:
        conn.close()
        return jsonify({"error": "Short URL not found"}), 404

    conn.execute("UPDATE urls SET clicks = clicks + 1 WHERE code = ?", (code,))
    conn.commit()
    conn.close()

    return redirect(row["original_url"])


@app.route("/stats/<code>")
def stats(code):
    conn = get_db()
    row = conn.execute("SELECT * FROM urls WHERE code = ?", (code,)).fetchone()
    conn.close()

    if row is None:
        return jsonify({"error": "Short URL not found"}), 404

    return jsonify({"code": row["code"], "original_url": row["original_url"], "clicks": row["clicks"]})


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
