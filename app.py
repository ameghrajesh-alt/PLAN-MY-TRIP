"""
app.py — Plan My Trip
Flask backend using Gemini AI + Unsplash for real trip planning.
"""

import json
import os
import sqlite3
import hashlib
import secrets

from flask import Flask, render_template, request, jsonify, session
from dotenv import load_dotenv

# Load .env for local development
load_dotenv(dotenv_path="dotenv")

from ai_service import get_trip_plan

# ──────────────────────────────────────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", secrets.token_hex(32))

DB_NAME = os.environ.get("DB_PATH", "travel.db")

# ──────────────────────────────────────────────────────────────────────────────
# Database
# ──────────────────────────────────────────────────────────────────────────────
def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn: 
        conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS trips (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                destination TEXT NOT NULL,
                trip_data TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        conn.commit()


init_db()


def hash_password(pw: str) -> str:
    return hashlib.sha256(pw.encode()).hexdigest()


# ──────────────────────────────────────────────────────────────────────────────
# Main page
# ──────────────────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')


# ──────────────────────────────────────────────────────────────────────────────
# Auth endpoints
# ──────────────────────────────────────────────────────────────────────────────
@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json(silent=True) or {}
    username = (data.get('username') or '').strip()
    password = data.get('password') or ''

    if not username or not password:
        return jsonify({"error": "Username and password are required"}), 400
    if len(username) < 3:
        return jsonify({"error": "Username must be at least 3 characters"}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400

    try:
        with get_db() as conn:
            conn.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, hash_password(password))
            )
            conn.commit()
        return jsonify({"message": "Registered successfully"}), 201
    except sqlite3.IntegrityError:
        return jsonify({"error": "Username already taken"}), 409


@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json(silent=True) or {}
    username = (data.get('username') or '').strip()
    password = data.get('password') or ''

    with get_db() as conn:
        row = conn.execute(
            "SELECT id FROM users WHERE username = ? AND password = ?",
            (username, hash_password(password))
        ).fetchone()

    if row:
        session['user_id'] = row['id']
        return jsonify({"message": "Login successful", "user_id": row['id']}), 200
    return jsonify({"error": "Invalid username or password"}), 401


@app.route('/api/logout', methods=['POST'])
def logout():
    session.pop('user_id', None)
    return jsonify({"message": "Logged out"}), 200


# ──────────────────────────────────────────────────────────────────────────────
# Trip history
# ──────────────────────────────────────────────────────────────────────────────
@app.route('/api/history', methods=['GET'])
def get_history():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({"error": "user_id required"}), 400

    with get_db() as conn:
        rows = conn.execute(
            "SELECT id, destination, trip_data, created_at FROM trips "
            "WHERE user_id = ? ORDER BY created_at DESC LIMIT 20",
            (user_id,)
        ).fetchall()

    history = []
    for row in rows:
        try:
            td = json.loads(row['trip_data'])
        except Exception:
            td = {}
        history.append({
            "id": row['id'],
            "destination": row['destination'],
            "trip_data": td,
            "date": row['created_at']
        })
    return jsonify(history)


@app.route('/api/history/<int:trip_id>', methods=['DELETE'])
def delete_trip(trip_id):
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({"error": "user_id required"}), 400
    with get_db() as conn:
        conn.execute(
            "DELETE FROM trips WHERE id = ? AND user_id = ?",
            (trip_id, user_id)
        )
        conn.commit()
    return jsonify({"message": "Trip deleted"}), 200


# ──────────────────────────────────────────────────────────────────────────────
# Trip generation — the core AI-powered endpoint
# ──────────────────────────────────────────────────────────────────────────────
@app.route('/api/generate_plan', methods=['POST'])
def generate_plan():
    data = request.get_json(silent=True) or {}
    destination = (data.get('destination') or '').strip()
    origin = (data.get('origin') or '').strip()
    
    # Robust integer parsing
    try:
        raw_days = data.get('days')
        days = int(raw_days) if raw_days is not None else 3
    except (ValueError, TypeError):
        days = 3
    
    days = max(1, min(14, days))
    budget = data.get('budget', 'moderate')
    user_id = data.get('user_id')
    if user_id is not None:
        try:
            user_id = int(user_id)
        except (ValueError, TypeError):
            pass

    if not destination:
        return jsonify({"error": "Destination is required"}), 400

    # Generate plan (AI → procedural fallback handled inside ai_service)
    try:
        print(f"[API] Generating plan from {origin} to {destination}")
        plan = get_trip_plan(destination, days, budget, origin)
        print(f"[API] Plan generated successfully")
    except Exception as e:
        print(f"[API] Generation Critical Error: {e}")
        return jsonify({"error": "Failed to generate plan", "details": str(e)}), 500

    # Persist to DB if user is logged in
    if user_id:
        try:
            with get_db() as conn:
                conn.execute(
                    "INSERT INTO trips (user_id, destination, trip_data) VALUES (?, ?, ?)",
                    (user_id, plan.get('name', destination), json.dumps(plan))
                )
                conn.commit()
        except Exception as e:
            print(f"[DB] Save failed: {e}")

    return jsonify(plan)


# ──────────────────────────────────────────────────────────────────────────────
# Health check (useful for Render / uptime monitors)
# ──────────────────────────────────────────────────────────────────────────────
@app.route('/api/health')
def health():
    return jsonify({"status": "ok", "version": "2.0.0"})


# ──────────────────────────────────────────────────────────────────────────────
# Entrypoint
# ──────────────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    debug = os.environ.get("FLASK_DEBUG", "true").lower() == "true"
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=debug, port=port, host="0.0.0.0")
