"""Database management for analytics server."""

import sqlite3
import logging
import os

logger = logging.getLogger(__name__)


def init_db(db_path: str) -> None:
    """Initialize database schema."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Enable WAL mode for better concurrency
    cursor.execute("PRAGMA journal_mode = WAL")
    cursor.execute("PRAGMA foreign_keys = ON")
    cursor.execute("PRAGMA synchronous = NORMAL")

    # Price alerts table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS price_alerts (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol          TEXT NOT NULL COLLATE NOCASE,
            condition       TEXT NOT NULL CHECK(condition IN (
                                'above','below','change_pct_above','change_pct_below'
                            )),
            threshold       REAL NOT NULL,
            note            TEXT DEFAULT '',
            status          TEXT NOT NULL DEFAULT 'active'
                                CHECK(status IN ('active','triggered','disabled')),
            created_at      TEXT NOT NULL DEFAULT (datetime('now')),
            triggered_at    TEXT,
            triggered_price REAL,
            last_checked_at TEXT
        )
    """
    )

    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_alerts_symbol ON price_alerts(symbol)"
    )
    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_alerts_status ON price_alerts(status)"
    )

    # Historical price snapshots table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS price_snapshots (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol      TEXT NOT NULL COLLATE NOCASE,
            date        TEXT NOT NULL,
            open        REAL,
            high        REAL,
            low         REAL,
            close       REAL NOT NULL,
            volume      INTEGER,
            adj_close   REAL,
            source      TEXT DEFAULT 'yfinance',
            fetched_at  TEXT NOT NULL DEFAULT (datetime('now')),
            UNIQUE(symbol, date)
        )
    """
    )

    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_snapshots_symbol_date "
        "ON price_snapshots(symbol, date DESC)"
    )

    # Portfolio positions table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS portfolio_positions (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol          TEXT NOT NULL COLLATE NOCASE,
            shares          REAL NOT NULL CHECK(shares > 0),
            avg_cost        REAL NOT NULL CHECK(avg_cost > 0),
            notes           TEXT DEFAULT '',
            created_at      TEXT NOT NULL DEFAULT (datetime('now')),
            updated_at      TEXT NOT NULL DEFAULT (datetime('now')),
            UNIQUE(symbol)
        )
    """
    )

    # Portfolio snapshots table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS portfolio_snapshots (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            snapshot_date   TEXT NOT NULL,
            total_value     REAL NOT NULL,
            total_cost      REAL NOT NULL,
            total_pnl       REAL NOT NULL,
            total_pnl_pct   REAL NOT NULL,
            details_json    TEXT,
            created_at      TEXT NOT NULL DEFAULT (datetime('now')),
            UNIQUE(snapshot_date)
        )
    """
    )

    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_portfolio_snapshots_date "
        "ON portfolio_snapshots(snapshot_date DESC)"
    )

    # Watchlist table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS watchlist (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol      TEXT NOT NULL COLLATE NOCASE UNIQUE,
            label       TEXT DEFAULT '',
            added_at    TEXT NOT NULL DEFAULT (datetime('now'))
        )
    """
    )

    conn.commit()
    conn.close()
    logger.info(f"Database initialized at {db_path}")


def get_connection(db_path: str) -> sqlite3.Connection:
    """Get a database connection."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn
