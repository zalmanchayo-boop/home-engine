"""SQLite monthly valuation cache and homeowner engagement log.

Monthly emails do not call this. A dashboard load calls ``get_monthly_valuation``,
which reads the property + YYYY-MM row first and only then calls the provider.
"""
from __future__ import annotations

import json
import sqlite3
import time
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Any, Optional

_db_path: Optional[Path] = None

EVENT_LABELS = {
    "email_preview_click": "Email reveal clicked",
    "dashboard_open": "Dashboard opened",
    "scenario_change": "Scenario changed",
    "cta_click": "Advisor request",
    "value_feedback": "Value check",
    "tune_open": "Tune value opened",
    "expert_opinion": "Expert opinion requested",
    "tile_tap": "Purchasing tile opened",
    "carousel_swipe": "Cash-out idea viewed",
    "graph_scrub": "Value graph scrubbed",
    "calc_open": "Calculation opened",
    "refi_tap": "Refi card opened",
    "market_pulse": "ZIP market pulse opened",
}


@dataclass
class MonthlyValuation:
    property_key: str
    year_month: str
    address: str
    value: float
    value_low: float
    value_high: float
    source: str
    confidence: Optional[str]
    pulled_at: float
    cache_hit: bool


def init_db(path: str | Path) -> None:
    global _db_path
    _db_path = Path(path)
    _db_path.parent.mkdir(parents=True, exist_ok=True)
    con = _connect()
    try:
        con.executescript(
            """
            CREATE TABLE IF NOT EXISTS hw_valuations (
                property_key TEXT NOT NULL,
                year_month TEXT NOT NULL,
                address TEXT,
                value REAL NOT NULL,
                value_low REAL,
                value_high REAL,
                source TEXT,
                confidence TEXT,
                pulled_at REAL NOT NULL,
                PRIMARY KEY (property_key, year_month)
            );
            CREATE TABLE IF NOT EXISTS hw_pulls (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                property_key TEXT NOT NULL,
                year_month TEXT NOT NULL,
                source TEXT,
                ts REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS hw_engagement (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts REAL NOT NULL,
                token TEXT NOT NULL,
                property_key TEXT,
                event_type TEXT NOT NULL,
                intent TEXT,
                payload TEXT
            );
            CREATE INDEX IF NOT EXISTS idx_hw_engagement_ts ON hw_engagement(ts DESC);
            CREATE INDEX IF NOT EXISTS idx_hw_engagement_token ON hw_engagement(token);
            CREATE INDEX IF NOT EXISTS idx_hw_pulls_property ON hw_pulls(property_key);
            """
        )
        con.commit()
    finally:
        con.close()


def db_path() -> Path:
    if _db_path is None:
        raise RuntimeError("HomeWorth store is not initialized")
    return _db_path


def month_key(when: date | datetime | None = None) -> str:
    if when is None:
        when = date.today()
    if isinstance(when, datetime):
        when = when.date()
    return f"{when.year:04d}-{when.month:02d}"


def _connect() -> sqlite3.Connection:
    con = sqlite3.connect(str(db_path()), timeout=5, isolation_level=None, check_same_thread=False)
    con.row_factory = sqlite3.Row
    return con


def _row_to_valuation(row: sqlite3.Row, cache_hit: bool) -> MonthlyValuation:
    return MonthlyValuation(
        property_key=row["property_key"],
        year_month=row["year_month"],
        address=row["address"] or "",
        value=float(row["value"]),
        value_low=float(row["value_low"] or 0),
        value_high=float(row["value_high"] or 0),
        source=row["source"] or "",
        confidence=row["confidence"],
        pulled_at=float(row["pulled_at"]),
        cache_hit=cache_hit,
    )


def get_monthly_valuation(
    property_key: str,
    address: str,
    provider,
    *,
    when: date | datetime | None = None,
) -> Optional[MonthlyValuation]:
    """Return this month's value, calling ``provider.estimate_value`` only on a miss."""
    ym = month_key(when)
    con = _connect()
    try:
        con.execute("BEGIN IMMEDIATE")
        row = con.execute(
            "SELECT * FROM hw_valuations WHERE property_key = ? AND year_month = ?",
            (property_key, ym),
        ).fetchone()
        if row is not None:
            con.execute("COMMIT")
            return _row_to_valuation(row, True)

        estimate = provider.estimate_value(property_key=property_key, address=address)
        if estimate is None:
            con.execute("ROLLBACK")
            return None

        pulled_at = time.time()
        con.execute(
            """
            INSERT INTO hw_valuations (
                property_key, year_month, address, value, value_low, value_high,
                source, confidence, pulled_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                property_key,
                ym,
                estimate.address or address,
                float(estimate.value),
                float(estimate.value_low),
                float(estimate.value_high),
                estimate.source,
                estimate.confidence,
                pulled_at,
            ),
        )
        con.execute(
            "INSERT INTO hw_pulls (property_key, year_month, source, ts) VALUES (?, ?, ?, ?)",
            (property_key, ym, estimate.source, pulled_at),
        )
        con.execute("COMMIT")
        row = con.execute(
            "SELECT * FROM hw_valuations WHERE property_key = ? AND year_month = ?",
            (property_key, ym),
        ).fetchone()
        return _row_to_valuation(row, False)
    except Exception:
        try:
            con.execute("ROLLBACK")
        except sqlite3.Error:
            pass
        raise
    finally:
        con.close()


def cache_snapshot(property_keys: list[str], *, when: date | datetime | None = None) -> dict[str, dict[str, Any]]:
    """Read cache state without calling the provider."""
    ym = month_key(when)
    keys = list(property_keys)
    if not keys:
        return {}
    con = _connect()
    try:
        placeholders = ",".join("?" for _ in keys)
        cached_rows = con.execute(
            f"SELECT * FROM hw_valuations WHERE year_month = ? AND property_key IN ({placeholders})",
            (ym, *keys),
        ).fetchall()
        pull_rows = con.execute(
            f"SELECT property_key, COUNT(*) AS n FROM hw_pulls WHERE property_key IN ({placeholders}) GROUP BY property_key",
            tuple(keys),
        ).fetchall()
    finally:
        con.close()

    by_key = {row["property_key"]: row for row in cached_rows}
    pulls = {row["property_key"]: int(row["n"]) for row in pull_rows}
    out: dict[str, dict[str, Any]] = {}
    for key in keys:
        row = by_key.get(key)
        out[key] = {
            "property_key": key,
            "year_month": ym,
            "cached": row is not None,
            "pull_count": pulls.get(key, 0),
            "value": float(row["value"]) if row else None,
            "value_low": float(row["value_low"]) if row else None,
            "value_high": float(row["value_high"]) if row else None,
            "source": row["source"] if row else None,
            "pulled_at": float(row["pulled_at"]) if row else None,
        }
    return out


def log_engagement(
    *,
    token: str,
    property_key: str | None,
    event_type: str,
    intent: str | None = None,
    payload: Any = None,
) -> int:
    con = _connect()
    try:
        cur = con.execute(
            """
            INSERT INTO hw_engagement (ts, token, property_key, event_type, intent, payload)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                time.time(),
                token,
                property_key,
                event_type,
                intent,
                json.dumps(payload) if payload is not None else None,
            ),
        )
        con.commit()
        return int(cur.lastrowid)
    finally:
        con.close()


def list_engagement(limit: int = 30) -> list[dict[str, Any]]:
    con = _connect()
    try:
        rows = con.execute(
            """
            SELECT id, ts, token, property_key, event_type, intent, payload
            FROM hw_engagement
            ORDER BY id DESC
            LIMIT ?
            """,
            (max(1, min(int(limit), 200)),),
        ).fetchall()
    finally:
        con.close()
    events = []
    for row in rows:
        payload = None
        if row["payload"]:
            try:
                payload = json.loads(row["payload"])
            except json.JSONDecodeError:
                payload = row["payload"]
        events.append(
            {
                "id": row["id"],
                "ts": row["ts"],
                "token": row["token"],
                "property_key": row["property_key"],
                "event_type": row["event_type"],
                "label": EVENT_LABELS.get(row["event_type"], row["event_type"]),
                "intent": row["intent"],
                "payload": payload,
            }
        )
    return events


def reset_tables() -> None:
    """Test helper. Clears HomeWorth cache and engagement rows only."""
    con = _connect()
    try:
        con.execute("DELETE FROM hw_valuations")
        con.execute("DELETE FROM hw_pulls")
        con.execute("DELETE FROM hw_engagement")
        con.commit()
    finally:
        con.close()
