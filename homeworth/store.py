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
    "checkin": "Homeowner check-in",
    "homeowner_message": "Homeowner message",
    "pmi_pref": "PMI preference",
    "share_click": "Shared HomeWorth",
    "tune_reset": "Reset to estimate",
}

HIGH_INTENT_MAP = {
    "value_feedback": "tune_value",
    "tune_open": "tune_value",
    "expert_opinion": "expert_opinion_requested",
}

CTA_INTENT_MAP = {
    "ask_question": "ask_advisor",
    "call_advisor": "ask_advisor",
    "message_advisor": "ask_advisor",
    "expert_review": "expert_opinion_requested",
    "check_refi": "refi_tap",
    "ask_refi": "refi_tap",
    "explore_heloc": "cashout_tap",
    "ask_cashout": "cashout_tap",
    "drop_pmi": "ask_advisor",
    "ask_market": "ask_advisor",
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
            CREATE TABLE IF NOT EXISTS hw_comps (
                property_key TEXT NOT NULL,
                year_month TEXT NOT NULL,
                idx INTEGER NOT NULL,
                address TEXT,
                city TEXT,
                neighborhood TEXT,
                sold_price REAL,
                sold_date TEXT,
                beds REAL,
                baths REAL,
                sqft REAL,
                distance_miles REAL,
                photo_url TEXT,
                listing_url TEXT,
                source TEXT,
                lat REAL,
                lon REAL,
                PRIMARY KEY (property_key, year_month, idx)
            );
            CREATE TABLE IF NOT EXISTS api_usage_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts REAL NOT NULL,
                year_month TEXT NOT NULL,
                provider TEXT NOT NULL,
                endpoint TEXT,
                property_key TEXT,
                address TEXT,
                status TEXT,
                http_status INTEGER,
                detail TEXT
            );
            CREATE TABLE IF NOT EXISTS hw_homeowners (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                token TEXT NOT NULL UNIQUE,
                property_key TEXT NOT NULL UNIQUE,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                email TEXT NOT NULL,
                address TEXT NOT NULL,
                city TEXT NOT NULL,
                state TEXT NOT NULL,
                zip TEXT NOT NULL,
                neighborhood TEXT,
                beds REAL,
                baths REAL,
                sqft INTEGER,
                purchase_price REAL,
                purchase_date TEXT,
                loan_amount REAL,
                mortgage_balance REAL,
                rate REAL,
                term_years INTEGER,
                first_payment TEXT,
                credit TEXT,
                scenario TEXT,
                scenario_title TEXT,
                dashboard_lead TEXT,
                lat REAL,
                lon REAL,
                bigin_contact_id TEXT,
                active INTEGER NOT NULL DEFAULT 1,
                created_at REAL NOT NULL,
                updated_at REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS digest_sends (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                homeowner_id INTEGER,
                token TEXT NOT NULL,
                email TEXT,
                year_month TEXT NOT NULL,
                status TEXT NOT NULL,
                dry_run INTEGER NOT NULL DEFAULT 0,
                provider_id TEXT,
                detail TEXT,
                ts REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS loan_officers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                phone TEXT,
                nmls TEXT,
                company TEXT,
                instant_alerts_enabled INTEGER NOT NULL DEFAULT 1,
                daily_recap_enabled INTEGER NOT NULL DEFAULT 1,
                weekly_recap_enabled INTEGER NOT NULL DEFAULT 1,
                created_at REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS lo_notification_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                loan_officer_id INTEGER NOT NULL,
                homeowner_id INTEGER,
                kind TEXT NOT NULL,
                period_key TEXT,
                action TEXT,
                status TEXT NOT NULL,
                dry_run INTEGER NOT NULL DEFAULT 0,
                provider_id TEXT,
                detail TEXT,
                ts REAL NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_hw_engagement_ts ON hw_engagement(ts DESC);
            CREATE INDEX IF NOT EXISTS idx_hw_engagement_token ON hw_engagement(token);
            CREATE INDEX IF NOT EXISTS idx_hw_pulls_property ON hw_pulls(property_key);
            CREATE INDEX IF NOT EXISTS idx_api_usage_month ON api_usage_log(year_month, provider);
            CREATE INDEX IF NOT EXISTS idx_hw_homeowners_email ON hw_homeowners(email);
            CREATE INDEX IF NOT EXISTS idx_digest_sends_month ON digest_sends(year_month, token);
            CREATE INDEX IF NOT EXISTS idx_loan_officers_email ON loan_officers(email);
            CREATE INDEX IF NOT EXISTS idx_lo_notification_lookup
                ON lo_notification_log(loan_officer_id, homeowner_id, kind, ts DESC);
            CREATE INDEX IF NOT EXISTS idx_lo_notification_period
                ON lo_notification_log(loan_officer_id, kind, period_key);
            CREATE TABLE IF NOT EXISTS hw_rate_cache (
                cache_key TEXT PRIMARY KEY,
                payload TEXT NOT NULL,
                fetched_at REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS hw_zip_markets (
                zip TEXT PRIMARY KEY,
                payload TEXT NOT NULL,
                fetched_at REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS hw_value_tunes (
                token TEXT PRIMARY KEY,
                tuned_value REAL,
                vote TEXT,
                upgrades TEXT,
                updated_at REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS hw_pmi_prefs (
                token TEXT PRIMARY KEY,
                pays_pmi INTEGER,
                updated_at REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS hw_checkins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                token TEXT NOT NULL,
                intent TEXT NOT NULL,
                ts REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS hw_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                token TEXT NOT NULL,
                topic TEXT NOT NULL,
                note TEXT NOT NULL,
                ts REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS hw_referrals (
                token TEXT PRIMARY KEY,
                referred_by_token TEXT NOT NULL,
                ts REAL NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_hw_checkins_token ON hw_checkins(token, id DESC);
            CREATE INDEX IF NOT EXISTS idx_hw_messages_token ON hw_messages(token, id DESC);
            CREATE INDEX IF NOT EXISTS idx_hw_referrals_by ON hw_referrals(referred_by_token);
            CREATE TABLE IF NOT EXISTS hw_avm_snapshots (
                property_key TEXT NOT NULL,
                snapshot_month TEXT NOT NULL,
                estimated_value REAL NOT NULL,
                source TEXT,
                created_at REAL NOT NULL,
                PRIMARY KEY (property_key, snapshot_month)
            );
            CREATE TABLE IF NOT EXISTS market_pulse_sends (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                homeowner_id INTEGER,
                token TEXT NOT NULL,
                email TEXT,
                year_month TEXT NOT NULL,
                status TEXT NOT NULL,
                dry_run INTEGER NOT NULL DEFAULT 0,
                provider_id TEXT,
                detail TEXT,
                ts REAL NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_hw_avm_snapshots_property
                ON hw_avm_snapshots(property_key, snapshot_month);
            CREATE INDEX IF NOT EXISTS idx_market_pulse_sends_month
                ON market_pulse_sends(year_month, token);
            CREATE TABLE IF NOT EXISTS hw_visitor_alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                path TEXT,
                action TEXT,
                status TEXT NOT NULL,
                detail TEXT,
                provider_id TEXT,
                ts REAL NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_hw_visitor_alerts_session
                ON hw_visitor_alerts(session_id, ts DESC);
            """
        )
        _ensure_column(con, "hw_engagement", "synced", "INTEGER NOT NULL DEFAULT 0")
        _ensure_column(con, "hw_engagement", "synced_at", "REAL")
        _ensure_column(con, "hw_homeowners", "loan_officer_id", "INTEGER")
        _ensure_column(con, "hw_homeowners", "phone", "TEXT")
        _ensure_column(con, "hw_homeowners", "monthly_pi", "REAL")
        _ensure_column(con, "hw_homeowners", "remaining_months", "INTEGER")
        _ensure_column(con, "hw_homeowners", "escrow_monthly", "REAL")
        _ensure_column(con, "hw_homeowners", "opted_in_at", "REAL")
        _ensure_column(con, "hw_comps", "sold_date_source", "TEXT")
        _ensure_column(con, "hw_comps", "listed_date", "TEXT")
        _ensure_column(con, "hw_comps", "days_on_market", "REAL")
        _ensure_column(con, "hw_comps", "listing_status", "TEXT")
        _ensure_column(con, "hw_homeowners", "email_suppressed", "INTEGER NOT NULL DEFAULT 0")
        _ensure_column(con, "hw_homeowners", "suppressed_reason", "TEXT")
        _ensure_column(con, "hw_homeowners", "suppressed_at", "REAL")
        _ensure_column(con, "hw_homeowners", "is_demo", "INTEGER NOT NULL DEFAULT 0")
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS cron_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job TEXT NOT NULL,
                period_key TEXT NOT NULL,
                status TEXT NOT NULL,
                dry_run INTEGER NOT NULL DEFAULT 0,
                detail TEXT,
                started_at REAL NOT NULL,
                finished_at REAL
            )
            """
        )
        con.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS idx_cron_runs_live
            ON cron_runs(job, period_key)
            WHERE dry_run = 0 AND status IN ('running', 'ok')
            """
        )
        con.execute(
            "CREATE INDEX IF NOT EXISTS idx_cron_runs_job ON cron_runs(job, started_at DESC)"
        )
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS email_webhook_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_type TEXT NOT NULL,
                email TEXT,
                provider_id TEXT,
                detail TEXT,
                ts REAL NOT NULL
            )
            """
        )
        con.execute(
            "CREATE INDEX IF NOT EXISTS idx_email_webhook_log_ts ON email_webhook_log(ts DESC)"
        )
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS intro_sends (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                homeowner_id INTEGER NOT NULL,
                token TEXT NOT NULL,
                email TEXT,
                touch_number INTEGER NOT NULL,
                status TEXT NOT NULL,
                dry_run INTEGER NOT NULL DEFAULT 0,
                provider_id TEXT,
                detail TEXT,
                ts REAL NOT NULL
            )
            """
        )
        con.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS idx_intro_sends_live
            ON intro_sends(homeowner_id, touch_number)
            WHERE dry_run = 0 AND status = 'sent'
            """
        )
        con.execute(
            "CREATE INDEX IF NOT EXISTS idx_intro_sends_homeowner ON intro_sends(homeowner_id, touch_number, ts DESC)"
        )
        con.commit()
    finally:
        con.close()
    _seed_default_loan_officer()
    _assign_default_loan_officer()
    _backfill_opted_in()
    _seed_homeowners()
    _backfill_avm_snapshots()
    from .services.loan_officers import repair_loan_officer_display_names

    repair_loan_officer_display_names()


def db_path() -> Path:
    if _db_path is None:
        raise RuntimeError("HomeWorth store is not initialized")
    return _db_path


def get_rate_cache(cache_key: str) -> dict[str, Any] | None:
    if _db_path is None:
        return None
    con = _connect()
    try:
        row = con.execute(
            "SELECT payload, fetched_at FROM hw_rate_cache WHERE cache_key = ?",
            (cache_key,),
        ).fetchone()
    except sqlite3.Error:
        return None
    finally:
        con.close()
    if not row:
        return None
    payload = _decode_payload(row["payload"])
    if not isinstance(payload, dict):
        return None
    payload["fetched_at"] = float(row["fetched_at"] or payload.get("fetched_at") or 0)
    return payload


def save_rate_cache(cache_key: str, payload: dict[str, Any]) -> None:
    if _db_path is None:
        return
    con = _connect()
    try:
        con.execute(
            """
            INSERT OR REPLACE INTO hw_rate_cache (cache_key, payload, fetched_at)
            VALUES (?, ?, ?)
            """,
            (cache_key, json.dumps(payload), float(payload.get("fetched_at") or time.time())),
        )
        con.commit()
    finally:
        con.close()


def get_zip_market(zip_code: str) -> dict[str, Any] | None:
    if _db_path is None or not zip_code:
        return None
    con = _connect()
    try:
        row = con.execute(
            "SELECT payload, fetched_at FROM hw_zip_markets WHERE zip = ?",
            (str(zip_code),),
        ).fetchone()
    except sqlite3.Error:
        return None
    finally:
        con.close()
    if not row:
        return None
    payload = _decode_payload(row["payload"])
    if not isinstance(payload, dict):
        return None
    payload["fetched_at"] = float(row["fetched_at"] or payload.get("fetched_at") or 0)
    return payload


def save_zip_market(zip_code: str, payload: dict[str, Any]) -> None:
    if _db_path is None or not zip_code:
        return
    con = _connect()
    try:
        con.execute(
            """
            INSERT OR REPLACE INTO hw_zip_markets (zip, payload, fetched_at)
            VALUES (?, ?, ?)
            """,
            (str(zip_code), json.dumps(payload), float(payload.get("fetched_at") or time.time())),
        )
        con.commit()
    finally:
        con.close()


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


def _ensure_column(con: sqlite3.Connection, table: str, column: str, decl: str) -> None:
    cols = {row[1] for row in con.execute(f"PRAGMA table_info({table})")}
    if column not in cols:
        con.execute(f"ALTER TABLE {table} ADD COLUMN {column} {decl}")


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


def save_comps(property_key: str, year_month: str, comps: list[dict]) -> None:
    con = _connect()
    try:
        con.execute(
            "DELETE FROM hw_comps WHERE property_key = ? AND year_month = ?",
            (property_key, year_month),
        )
        for idx, comp in enumerate(comps):
            con.execute(
                """
                INSERT INTO hw_comps (
                    property_key, year_month, idx, address, city, neighborhood,
                    sold_price, sold_date, beds, baths, sqft, distance_miles,
                    photo_url, listing_url, source, lat, lon, sold_date_source,
                    listed_date, days_on_market, listing_status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    property_key,
                    year_month,
                    idx,
                    comp.get("address"),
                    comp.get("city"),
                    comp.get("neighborhood"),
                    comp.get("sold_price"),
                    comp.get("sold_date"),
                    comp.get("beds"),
                    comp.get("baths"),
                    comp.get("sqft"),
                    comp.get("distance_miles"),
                    comp.get("photo_url") or comp.get("photo_src"),
                    comp.get("listing_url"),
                    comp.get("source"),
                    comp.get("lat"),
                    comp.get("lon"),
                    comp.get("sold_date_source") or "",
                    comp.get("listed_date") or "",
                    comp.get("days_on_market"),
                    comp.get("listing_status") or "",
                ),
            )
        con.commit()
    finally:
        con.close()


def update_cached_comp_photos(property_key: str, comps: list[dict], *, when: date | datetime | None = None) -> None:
    ym = month_key(when)
    con = _connect()
    try:
        for idx, comp in enumerate(comps):
            photo = comp.get("photo_url") or comp.get("photo_src") or ""
            if not photo:
                continue
            con.execute(
                """
                UPDATE hw_comps SET photo_url = ?
                WHERE property_key = ? AND year_month = ? AND idx = ?
                """,
                (photo, property_key, ym, idx),
            )
        con.commit()
    finally:
        con.close()


def get_cached_comps_for_zip(zip_code: str, *, when: date | datetime | None = None) -> list[dict[str, Any]]:
    zip_code = str(zip_code or "").strip()
    if not zip_code:
        return []
    ym = month_key(when)
    con = _connect()
    try:
        rows = con.execute(
            """
            SELECT c.* FROM hw_comps c
            JOIN hw_homeowners h ON h.property_key = c.property_key
            WHERE h.zip = ? AND c.year_month = ? AND h.active = 1
            ORDER BY c.property_key, c.idx
            """,
            (zip_code, ym),
        ).fetchall()
    finally:
        con.close()
    comps = []
    seen: set[str] = set()
    for row in rows:
        address = (row["address"] or "").strip().lower()
        if address and address in seen:
            continue
        if address:
            seen.add(address)
        comps.append(
            {
                "address": row["address"] or "",
                "sold_price": float(row["sold_price"] or 0),
                "sold_date": row["sold_date"] or "",
                "sqft": row["sqft"],
                "listed_date": (row["listed_date"] if "listed_date" in row.keys() else "") or "",
                "days_on_market": row["days_on_market"] if "days_on_market" in row.keys() else None,
                "listing_status": (row["listing_status"] if "listing_status" in row.keys() else "") or "",
            }
        )
    return comps


def get_cached_comps(property_key: str, *, when: date | datetime | None = None) -> list[dict[str, Any]]:
    ym = month_key(when)
    con = _connect()
    try:
        rows = con.execute(
            """
            SELECT * FROM hw_comps
            WHERE property_key = ? AND year_month = ?
            ORDER BY idx ASC
            """,
            (property_key, ym),
        ).fetchall()
    finally:
        con.close()
    comps = []
    for row in rows:
        photo = row["photo_url"] or ""
        source = row["source"] or "RentCast"
        sold_date = row["sold_date"] or ""
        sold_date_source = ""
        if "sold_date_source" in row.keys():
            sold_date_source = row["sold_date_source"] or ""
        if not verified_sold_date(source, sold_date, sold_date_source):
            sold_date = ""
        comps.append(
            {
                "address": row["address"] or "",
                "city": row["city"] or "",
                "neighborhood": row["neighborhood"] or "",
                "sold_price": float(row["sold_price"] or 0),
                "sold_date": sold_date,
                "sold_date_source": sold_date_source,
                "beds": row["beds"],
                "baths": row["baths"],
                "sqft": row["sqft"],
                "distance_miles": row["distance_miles"],
                "photo_url": photo,
                "photo_src": photo,
                "listing_url": row["listing_url"] or "",
                "source": source,
                "lat": row["lat"],
                "lon": row["lon"],
                "listed_date": (row["listed_date"] if "listed_date" in row.keys() else "") or "",
                "days_on_market": row["days_on_market"] if "days_on_market" in row.keys() else None,
                "listing_status": (row["listing_status"] if "listing_status" in row.keys() else "") or "",
            }
        )
    return comps


VERIFIED_SOLD_DATE_SOURCES = {"rentcast", "sale", "rentcast_sale", "seed", "redfin", "realtor"}


def verified_sold_date(source: str, sold_date: str, sold_date_source: str) -> bool:
    if not (sold_date or "").strip():
        return False
    date_source = (sold_date_source or "").strip().lower()
    if date_source in VERIFIED_SOLD_DATE_SOURCES:
        return True
    # Sample / Redfin seed comps carry a real sold date and are not RentCast cache rows.
    if (source or "").strip().lower() != "rentcast":
        return True
    return False


def log_api_usage(
    *,
    provider: str,
    endpoint: str,
    property_key: str | None = None,
    address: str | None = None,
    status: str = "ok",
    http_status: int | None = None,
    detail: str | None = None,
    when: date | datetime | None = None,
) -> int:
    con = _connect()
    try:
        cur = con.execute(
            """
            INSERT INTO api_usage_log (
                ts, year_month, provider, endpoint, property_key, address, status, http_status, detail
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                time.time(),
                month_key(when),
                provider,
                endpoint,
                property_key,
                address,
                status,
                http_status,
                detail,
            ),
        )
        con.commit()
        return int(cur.lastrowid)
    finally:
        con.close()


def api_usage_summary(*, provider: str = "rentcast", when: date | datetime | None = None) -> dict[str, Any]:
    ym = month_key(when)
    con = _connect()
    try:
        total = con.execute(
            "SELECT COUNT(*) FROM api_usage_log WHERE provider = ? AND year_month = ?",
            (provider, ym),
        ).fetchone()[0]
        ok = con.execute(
            "SELECT COUNT(*) FROM api_usage_log WHERE provider = ? AND year_month = ? AND status = 'ok'",
            (provider, ym),
        ).fetchone()[0]
    finally:
        con.close()
    return {"month": ym, "provider": provider, "calls": int(total), "ok": int(ok)}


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
            cached = _row_to_valuation(row, True)
            record_avm_snapshot(
                property_key,
                ym,
                float(cached.value),
                source=cached.source,
                created_at=cached.pulled_at,
            )
            return cached

        estimate = provider.estimate_value(property_key=property_key, address=address)
        usage = getattr(provider, "last_usage", None)
        if estimate is None:
            con.execute("ROLLBACK")
            if usage:
                log_api_usage(**usage)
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
        if usage:
            log_api_usage(**usage)
        comps = getattr(estimate, "comps", None)
        if comps:
            save_comps(property_key, ym, list(comps))
        row = con.execute(
            "SELECT * FROM hw_valuations WHERE property_key = ? AND year_month = ?",
            (property_key, ym),
        ).fetchone()
        valuation = _row_to_valuation(row, False)
        record_avm_snapshot(
            property_key,
            ym,
            float(valuation.value),
            source=valuation.source,
            created_at=valuation.pulled_at,
        )
        return valuation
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
            INSERT INTO hw_engagement (ts, token, property_key, event_type, intent, payload, synced)
            VALUES (?, ?, ?, ?, ?, ?, 0)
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


def _decode_payload(raw: str | None) -> Any:
    if not raw:
        return None
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw


def list_engagement(limit: int = 30) -> list[dict[str, Any]]:
    con = _connect()
    try:
        rows = con.execute(
            """
            SELECT id, ts, token, property_key, event_type, intent, payload, synced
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
        events.append(
            {
                "id": row["id"],
                "ts": row["ts"],
                "token": row["token"],
                "property_key": row["property_key"],
                "event_type": row["event_type"],
                "label": EVENT_LABELS.get(row["event_type"], row["event_type"]),
                "intent": row["intent"],
                "payload": _decode_payload(row["payload"]),
                "synced": bool(row["synced"]) if "synced" in row.keys() else False,
            }
        )
    return events


def canonical_intent(event_type: str, intent: str | None) -> str | None:
    if event_type in HIGH_INTENT_MAP:
        return HIGH_INTENT_MAP[event_type]
    if event_type == "cta_click" and intent:
        return CTA_INTENT_MAP.get(intent)
    if event_type == "refi_tap":
        return "refi_tap"
    if event_type == "carousel_swipe":
        return "cashout_tap"
    if event_type == "homeowner_message":
        return "ask_advisor"
    if event_type == "checkin" and intent and intent != "checking_in":
        return "checkin_actionable"
    return None


def list_export_events(
    *,
    since: float | None = None,
    unsynced_only: bool = False,
    high_intent_only: bool = True,
    limit: int = 200,
) -> list[dict[str, Any]]:
    clauses = []
    params: list[Any] = []
    if since is not None:
        clauses.append("ts >= ?")
        params.append(float(since))
    if unsynced_only:
        clauses.append("COALESCE(synced, 0) = 0")
    where = ("WHERE " + " AND ".join(clauses)) if clauses else ""
    con = _connect()
    try:
        rows = con.execute(
            f"""
            SELECT id, ts, token, property_key, event_type, intent, payload, synced
            FROM hw_engagement
            {where}
            ORDER BY id ASC
            LIMIT ?
            """,
            (*params, max(1, min(int(limit), 1000))),
        ).fetchall()
    finally:
        con.close()
    events = []
    for row in rows:
        mapped = canonical_intent(row["event_type"], row["intent"])
        if high_intent_only and not mapped:
            continue
        events.append(
            {
                "id": row["id"],
                "ts": row["ts"],
                "token": row["token"],
                "property_key": row["property_key"],
                "event_type": row["event_type"],
                "intent": mapped or row["intent"],
                "raw_intent": row["intent"],
                "payload": _decode_payload(row["payload"]),
                "synced": bool(row["synced"]),
            }
        )
    return events


def mark_events_synced(ids: list[int]) -> int:
    if not ids:
        return 0
    con = _connect()
    try:
        now = time.time()
        placeholders = ",".join("?" for _ in ids)
        cur = con.execute(
            f"UPDATE hw_engagement SET synced = 1, synced_at = ? WHERE id IN ({placeholders})",
            (now, *ids),
        )
        con.commit()
        return int(cur.rowcount)
    finally:
        con.close()


def engagement_for_token(token: str) -> list[dict[str, Any]]:
    con = _connect()
    try:
        rows = con.execute(
            """
            SELECT id, ts, token, property_key, event_type, intent, payload
            FROM hw_engagement
            WHERE token = ?
            ORDER BY id DESC
            """,
            (token,),
        ).fetchall()
    finally:
        con.close()
    return [
        {
            "id": row["id"],
            "ts": row["ts"],
            "event_type": row["event_type"],
            "intent": row["intent"],
            "payload": _decode_payload(row["payload"]),
        }
        for row in rows
    ]


def engagement_score(token: str) -> dict[str, Any]:
    events = engagement_for_token(token)
    flags = {
        "opened": False,
        "tuned_value": False,
        "expert_opinion": False,
        "refi_tap": False,
        "cashout_tap": False,
        "ask_zalman": False,
    }
    for event in events:
        kind = event["event_type"]
        intent = event.get("intent")
        mapped = canonical_intent(kind, intent)
        if kind in {"dashboard_open", "email_preview_click"}:
            flags["opened"] = True
        if mapped == "tune_value":
            flags["tuned_value"] = True
        if mapped == "expert_opinion_requested":
            flags["expert_opinion"] = True
        if mapped == "refi_tap" or kind == "refi_tap":
            flags["refi_tap"] = True
        if mapped == "cashout_tap":
            flags["cashout_tap"] = True
        if mapped == "ask_advisor" or kind == "homeowner_message":
            flags["ask_zalman"] = True
        if kind == "checkin" and intent and intent != "checking_in":
            flags["ask_zalman"] = True
    score = (
        (1 if flags["opened"] else 0)
        + (2 if flags["tuned_value"] else 0)
        + (3 if flags["expert_opinion"] else 0)
        + (2 if flags["refi_tap"] else 0)
        + (2 if flags["cashout_tap"] else 0)
        + (3 if flags["ask_zalman"] else 0)
    )
    return {"score": score, "events": flags, "count": len(events)}


def _homeowner_from_row(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "token": row["token"],
        "property_key": row["property_key"],
        "first_name": row["first_name"],
        "last_name": row["last_name"],
        "email": row["email"],
        "address": row["address"],
        "city": row["city"],
        "state": row["state"],
        "zip": row["zip"],
        "neighborhood": row["neighborhood"] or row["city"],
        "beds": row["beds"] if row["beds"] is not None else 3,
        "baths": row["baths"] if row["baths"] is not None else 2,
        "sqft": row["sqft"] if row["sqft"] is not None else 1500,
        "purchase_price": float(row["purchase_price"]) if row["purchase_price"] not in (None, "") else None,
        "purchase_date": row["purchase_date"] or None,
        "loan_amount": float(row["loan_amount"] or 0),
        "mortgage_balance": float(row["mortgage_balance"] or 0) if row["mortgage_balance"] is not None else None,
        "rate": float(row["rate"] or 6.5),
        "term_years": int(row["term_years"] or 30),
        "first_payment": row["first_payment"],
        "monthly_pi": float(row["monthly_pi"]) if "monthly_pi" in row.keys() and row["monthly_pi"] not in (None, "") else None,
        "remaining_months": int(row["remaining_months"]) if "remaining_months" in row.keys() and row["remaining_months"] not in (None, "") else None,
        "escrow_monthly": float(row["escrow_monthly"]) if "escrow_monthly" in row.keys() and row["escrow_monthly"] not in (None, "") else None,
        "opted_in_at": float(row["opted_in_at"]) if "opted_in_at" in row.keys() and row["opted_in_at"] not in (None, "") else None,
        "credit": row["credit"],
        "scenario": row["scenario"] or "imported",
        "scenario_title": row["scenario_title"] or "Homeowner report",
        "scenario_blurb": "",
        "dashboard_lead": row["dashboard_lead"] or "Your monthly home equity report.",
        "lat": row["lat"],
        "lon": row["lon"],
        "bigin_contact_id": row["bigin_contact_id"],
        "loan_officer_id": row["loan_officer_id"] if "loan_officer_id" in row.keys() else None,
        "phone": (row["phone"] if "phone" in row.keys() else None) or "",
        "active": bool(row["active"]),
        "email_suppressed": bool(row["email_suppressed"]) if "email_suppressed" in row.keys() else False,
        "suppressed_reason": (row["suppressed_reason"] if "suppressed_reason" in row.keys() else None) or "",
        "suppressed_at": float(row["suppressed_at"]) if "suppressed_at" in row.keys() and row["suppressed_at"] not in (None, "") else None,
        "is_demo": bool(row["is_demo"]) if "is_demo" in row.keys() else False,
    }


def get_homeowner_record(token: str) -> dict[str, Any] | None:
    if _db_path is None:
        return None
    con = _connect()
    try:
        row = con.execute(
            "SELECT * FROM hw_homeowners WHERE token = ? AND active = 1",
            (token,),
        ).fetchone()
    finally:
        con.close()
    return _homeowner_from_row(row) if row else None


def get_homeowner_by_id(homeowner_id: int) -> dict[str, Any] | None:
    con = _connect()
    try:
        row = con.execute(
            "SELECT * FROM hw_homeowners WHERE id = ? AND active = 1",
            (int(homeowner_id),),
        ).fetchone()
    finally:
        con.close()
    return _homeowner_from_row(row) if row else None


def get_homeowner_by_email(email: str) -> dict[str, Any] | None:
    con = _connect()
    try:
        row = con.execute(
            "SELECT * FROM hw_homeowners WHERE lower(email) = lower(?) AND active = 1",
            (email.strip(),),
        ).fetchone()
    finally:
        con.close()
    return _homeowner_from_row(row) if row else None


def get_homeowner_by_bigin(bigin_contact_id: str) -> dict[str, Any] | None:
    if not bigin_contact_id:
        return None
    con = _connect()
    try:
        row = con.execute(
            "SELECT * FROM hw_homeowners WHERE bigin_contact_id = ? AND active = 1",
            (bigin_contact_id,),
        ).fetchone()
    finally:
        con.close()
    return _homeowner_from_row(row) if row else None


def get_homeowner_by_property_key(property_key: str) -> dict[str, Any] | None:
    if _db_path is None:
        return None
    con = _connect()
    try:
        row = con.execute(
            "SELECT * FROM hw_homeowners WHERE property_key = ? AND active = 1",
            (property_key,),
        ).fetchone()
    finally:
        con.close()
    return _homeowner_from_row(row) if row else None


def list_homeowners(*, active_only: bool = True) -> list[dict[str, Any]]:
    con = _connect()
    try:
        sql = "SELECT * FROM hw_homeowners"
        if active_only:
            sql += " WHERE active = 1"
        sql += " ORDER BY last_name, first_name, id"
        rows = con.execute(sql).fetchall()
    finally:
        con.close()
    return [_homeowner_from_row(row) for row in rows]


def _record_is_demo(record: dict[str, Any], existing: dict[str, Any] | None = None) -> bool:
    from .seed import is_demo_homeowner

    if record.get("is_demo") in (True, 1, "1"):
        return True
    if existing and existing.get("is_demo"):
        return True
    return is_demo_homeowner(record) or is_demo_homeowner(existing)


def save_homeowner(record: dict[str, Any]) -> dict[str, Any]:
    now = time.time()
    existing = None
    if record.get("id"):
        existing = get_homeowner_by_id(int(record["id"]))
    if existing is None and record.get("token"):
        existing = get_homeowner_record(record["token"])
    con = _connect()
    try:
        fields = (
            record["token"],
            record["property_key"],
            record["first_name"],
            record["last_name"],
            record["email"],
            record["address"],
            record["city"],
            record["state"],
            record["zip"],
            record.get("neighborhood"),
            record.get("beds"),
            record.get("baths"),
            record.get("sqft"),
            record.get("purchase_price"),
            record.get("purchase_date"),
            record.get("loan_amount"),
            record.get("mortgage_balance"),
            record.get("rate"),
            record.get("term_years") or 30,
            record.get("first_payment"),
            record.get("credit"),
            record.get("scenario") or "imported",
            record.get("scenario_title") or "Homeowner report",
            record.get("dashboard_lead") or "Your monthly home equity report.",
            record.get("lat"),
            record.get("lon"),
            record.get("bigin_contact_id"),
            record.get("loan_officer_id") or default_loan_officer_id(),
            record.get("phone") or None,
            record.get("monthly_pi"),
            record.get("remaining_months"),
            record.get("escrow_monthly"),
            record.get("opted_in_at"),
            1,
            now,
            1 if _record_is_demo(record, existing) else 0,
        )
        if existing:
            con.execute(
                """
                UPDATE hw_homeowners SET
                    token=?, property_key=?, first_name=?, last_name=?, email=?,
                    address=?, city=?, state=?, zip=?, neighborhood=?, beds=?, baths=?,
                    sqft=?, purchase_price=?, purchase_date=?, loan_amount=?,
                    mortgage_balance=?, rate=?, term_years=?, first_payment=?, credit=?,
                    scenario=?, scenario_title=?, dashboard_lead=?, lat=?, lon=?,
                    bigin_contact_id=?, loan_officer_id=?, phone=?, monthly_pi=?,
                    remaining_months=?, escrow_monthly=?, opted_in_at=?, active=?, updated_at=?,
                    is_demo=?
                WHERE id=?
                """,
                (*fields, existing["id"]),
            )
            homeowner_id = existing["id"]
        else:
            cur = con.execute(
                """
                INSERT INTO hw_homeowners (
                    token, property_key, first_name, last_name, email, address, city, state, zip,
                    neighborhood, beds, baths, sqft, purchase_price, purchase_date, loan_amount,
                    mortgage_balance, rate, term_years, first_payment, credit, scenario,
                    scenario_title, dashboard_lead, lat, lon, bigin_contact_id, loan_officer_id,
                    phone, monthly_pi, remaining_months, escrow_monthly, opted_in_at,
                    active, created_at, updated_at, is_demo
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (*fields[:-1], now, fields[-1]),
            )
            homeowner_id = int(cur.lastrowid)
        con.commit()
    finally:
        con.close()
    saved = get_homeowner_by_id(homeowner_id)
    if saved is None:
        raise RuntimeError("homeowner save failed")
    return saved


def last_digest_send(token: str, year_month: str | None = None) -> dict[str, Any] | None:
    con = _connect()
    try:
        if year_month:
            row = con.execute(
                """
                SELECT * FROM digest_sends
                WHERE token = ? AND year_month = ? AND dry_run = 0 AND status = 'sent'
                ORDER BY id DESC LIMIT 1
                """,
                (token, year_month),
            ).fetchone()
        else:
            row = con.execute(
                """
                SELECT * FROM digest_sends
                WHERE token = ? AND dry_run = 0 AND status = 'sent'
                ORDER BY id DESC LIMIT 1
                """,
                (token,),
            ).fetchone()
    finally:
        con.close()
    if not row:
        return None
    return {
        "id": row["id"],
        "token": row["token"],
        "year_month": row["year_month"],
        "status": row["status"],
        "ts": row["ts"],
        "provider_id": row["provider_id"],
    }


def record_digest_send(
    *,
    homeowner_id: int | None,
    token: str,
    email: str,
    year_month: str,
    status: str,
    dry_run: bool,
    provider_id: str | None = None,
    detail: str | None = None,
) -> int:
    con = _connect()
    try:
        cur = con.execute(
            """
            INSERT INTO digest_sends (
                homeowner_id, token, email, year_month, status, dry_run, provider_id, detail, ts
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                homeowner_id,
                token,
                email,
                year_month,
                status,
                1 if dry_run else 0,
                provider_id,
                detail,
                time.time(),
            ),
        )
        con.commit()
        return int(cur.lastrowid)
    finally:
        con.close()


DEFAULT_LOAN_OFFICER = {
    "name": "Zalman Chayo",
    "email": "zchayo@mfmbankers.com",
    "phone": "917-499-9599",
    "nmls": "1775411",
    "company": "Meadowbrook Financial Mortgage Bankers Corp.",
}


def _loan_officer_from_row(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "name": row["name"],
        "email": row["email"],
        "phone": row["phone"] or "",
        "nmls": row["nmls"] or "",
        "company": row["company"] or "",
        "instant_alerts_enabled": bool(row["instant_alerts_enabled"]),
        "daily_recap_enabled": bool(row["daily_recap_enabled"]),
        "weekly_recap_enabled": bool(row["weekly_recap_enabled"]),
        "created_at": row["created_at"],
    }


def _seed_default_loan_officer() -> dict[str, Any]:
    existing = get_loan_officer_by_email(DEFAULT_LOAN_OFFICER["email"])
    if existing:
        if not str(existing.get("phone") or "").strip():
            return save_loan_officer({**existing, "phone": DEFAULT_LOAN_OFFICER["phone"]})
        return existing
    return save_loan_officer(dict(DEFAULT_LOAN_OFFICER))


def _assign_default_loan_officer() -> None:
    officer = default_loan_officer()
    if officer is None:
        return
    con = _connect()
    try:
        con.execute(
            "UPDATE hw_homeowners SET loan_officer_id = ? WHERE loan_officer_id IS NULL",
            (officer["id"],),
        )
        con.commit()
    finally:
        con.close()


def default_loan_officer() -> dict[str, Any] | None:
    if _db_path is None:
        return None
    return get_loan_officer_by_email(DEFAULT_LOAN_OFFICER["email"]) or _seed_default_loan_officer()


def default_loan_officer_id() -> int | None:
    officer = default_loan_officer()
    return int(officer["id"]) if officer else None


def get_loan_officer(loan_officer_id: int | None) -> dict[str, Any] | None:
    if not loan_officer_id or _db_path is None:
        return None
    con = _connect()
    try:
        row = con.execute(
            "SELECT * FROM loan_officers WHERE id = ?",
            (int(loan_officer_id),),
        ).fetchone()
    finally:
        con.close()
    return _loan_officer_from_row(row) if row else None


def get_loan_officer_by_email(email: str) -> dict[str, Any] | None:
    if not email or _db_path is None:
        return None
    con = _connect()
    try:
        row = con.execute(
            "SELECT * FROM loan_officers WHERE lower(email) = lower(?)",
            (email.strip(),),
        ).fetchone()
    finally:
        con.close()
    return _loan_officer_from_row(row) if row else None


def list_loan_officers() -> list[dict[str, Any]]:
    if _db_path is None:
        return []
    con = _connect()
    try:
        rows = con.execute("SELECT * FROM loan_officers ORDER BY name, id").fetchall()
    finally:
        con.close()
    return [_loan_officer_from_row(row) for row in rows]


def save_loan_officer(record: dict[str, Any]) -> dict[str, Any]:
    now = time.time()
    email = str(record.get("email") or "").strip().lower()
    if not email:
        raise ValueError("Loan officer email is required")
    existing = None
    if record.get("id"):
        existing = get_loan_officer(int(record["id"]))
    if existing is None:
        existing = get_loan_officer_by_email(email)
    con = _connect()
    try:
        fields = (
            str(record.get("name") or (existing or {}).get("name") or email.split("@")[0]).strip(),
            email,
            str(record.get("phone") or (existing or {}).get("phone") or "").strip() or None,
            str(record.get("nmls") or (existing or {}).get("nmls") or "").strip() or None,
            str(record.get("company") or (existing or {}).get("company") or "").strip() or None,
            1 if record.get("instant_alerts_enabled", (existing or {}).get("instant_alerts_enabled", True)) else 0,
            1 if record.get("daily_recap_enabled", (existing or {}).get("daily_recap_enabled", True)) else 0,
            1 if record.get("weekly_recap_enabled", (existing or {}).get("weekly_recap_enabled", True)) else 0,
        )
        if existing:
            con.execute(
                """
                UPDATE loan_officers SET
                    name=?, email=?, phone=?, nmls=?, company=?,
                    instant_alerts_enabled=?, daily_recap_enabled=?, weekly_recap_enabled=?
                WHERE id=?
                """,
                (*fields, existing["id"]),
            )
            officer_id = existing["id"]
        else:
            cur = con.execute(
                """
                INSERT INTO loan_officers (
                    name, email, phone, nmls, company,
                    instant_alerts_enabled, daily_recap_enabled, weekly_recap_enabled, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (*fields, now),
            )
            officer_id = int(cur.lastrowid)
        con.commit()
    finally:
        con.close()
    saved = get_loan_officer(officer_id)
    if saved is None:
        raise RuntimeError("loan officer save failed")
    return saved


def list_homeowners_for_officer(loan_officer_id: int) -> list[dict[str, Any]]:
    con = _connect()
    try:
        rows = con.execute(
            """
            SELECT * FROM hw_homeowners
            WHERE active = 1 AND loan_officer_id = ?
            ORDER BY last_name, first_name, id
            """,
            (int(loan_officer_id),),
        ).fetchall()
    finally:
        con.close()
    return [_homeowner_from_row(row) for row in rows]


def list_engagement_between(start_ts: float, end_ts: float) -> list[dict[str, Any]]:
    con = _connect()
    try:
        rows = con.execute(
            """
            SELECT id, ts, token, property_key, event_type, intent, payload
            FROM hw_engagement
            WHERE ts >= ? AND ts < ?
            ORDER BY id ASC
            """,
            (float(start_ts), float(end_ts)),
        ).fetchall()
    finally:
        con.close()
    return [
        {
            "id": row["id"],
            "ts": row["ts"],
            "token": row["token"],
            "property_key": row["property_key"],
            "event_type": row["event_type"],
            "intent": row["intent"],
            "payload": _decode_payload(row["payload"]),
        }
        for row in rows
    ]


def record_lo_notification(
    *,
    loan_officer_id: int,
    homeowner_id: int | None,
    kind: str,
    status: str,
    period_key: str | None = None,
    action: str | None = None,
    dry_run: bool = False,
    provider_id: str | None = None,
    detail: str | None = None,
) -> int:
    con = _connect()
    try:
        cur = con.execute(
            """
            INSERT INTO lo_notification_log (
                loan_officer_id, homeowner_id, kind, period_key, action,
                status, dry_run, provider_id, detail, ts
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                int(loan_officer_id),
                homeowner_id,
                kind,
                period_key,
                action,
                status,
                1 if dry_run else 0,
                provider_id,
                detail,
                time.time(),
            ),
        )
        con.commit()
        return int(cur.lastrowid)
    finally:
        con.close()


def last_instant_alert(loan_officer_id: int, homeowner_id: int) -> dict[str, Any] | None:
    con = _connect()
    try:
        row = con.execute(
            """
            SELECT * FROM lo_notification_log
            WHERE loan_officer_id = ? AND homeowner_id = ? AND kind = 'instant'
              AND dry_run = 0 AND status = 'sent'
            ORDER BY id DESC LIMIT 1
            """,
            (int(loan_officer_id), int(homeowner_id)),
        ).fetchone()
    finally:
        con.close()
    if not row:
        return None
    return {
        "id": row["id"],
        "loan_officer_id": row["loan_officer_id"],
        "homeowner_id": row["homeowner_id"],
        "action": row["action"],
        "status": row["status"],
        "ts": row["ts"],
    }


def record_visitor_alert(
    *,
    session_id: str,
    status: str,
    path: str | None = None,
    action: str | None = None,
    detail: str | None = None,
    provider_id: str | None = None,
) -> int:
    con = _connect()
    try:
        cur = con.execute(
            """
            INSERT INTO hw_visitor_alerts (session_id, path, action, status, detail, provider_id, ts)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                str(session_id or "")[:80],
                (path or "")[:240] or None,
                (action or "")[:80] or None,
                status,
                (detail or "")[:240] or None,
                provider_id,
                time.time(),
            ),
        )
        con.commit()
        return int(cur.lastrowid)
    finally:
        con.close()


def last_visitor_alert(session_id: str) -> dict[str, Any] | None:
    if not session_id:
        return None
    con = _connect()
    try:
        row = con.execute(
            """
            SELECT * FROM hw_visitor_alerts
            WHERE session_id = ? AND status = 'sent'
            ORDER BY id DESC LIMIT 1
            """,
            (str(session_id)[:80],),
        ).fetchone()
    finally:
        con.close()
    if not row:
        return None
    return {
        "id": row["id"],
        "session_id": row["session_id"],
        "path": row["path"],
        "action": row["action"],
        "status": row["status"],
        "ts": row["ts"],
    }


def _backfill_opted_in() -> None:
    """Existing homeowners with a dashboard already count as opted in."""
    con = _connect()
    try:
        con.execute(
            """
            UPDATE hw_homeowners
            SET opted_in_at = COALESCE(opted_in_at, created_at, ?)
            WHERE opted_in_at IS NULL
              AND COALESCE(scenario, '') != 'prospect'
            """,
            (time.time(),),
        )
        con.commit()
    finally:
        con.close()


def intro_touch_sent(homeowner_id: int, touch_number: int) -> bool:
    con = _connect()
    try:
        row = con.execute(
            """
            SELECT id FROM intro_sends
            WHERE homeowner_id = ? AND touch_number = ? AND dry_run = 0 AND status = 'sent'
            ORDER BY id DESC LIMIT 1
            """,
            (int(homeowner_id), int(touch_number)),
        ).fetchone()
    finally:
        con.close()
    return row is not None


def last_intro_touch(homeowner_id: int) -> int:
    con = _connect()
    try:
        row = con.execute(
            """
            SELECT MAX(touch_number) AS n FROM intro_sends
            WHERE homeowner_id = ? AND dry_run = 0 AND status = 'sent'
            """,
            (int(homeowner_id),),
        ).fetchone()
    finally:
        con.close()
    return int(row["n"] or 0) if row else 0


def record_intro_send(
    *,
    homeowner_id: int,
    token: str,
    email: str,
    touch_number: int,
    status: str,
    dry_run: bool,
    provider_id: str | None = None,
    detail: str | None = None,
) -> int:
    con = _connect()
    try:
        cur = con.execute(
            """
            INSERT INTO intro_sends (
                homeowner_id, token, email, touch_number, status, dry_run, provider_id, detail, ts
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                int(homeowner_id),
                token,
                email,
                int(touch_number),
                status,
                1 if dry_run else 0,
                provider_id,
                detail,
                time.time(),
            ),
        )
        con.commit()
        return int(cur.lastrowid)
    finally:
        con.close()


def record_avm_snapshot(
    property_key: str,
    snapshot_month: str,
    estimated_value: float,
    *,
    source: str | None = None,
    created_at: float | None = None,
) -> None:
    """Store one real AVM point per property per month. Never calls a provider."""
    if _db_path is None or not property_key or not snapshot_month:
        return
    try:
        value = float(estimated_value)
    except (TypeError, ValueError):
        return
    if value <= 0:
        return
    con = _connect()
    try:
        con.execute(
            """
            INSERT INTO hw_avm_snapshots (
                property_key, snapshot_month, estimated_value, source, created_at
            ) VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(property_key, snapshot_month) DO UPDATE SET
                estimated_value = excluded.estimated_value,
                source = excluded.source,
                created_at = excluded.created_at
            """,
            (
                property_key,
                snapshot_month,
                value,
                (source or "").strip() or None,
                float(created_at if created_at is not None else time.time()),
            ),
        )
        con.commit()
    except sqlite3.Error:
        return
    finally:
        con.close()


def list_avm_snapshots(property_key: str) -> list[dict[str, Any]]:
    if _db_path is None or not property_key:
        return []
    con = _connect()
    try:
        rows = con.execute(
            """
            SELECT property_key, snapshot_month, estimated_value, source, created_at
            FROM hw_avm_snapshots
            WHERE property_key = ?
            ORDER BY snapshot_month ASC
            """,
            (property_key,),
        ).fetchall()
    except sqlite3.Error:
        return []
    finally:
        con.close()
    return [
        {
            "property_key": row["property_key"],
            "snapshot_month": row["snapshot_month"],
            "estimated_value": float(row["estimated_value"]),
            "source": row["source"] or "",
            "created_at": float(row["created_at"] or 0),
        }
        for row in rows
    ]


def _backfill_avm_snapshots() -> None:
    """Copy cached monthly valuations into snapshot history. Zero provider calls."""
    if _db_path is None:
        return
    con = _connect()
    try:
        con.execute(
            """
            INSERT OR IGNORE INTO hw_avm_snapshots (
                property_key, snapshot_month, estimated_value, source, created_at
            )
            SELECT property_key, year_month, value, source, pulled_at
            FROM hw_valuations
            WHERE value IS NOT NULL AND value > 0
            """
        )
        con.commit()
    except sqlite3.Error:
        return
    finally:
        con.close()


def last_market_pulse_send(token: str, year_month: str | None = None) -> dict[str, Any] | None:
    con = _connect()
    try:
        if year_month:
            row = con.execute(
                """
                SELECT * FROM market_pulse_sends
                WHERE token = ? AND year_month = ? AND dry_run = 0 AND status = 'sent'
                ORDER BY id DESC LIMIT 1
                """,
                (token, year_month),
            ).fetchone()
        else:
            row = con.execute(
                """
                SELECT * FROM market_pulse_sends
                WHERE token = ? AND dry_run = 0 AND status = 'sent'
                ORDER BY id DESC LIMIT 1
                """,
                (token,),
            ).fetchone()
    finally:
        con.close()
    if not row:
        return None
    return {
        "id": row["id"],
        "token": row["token"],
        "year_month": row["year_month"],
        "status": row["status"],
        "ts": row["ts"],
        "provider_id": row["provider_id"],
    }


def record_market_pulse_send(
    *,
    homeowner_id: int | None,
    token: str,
    email: str,
    year_month: str,
    status: str,
    dry_run: bool,
    provider_id: str | None = None,
    detail: str | None = None,
) -> int:
    con = _connect()
    try:
        cur = con.execute(
            """
            INSERT INTO market_pulse_sends (
                homeowner_id, token, email, year_month, status, dry_run, provider_id, detail, ts
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                homeowner_id,
                token,
                email,
                year_month,
                status,
                1 if dry_run else 0,
                provider_id,
                detail,
                time.time(),
            ),
        )
        con.commit()
        return int(cur.lastrowid)
    finally:
        con.close()


def latest_cached_valuation(property_key: str) -> dict[str, Any] | None:
    """Most recent SQLite valuation for a property. Never calls a provider."""
    if not property_key or _db_path is None:
        return None
    con = _connect()
    try:
        row = con.execute(
            """
            SELECT * FROM hw_valuations
            WHERE property_key = ?
            ORDER BY year_month DESC, pulled_at DESC
            LIMIT 1
            """,
            (property_key,),
        ).fetchone()
    finally:
        con.close()
    if not row:
        return None
    return {
        "property_key": row["property_key"],
        "year_month": row["year_month"],
        "address": row["address"] or "",
        "value": float(row["value"]),
        "value_low": float(row["value_low"] or 0),
        "value_high": float(row["value_high"] or 0),
        "source": row["source"] or "",
        "pulled_at": float(row["pulled_at"]),
    }


def list_homeowners_by_email(email: str) -> list[dict[str, Any]]:
    cleaned = (email or "").strip()
    if not cleaned:
        return []
    con = _connect()
    try:
        rows = con.execute(
            "SELECT * FROM hw_homeowners WHERE lower(email) = lower(?) AND active = 1",
            (cleaned,),
        ).fetchall()
    finally:
        con.close()
    return [_homeowner_from_row(row) for row in rows]


def suppress_homeowner_email(
    *,
    email: str | None = None,
    token: str | None = None,
    homeowner_id: int | None = None,
    reason: str,
) -> list[dict[str, Any]]:
    now = time.time()
    reason = (reason or "unsubscribed").strip()[:64] or "unsubscribed"
    con = _connect()
    try:
        if homeowner_id:
            con.execute(
                """
                UPDATE hw_homeowners
                SET email_suppressed = 1, suppressed_reason = ?, suppressed_at = ?, updated_at = ?
                WHERE id = ? AND active = 1
                """,
                (reason, now, now, int(homeowner_id)),
            )
        elif token:
            con.execute(
                """
                UPDATE hw_homeowners
                SET email_suppressed = 1, suppressed_reason = ?, suppressed_at = ?, updated_at = ?
                WHERE token = ? AND active = 1
                """,
                (reason, now, now, token),
            )
        elif email:
            con.execute(
                """
                UPDATE hw_homeowners
                SET email_suppressed = 1, suppressed_reason = ?, suppressed_at = ?, updated_at = ?
                WHERE lower(email) = lower(?) AND active = 1
                """,
                (reason, now, now, email.strip()),
            )
        con.commit()
    finally:
        con.close()
    if homeowner_id:
        row = get_homeowner_by_id(int(homeowner_id))
        return [row] if row else []
    if token:
        row = get_homeowner_record(token)
        return [row] if row else []
    return list_homeowners_by_email(email or "")


def clear_homeowner_suppression(
    *,
    token: str | None = None,
    homeowner_id: int | None = None,
) -> dict[str, Any] | None:
    now = time.time()
    con = _connect()
    try:
        if homeowner_id:
            con.execute(
                """
                UPDATE hw_homeowners
                SET email_suppressed = 0, suppressed_reason = NULL, suppressed_at = NULL, updated_at = ?
                WHERE id = ? AND active = 1
                """,
                (now, int(homeowner_id)),
            )
        elif token:
            con.execute(
                """
                UPDATE hw_homeowners
                SET email_suppressed = 0, suppressed_reason = NULL, suppressed_at = NULL, updated_at = ?
                WHERE token = ? AND active = 1
                """,
                (now, token),
            )
        con.commit()
    finally:
        con.close()
    if homeowner_id:
        return get_homeowner_by_id(int(homeowner_id))
    if token:
        return get_homeowner_record(token)
    return None


def last_intro_sent_at(homeowner_id: int) -> float | None:
    con = _connect()
    try:
        row = con.execute(
            """
            SELECT ts FROM intro_sends
            WHERE homeowner_id = ? AND dry_run = 0 AND status = 'sent'
            ORDER BY id DESC LIMIT 1
            """,
            (int(homeowner_id),),
        ).fetchone()
    finally:
        con.close()
    return float(row["ts"]) if row else None


def record_email_webhook(
    *,
    event_type: str,
    email: str | None = None,
    provider_id: str | None = None,
    detail: str | None = None,
) -> int:
    con = _connect()
    try:
        cur = con.execute(
            """
            INSERT INTO email_webhook_log (event_type, email, provider_id, detail, ts)
            VALUES (?, ?, ?, ?, ?)
            """,
            (event_type, email, provider_id, detail, time.time()),
        )
        con.commit()
        return int(cur.lastrowid)
    finally:
        con.close()


def claim_cron_run(job: str, period_key: str, *, stale_after: float = 1800) -> dict[str, Any]:
    """Atomically claim a live cron slot. Returns skipped=True if already running or done."""
    now = time.time()
    con = _connect()
    try:
        con.execute("BEGIN IMMEDIATE")
        row = con.execute(
            """
            SELECT * FROM cron_runs
            WHERE job = ? AND period_key = ? AND dry_run = 0 AND status IN ('running', 'ok')
            ORDER BY id DESC LIMIT 1
            """,
            (job, period_key),
        ).fetchone()
        if row and row["status"] == "ok":
            con.execute("COMMIT")
            return {
                "claimed": False,
                "skipped": True,
                "reason": "already_ran",
                "run_id": row["id"],
                "status": row["status"],
            }
        if row and row["status"] == "running":
            started = float(row["started_at"] or 0)
            if now - started < stale_after:
                con.execute("COMMIT")
                return {
                    "claimed": False,
                    "skipped": True,
                    "reason": "already_running",
                    "run_id": row["id"],
                    "status": row["status"],
                }
            con.execute(
                "UPDATE cron_runs SET status = 'error', detail = ?, finished_at = ? WHERE id = ?",
                ("stale_lock", now, row["id"]),
            )
        try:
            cur = con.execute(
                """
                INSERT INTO cron_runs (job, period_key, status, dry_run, started_at)
                VALUES (?, ?, 'running', 0, ?)
                """,
                (job, period_key, now),
            )
        except sqlite3.IntegrityError:
            con.execute("COMMIT")
            return {"claimed": False, "skipped": True, "reason": "already_ran"}
        run_id = int(cur.lastrowid)
        con.execute("COMMIT")
        return {"claimed": True, "skipped": False, "run_id": run_id}
    except Exception:
        try:
            con.execute("ROLLBACK")
        except sqlite3.Error:
            pass
        raise
    finally:
        con.close()


def finish_cron_run(run_id: int, *, status: str, detail: str | None = None) -> None:
    con = _connect()
    try:
        con.execute(
            "UPDATE cron_runs SET status = ?, detail = ?, finished_at = ? WHERE id = ?",
            (status, detail, time.time(), int(run_id)),
        )
        con.commit()
    finally:
        con.close()


def record_cron_dry_run(job: str, period_key: str, detail: str | None = None) -> int:
    now = time.time()
    con = _connect()
    try:
        cur = con.execute(
            """
            INSERT INTO cron_runs (job, period_key, status, dry_run, detail, started_at, finished_at)
            VALUES (?, ?, 'preview', 1, ?, ?, ?)
            """,
            (job, period_key, detail, now, now),
        )
        con.commit()
        return int(cur.lastrowid)
    finally:
        con.close()


def list_cron_runs(limit: int = 20) -> list[dict[str, Any]]:
    con = _connect()
    try:
        rows = con.execute(
            """
            SELECT * FROM cron_runs
            ORDER BY id DESC
            LIMIT ?
            """,
            (max(1, min(int(limit), 100)),),
        ).fetchall()
    finally:
        con.close()
    return [
        {
            "id": row["id"],
            "job": row["job"],
            "period_key": row["period_key"],
            "status": row["status"],
            "dry_run": bool(row["dry_run"]),
            "detail": row["detail"],
            "started_at": row["started_at"],
            "finished_at": row["finished_at"],
        }
        for row in rows
    ]


def last_cron_run(job: str, *, live_only: bool = True) -> dict[str, Any] | None:
    con = _connect()
    try:
        if live_only:
            row = con.execute(
                """
                SELECT * FROM cron_runs
                WHERE job = ? AND dry_run = 0
                ORDER BY id DESC LIMIT 1
                """,
                (job,),
            ).fetchone()
        else:
            row = con.execute(
                "SELECT * FROM cron_runs WHERE job = ? ORDER BY id DESC LIMIT 1",
                (job,),
            ).fetchone()
    finally:
        con.close()
    if not row:
        return None
    return {
        "id": row["id"],
        "job": row["job"],
        "period_key": row["period_key"],
        "status": row["status"],
        "dry_run": bool(row["dry_run"]),
        "detail": row["detail"],
        "started_at": row["started_at"],
        "finished_at": row["finished_at"],
    }


def recap_already_sent(loan_officer_id: int, kind: str, period_key: str) -> bool:
    con = _connect()
    try:
        row = con.execute(
            """
            SELECT id FROM lo_notification_log
            WHERE loan_officer_id = ? AND kind = ? AND period_key = ?
              AND dry_run = 0 AND status = 'sent'
            ORDER BY id DESC LIMIT 1
            """,
            (int(loan_officer_id), kind, period_key),
        ).fetchone()
    finally:
        con.close()
    return row is not None


def _mark_seeded_demo_homeowners() -> None:
    from .seed import DEMO_EMAILS, DEMO_PROPERTY_KEYS, DEMO_TOKENS

    if _db_path is None:
        return
    con = _connect()
    try:
        tokens = tuple(DEMO_TOKENS)
        emails = tuple(DEMO_EMAILS)
        keys = tuple(DEMO_PROPERTY_KEYS)
        con.execute(
            f"""
            UPDATE hw_homeowners
            SET is_demo = 1
            WHERE token IN ({",".join("?" for _ in tokens)})
               OR lower(email) IN ({",".join("?" for _ in emails)})
               OR property_key IN ({",".join("?" for _ in keys)})
            """,
            (*tokens, *emails, *keys),
        )
        con.commit()
    finally:
        con.close()


def _seed_homeowners() -> None:
    from .seed import HOMEOWNERS

    officer_id = default_loan_officer_id()
    for homeowner in HOMEOWNERS:
        existing = get_homeowner_record(homeowner["token"])
        if existing:
            continue
        record = dict(homeowner)
        record.setdefault("loan_officer_id", officer_id)
        record.setdefault("opted_in_at", time.time())
        record["is_demo"] = True
        save_homeowner(record)
    _mark_seeded_demo_homeowners()


def _upgrades_list(raw: Any) -> list[str]:
    payload = _decode_payload(raw) if isinstance(raw, str) else raw
    if not isinstance(payload, list):
        return []
    out = []
    for item in payload:
        text = str(item or "").strip()
        if text and text not in out:
            out.append(text)
    return out


def get_value_tune(token: str) -> dict[str, Any] | None:
    if _db_path is None or not token:
        return None
    con = _connect()
    try:
        row = con.execute(
            "SELECT token, tuned_value, vote, upgrades, updated_at FROM hw_value_tunes WHERE token = ?",
            (token,),
        ).fetchone()
    except sqlite3.Error:
        return None
    finally:
        con.close()
    if not row:
        return None
    return {
        "token": row["token"],
        "tuned_value": float(row["tuned_value"]) if row["tuned_value"] not in (None, "") else None,
        "vote": row["vote"] or None,
        "upgrades": _upgrades_list(row["upgrades"]),
        "updated_at": float(row["updated_at"] or 0),
    }


def save_value_tune(
    token: str,
    *,
    tuned_value: float | None,
    vote: str | None,
    upgrades: list[str] | None = None,
) -> dict[str, Any]:
    now = time.time()
    con = _connect()
    try:
        con.execute(
            """
            INSERT INTO hw_value_tunes (token, tuned_value, vote, upgrades, updated_at)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(token) DO UPDATE SET
                tuned_value = excluded.tuned_value,
                vote = excluded.vote,
                upgrades = excluded.upgrades,
                updated_at = excluded.updated_at
            """,
            (
                token,
                float(tuned_value) if tuned_value not in (None, "") else None,
                vote,
                json.dumps(list(upgrades or [])),
                now,
            ),
        )
        con.commit()
    finally:
        con.close()
    saved = get_value_tune(token)
    if saved is None:
        raise RuntimeError("value tune save failed")
    return saved


def clear_value_tune(token: str) -> None:
    if _db_path is None or not token:
        return
    con = _connect()
    try:
        con.execute("DELETE FROM hw_value_tunes WHERE token = ?", (token,))
        con.commit()
    finally:
        con.close()


def get_pmi_pref(token: str) -> bool | None:
    if _db_path is None or not token:
        return None
    con = _connect()
    try:
        row = con.execute(
            "SELECT pays_pmi FROM hw_pmi_prefs WHERE token = ?",
            (token,),
        ).fetchone()
    except sqlite3.Error:
        return None
    finally:
        con.close()
    if not row or row["pays_pmi"] is None:
        return None
    return bool(row["pays_pmi"])


def save_pmi_pref(token: str, pays_pmi: bool | None) -> bool | None:
    now = time.time()
    con = _connect()
    try:
        if pays_pmi is None:
            con.execute("DELETE FROM hw_pmi_prefs WHERE token = ?", (token,))
        else:
            con.execute(
                """
                INSERT INTO hw_pmi_prefs (token, pays_pmi, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(token) DO UPDATE SET
                    pays_pmi = excluded.pays_pmi,
                    updated_at = excluded.updated_at
                """,
                (token, 1 if pays_pmi else 0, now),
            )
        con.commit()
    finally:
        con.close()
    return get_pmi_pref(token)


def save_checkin(token: str, intent: str) -> dict[str, Any]:
    now = time.time()
    con = _connect()
    try:
        cur = con.execute(
            "INSERT INTO hw_checkins (token, intent, ts) VALUES (?, ?, ?)",
            (token, intent, now),
        )
        con.commit()
        checkin_id = int(cur.lastrowid)
    finally:
        con.close()
    return {"id": checkin_id, "token": token, "intent": intent, "ts": now}


def latest_checkin(token: str) -> dict[str, Any] | None:
    if _db_path is None or not token:
        return None
    con = _connect()
    try:
        row = con.execute(
            "SELECT id, token, intent, ts FROM hw_checkins WHERE token = ? ORDER BY id DESC LIMIT 1",
            (token,),
        ).fetchone()
    except sqlite3.Error:
        return None
    finally:
        con.close()
    if not row:
        return None
    return {"id": row["id"], "token": row["token"], "intent": row["intent"], "ts": float(row["ts"])}


def save_homeowner_message(token: str, topic: str, note: str) -> dict[str, Any]:
    now = time.time()
    con = _connect()
    try:
        cur = con.execute(
            "INSERT INTO hw_messages (token, topic, note, ts) VALUES (?, ?, ?, ?)",
            (token, topic, note, now),
        )
        con.commit()
        message_id = int(cur.lastrowid)
    finally:
        con.close()
    return {"id": message_id, "token": token, "topic": topic, "note": note, "ts": now}


def latest_homeowner_message(token: str) -> dict[str, Any] | None:
    if _db_path is None or not token:
        return None
    con = _connect()
    try:
        row = con.execute(
            "SELECT id, token, topic, note, ts FROM hw_messages WHERE token = ? ORDER BY id DESC LIMIT 1",
            (token,),
        ).fetchone()
    except sqlite3.Error:
        return None
    finally:
        con.close()
    if not row:
        return None
    return {
        "id": row["id"],
        "token": row["token"],
        "topic": row["topic"],
        "note": row["note"],
        "ts": float(row["ts"]),
    }


def save_referral(token: str, referred_by_token: str) -> dict[str, Any] | None:
    if not token or not referred_by_token or token == referred_by_token:
        return None
    now = time.time()
    con = _connect()
    try:
        con.execute(
            """
            INSERT INTO hw_referrals (token, referred_by_token, ts)
            VALUES (?, ?, ?)
            ON CONFLICT(token) DO UPDATE SET
                referred_by_token = excluded.referred_by_token,
                ts = excluded.ts
            """,
            (token, referred_by_token, now),
        )
        con.commit()
    finally:
        con.close()
    return get_referral(token)


def get_referral(token: str) -> dict[str, Any] | None:
    if _db_path is None or not token:
        return None
    con = _connect()
    try:
        row = con.execute(
            "SELECT token, referred_by_token, ts FROM hw_referrals WHERE token = ?",
            (token,),
        ).fetchone()
    except sqlite3.Error:
        return None
    finally:
        con.close()
    if not row:
        return None
    return {
        "token": row["token"],
        "referred_by_token": row["referred_by_token"],
        "ts": float(row["ts"]),
    }


def reset_tables() -> None:
    """Test helper. Clears HomeWorth cache and engagement rows only."""
    con = _connect()
    try:
        con.execute("DELETE FROM hw_valuations")
        con.execute("DELETE FROM hw_pulls")
        con.execute("DELETE FROM hw_engagement")
        con.execute("DELETE FROM hw_comps")
        con.execute("DELETE FROM api_usage_log")
        con.execute("DELETE FROM digest_sends")
        con.execute("DELETE FROM lo_notification_log")
        con.execute("DELETE FROM intro_sends")
        con.execute("DELETE FROM hw_rate_cache")
        con.execute("DELETE FROM hw_zip_markets")
        con.execute("DELETE FROM hw_value_tunes")
        con.execute("DELETE FROM hw_pmi_prefs")
        con.execute("DELETE FROM hw_checkins")
        con.execute("DELETE FROM hw_messages")
        con.execute("DELETE FROM hw_referrals")
        con.execute("DELETE FROM cron_runs")
        con.execute("DELETE FROM email_webhook_log")
        con.execute("DELETE FROM hw_avm_snapshots")
        con.execute("DELETE FROM market_pulse_sends")
        con.execute("DELETE FROM hw_visitor_alerts")
        con.execute(
            """
            UPDATE hw_homeowners
            SET email_suppressed = 0, suppressed_reason = NULL, suppressed_at = NULL
            """
        )
        con.execute(
            "DELETE FROM hw_homeowners WHERE scenario IN ('imported', 'prospect', 'optin') OR scenario IS NULL"
        )
        default_email = DEFAULT_LOAN_OFFICER["email"]
        con.execute("DELETE FROM loan_officers WHERE lower(email) != lower(?)", (default_email,))
        con.execute(
            """
            UPDATE loan_officers SET
                name = ?,
                phone = ?,
                instant_alerts_enabled = 1,
                daily_recap_enabled = 1,
                weekly_recap_enabled = 1
            WHERE lower(email) = lower(?)
            """,
            (DEFAULT_LOAN_OFFICER["name"], DEFAULT_LOAN_OFFICER["phone"], default_email),
        )
        con.commit()
    finally:
        con.close()
    _seed_default_loan_officer()
    officer_id = default_loan_officer_id()
    if officer_id:
        con = _connect()
        try:
            con.execute("UPDATE hw_homeowners SET loan_officer_id = ?", (officer_id,))
            con.commit()
        finally:
            con.close()
    _seed_homeowners()
