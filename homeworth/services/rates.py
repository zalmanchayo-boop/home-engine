"""Public weekly mortgage benchmarks for HomeWorth illustrations.

Freddie Mac PMMS figures are read from FRED CSV endpoints that need no API key.
Results are cached in SQLite for 24 hours so dashboard opens do not refetch.
A stale cache or the last on-file settings are used if the upstream feed is down.
"""
from __future__ import annotations

import time
from datetime import datetime, timezone
from typing import Any, Callable

import httpx

from ..store import get_rate_cache, save_rate_cache

HttpGet = Callable[..., Any]

FRED_30_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=MORTGAGE30US"
FRED_15_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=MORTGAGE15US"
PMMS_URL = "https://www.freddiemac.com/pmms/docs/PMMS_history.csv"
TTL_SECONDS = 24 * 3600
ARM_SPREAD = 0.50
FIFTEEN_FALLBACK_SPREAD = 0.60
CACHE_KEY = "pmms_weekly"

_http_get: HttpGet | None = None
_memory: dict[str, Any] | None = None


def set_http_get(getter: HttpGet | None) -> None:
    """Test helper. Pass a fake getter, or None to restore httpx."""
    global _http_get
    _http_get = getter


def reset_rate_memory() -> None:
    global _memory
    _memory = None


def _getter() -> HttpGet:
    return _http_get or httpx.get


def _parse_fred_csv(text: str) -> tuple[float, str]:
    lines = [line.strip() for line in (text or "").splitlines() if line.strip()]
    if len(lines) < 2:
        raise ValueError("FRED CSV had no rows")
    for line in reversed(lines[1:]):
        parts = [part.strip() for part in line.split(",")]
        if len(parts) < 2:
            continue
        stamp, raw = parts[0], parts[1]
        if raw in {"", "."}:
            continue
        datetime.strptime(stamp[:10], "%Y-%m-%d")
        return float(raw), stamp[:10]
    raise ValueError("FRED CSV had no numeric observation")


def _parse_pmms_history(text: str) -> dict[str, Any]:
    rows = [line for line in (text or "").splitlines() if line.strip()]
    if len(rows) < 2:
        raise ValueError("PMMS history had no rows")
    header = [cell.strip().lower() for cell in rows[0].split(",")]
    idx30 = header.index("pmms30")
    idx15 = header.index("pmms15") if "pmms15" in header else None
    idx51 = header.index("pmms51") if "pmms51" in header else None
    for line in reversed(rows[1:]):
        cells = [cell.strip() for cell in line.split(",")]
        if len(cells) <= idx30 or not cells[idx30]:
            continue
        month, day, year = cells[0].split("/")
        as_of = f"{int(year):04d}-{int(month):02d}-{int(day):02d}"
        payload = {"rate_30": float(cells[idx30]), "as_of": as_of, "source_feed": "pmms"}
        if idx15 is not None and len(cells) > idx15 and cells[idx15]:
            payload["rate_15"] = float(cells[idx15])
        if idx51 is not None and len(cells) > idx51 and cells[idx51]:
            payload["rate_arm"] = float(cells[idx51])
            payload["arm_source"] = "pmms"
        return payload
    raise ValueError("PMMS history had no 30-year observation")


def _fetch_live(http_get: HttpGet | None = None) -> dict[str, Any]:
    getter = http_get or _getter()
    rate_30 = as_of = None
    rate_15 = None
    try:
        response = getter(FRED_30_URL, timeout=4, follow_redirects=True)
        response.raise_for_status()
        rate_30, as_of = _parse_fred_csv(response.text)
    except Exception:
        rate_30 = as_of = None
    try:
        response = getter(FRED_15_URL, timeout=4, follow_redirects=True)
        response.raise_for_status()
        rate_15, as_of_15 = _parse_fred_csv(response.text)
        as_of = as_of or as_of_15
    except Exception:
        rate_15 = None
    arm = None
    arm_source = ""
    if rate_30 is None or rate_15 is None:
        try:
            response = getter(PMMS_URL, timeout=4, follow_redirects=True)
            response.raise_for_status()
            pmms = _parse_pmms_history(response.text)
            rate_30 = rate_30 if rate_30 is not None else pmms.get("rate_30")
            rate_15 = rate_15 if rate_15 is not None else pmms.get("rate_15")
            as_of = as_of or pmms.get("as_of")
            if pmms.get("rate_arm") is not None:
                arm = float(pmms["rate_arm"])
                arm_source = "pmms"
        except Exception:
            pass
    if rate_30 is None:
        raise RuntimeError("No public 30-year mortgage benchmark available")
    if rate_15 is None:
        rate_15 = max(float(rate_30) - FIFTEEN_FALLBACK_SPREAD, 2.5)
    if arm is None:
        arm = max(float(rate_30) - ARM_SPREAD, 2.5)
        arm_source = "spread"
    as_of = as_of or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return {
        "rate_30": round(float(rate_30), 3),
        "rate_15": round(float(rate_15), 3),
        "rate_arm": round(float(arm), 3),
        "as_of": as_of,
        "arm_source": arm_source,
        "source": _source_label(as_of, arm_source),
        "fetched_at": time.time(),
        "stale": False,
        "fallback": False,
    }


def _source_label(as_of: str, arm_source: str) -> str:
    week = _pretty_date(as_of)
    label = f"Freddie Mac PMMS weekly average, week of {week}"
    if arm_source == "spread":
        label += ". 5/1 ARM illustrated from the 30-year average"
    return label


def _pretty_date(iso: str) -> str:
    try:
        return datetime.strptime(str(iso)[:10], "%Y-%m-%d").strftime("%b %-d, %Y")
    except Exception:
        return str(iso or "")


def _from_settings(settings: dict | None) -> dict[str, Any]:
    settings = settings or {}
    try:
        rate_30 = float(settings.get("national_rate") or 6.30)
    except (TypeError, ValueError):
        rate_30 = 6.30
    as_of = str(settings.get("national_asof") or settings.get("rate_date") or "")[:10]
    rate_15 = max(rate_30 - FIFTEEN_FALLBACK_SPREAD, 2.5)
    rate_arm = max(rate_30 - ARM_SPREAD, 2.5)
    source = str(settings.get("national_source") or "Mortgage benchmark on file")
    if as_of:
        source = f"{source} · as of {_pretty_date(as_of)}"
    return {
        "rate_30": round(rate_30, 3),
        "rate_15": round(rate_15, 3),
        "rate_arm": round(rate_arm, 3),
        "as_of": as_of,
        "arm_source": "spread",
        "source": source,
        "fetched_at": 0.0,
        "stale": True,
        "fallback": True,
    }


def current_mortgage_rates(
    settings: dict | None = None,
    *,
    http_get: HttpGet | None = None,
    now: float | None = None,
    force: bool = False,
) -> dict[str, Any]:
    """Return cached weekly benchmarks, refreshing at most once per day."""
    global _memory
    now = time.time() if now is None else float(now)
    if _memory and not force and now - float(_memory.get("fetched_at") or 0) < TTL_SECONDS:
        fresh = dict(_memory)
        fresh["stale"] = False
        fresh["fallback"] = False
        return fresh
    cached = get_rate_cache(CACHE_KEY)
    if cached and not force and now - float(cached.get("fetched_at") or 0) < TTL_SECONDS:
        cached = dict(cached)
        cached["stale"] = False
        cached["fallback"] = False
        _memory = cached
        return cached
    try:
        live = _fetch_live(http_get=http_get)
        save_rate_cache(CACHE_KEY, live)
        _memory = live
        return live
    except Exception:
        if cached:
            stale = dict(cached)
            stale["stale"] = True
            stale["fallback"] = False
            return stale
        return _from_settings(settings)


def dashboard_settings(settings: dict | None = None, **kwargs) -> dict[str, Any]:
    """Copy engine settings and overlay live HomeWorth benchmark rates."""
    merged = dict(settings or {})
    rates = current_mortgage_rates(merged, **kwargs)
    merged["national_rate"] = str(rates["rate_30"])
    merged["national_source"] = rates["source"]
    merged["national_asof"] = rates.get("as_of") or ""
    merged["rate_15"] = str(rates["rate_15"])
    merged["rate_arm"] = str(rates["rate_arm"])
    merged["arm_source"] = rates.get("arm_source") or "spread"
    merged["rates_fallback"] = "1" if rates.get("fallback") else "0"
    merged["rates_stale"] = "1" if rates.get("stale") else "0"
    return merged
