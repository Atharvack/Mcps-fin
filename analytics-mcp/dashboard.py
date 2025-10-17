"""Dashboard server for displaying price alerts."""

import sqlite3
import json
from flask import Flask, render_template, jsonify
from pathlib import Path

app = Flask(__name__)
import os

# ... imports ...

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "analytics.db")


def get_db_connection():
    """Get database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/")
def index():
    """Serve dashboard HTML."""
    return render_template("dashboard.html")


@app.route("/api/alerts")
def get_alerts():
    """Get all alerts from database."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Fetch alerts ordered by status (triggered first) then by time
        cursor.execute("""
            SELECT id, symbol, condition, threshold, note, status,
                   created_at, triggered_at, triggered_price
            FROM price_alerts
            ORDER BY
                CASE WHEN status = 'triggered' THEN 0
                     WHEN status = 'active' THEN 1
                     ELSE 2 END,
                created_at DESC
        """)

        rows = cursor.fetchall()
        conn.close()

        alerts = []
        for row in rows:
            alerts.append({
                "id": row["id"],
                "symbol": row["symbol"],
                "condition": row["condition"],
                "threshold": row["threshold"],
                "note": row["note"],
                "status": row["status"],
                "created_at": row["created_at"],
                "triggered_at": row["triggered_at"],
                "triggered_price": row["triggered_price"]
            })

        return jsonify({
            "total": len(alerts),
            "triggered": sum(1 for a in alerts if a["status"] == "triggered"),
            "active": sum(1 for a in alerts if a["status"] == "active"),
            "alerts": alerts
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/alerts/triggered")
def get_triggered_alerts():
    """Get only triggered alerts."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, symbol, condition, threshold, triggered_price, triggered_at
            FROM price_alerts
            WHERE status = 'triggered'
            ORDER BY triggered_at DESC
        """)

        rows = cursor.fetchall()
        conn.close()

        alerts = [dict(row) for row in rows]
        return jsonify({"count": len(alerts), "alerts": alerts})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/stats")
def get_stats():
    """Get alert statistics."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) as total FROM price_alerts")
        total = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) as count FROM price_alerts WHERE status = 'active'")
        active = cursor.fetchone()["count"]

        cursor.execute("SELECT COUNT(*) as count FROM price_alerts WHERE status = 'triggered'")
        triggered = cursor.fetchone()["count"]

        conn.close()

        return jsonify({
            "total_alerts": total,
            "active_alerts": active,
            "triggered_alerts": triggered
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    print("📊 Dashboard starting at http://localhost:5000")
    app.run(debug=True, port=5000)
