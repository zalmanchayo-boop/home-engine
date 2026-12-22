"""ZIP market pulse from cached comps, with optional RentCast market stats.

A dashboard open already spends one RentCast AVM request. Market stats are
fetched only when HOMEWORTH_RENTCAST_MARKET_STATS is on, and then at most once
per ZIP per 30 days. Repeat page loads always read SQLite.
"""
from __future__ import annotations

import statistics
import time
from datetime import datetime
from typing import Any, Callable

import httpx

from ..config import env, rentcast_api_key, rentcast_configured
from ..fmt import compact_money, money
from ..store import get_zip_market, log_api_usage, save_zip_market

HttpGet = Callable[..., Any]

MARKETS_URL = "https://api.rentcast.io/v1/markets"
CACHE_SECONDS = 30 * 24 * 3600


def market_stats_enabled() -> bool:
    return env("HOMEWORTH_RENTCAST_MARKET_STATS").lower() in {"1", "true", "yes"}


def _median(values: list[float]) -> float | None:
    clean = [float(value) for value in values if value not in (None, "") and float(value) > 0]
    if not clean:
        return None
    return float(statistics.median(clean))


def _ppsf(comp: dict) -> float | None:
    price = float(comp.get("sold_price") or 0)
    sqft = float(comp.get("sqft") or 0)
    if price > 0 and sqft > 0:
        return price / sqft
    return None


def _days_on_market(comp: dict) -> float | None:
    raw = comp.get("days_on_market")
    if raw not in (None, ""):
        try:
            days = float(raw)
            if days >= 0:
                return days
        except (TypeError, ValueError):
            pass
    listed = str(comp.get("listed_date") or "")[:10]
    ended = str(comp.get("sold_date") or "")[:10]
    if not listed or not ended:
        return None
    try:
        start = datetime.strptime(listed, "%Y-%m-%d")
        stop = datetime.strptime(ended, "%Y-%m-%d")
    except ValueError:
        return None
    days = (stop - start).days
    return float(days) if days >= 0 else None


def stats_from_comps(comps: list[dict]) -> dict[str, Any]:
    prices = [float(comp.get("sold_price") or 0) for comp in comps]
    ppsf_values = [value for value in (_ppsf(comp) for comp in comps) if value]
    dom_values = [value for value in (_days_on_market(comp) for comp in comps) if value is not None]
    return {
        "comp_count": len([price for price in prices if price > 0]),
        "median_price": _median(prices),
        "median_ppsf": _median(ppsf_values),
        "median_dom": _median(dom_values),
        "listing_count": len(comps),
    }


def parse_market_payload(payload: dict, zip_code: str) -> dict[str, Any] | None:
    if not isinstance(payload, dict):
        return None
    sale = payload.get("saleData") or {}
    if not isinstance(sale, dict) or not sale:
        return None
    as_of = str(sale.get("lastUpdatedDate") or "")[:10]
    return {
        "zip": zip_code,
        "median_price": sale.get("medianPrice") or sale.get("averagePrice"),
        "median_ppsf": sale.get("medianPricePerSquareFoot") or sale.get("averagePricePerSquareFoot"),
        "median_dom": sale.get("medianDaysOnMarket") or sale.get("averageDaysOnMarket"),
        "listing_count": sale.get("totalListings"),
        "as_of": as_of,
        "source": "rentcast_market",
        "fetched_at": time.time(),
    }


def fetch_zip_market(
    zip_code: str,
    *,
    http_get: HttpGet | None = None,
    api_key: str | None = None,
) -> dict[str, Any] | None:
    key = (api_key if api_key is not None else rentcast_api_key()).strip()
    if not key or not zip_code:
        return None
    getter = http_get or httpx.get
    response = getter(
        MARKETS_URL,
        params={"zipCode": zip_code, "dataType": "Sale", "historyRange": 1},
        headers={"Accept": "application/json", "X-Api-Key": key},
        timeout=12,
    )
    status = getattr(response, "status_code", None)
    try:
        response.raise_for_status()
        parsed = parse_market_payload(response.json(), zip_code)
        log_api_usage(
            provider="rentcast",
            endpoint="markets",
            address=zip_code,
            status="ok" if parsed else "error",
            http_status=status or 200,
            detail="" if parsed else "market payload missing saleData",
        )
        return parsed
    except Exception as exc:
        log_api_usage(
            provider="rentcast",
            endpoint="markets",
            address=zip_code,
            status="error",
            http_status=getattr(getattr(exc, "response", None), "status_code", status),
            detail=str(exc)[:240],
        )
        return None


def cached_or_fetch_zip_market(
    zip_code: str,
    *,
    http_get: HttpGet | None = None,
    now: float | None = None,
) -> dict[str, Any] | None:
    zip_code = str(zip_code or "").strip()
    if not zip_code:
        return None
    now = time.time() if now is None else float(now)
    cached = get_zip_market(zip_code)
    if cached and now - float(cached.get("fetched_at") or 0) < CACHE_SECONDS:
        return cached
    if not market_stats_enabled() or not rentcast_configured():
        return cached
    fetched = fetch_zip_market(zip_code, http_get=http_get)
    if fetched:
        save_zip_market(zip_code, fetched)
        return fetched
    return cached


def _compare_line(home_value: float, median_price: float | None) -> str:
    if not home_value or not median_price:
        return ""
    delta = home_value - median_price
    if abs(delta) < max(median_price * 0.03, 5000):
        return "This estimate sits close to that nearby median."
    if delta > 0:
        return f"This estimate is about {money(delta)} above that nearby median."
    return f"This estimate is about {money(abs(delta))} below that nearby median."


def zip_pulse(
    homeowner: dict,
    valuation,
    comps: list[dict] | None = None,
    *,
    http_get: HttpGet | None = None,
) -> dict[str, Any]:
    zip_code = str(homeowner.get("zip") or "").strip()
    comps = list(comps or [])
    derived = stats_from_comps(comps)
    market = cached_or_fetch_zip_market(zip_code, http_get=http_get)
    home_value = float(getattr(valuation, "value", 0) or 0)
    month_label = datetime.now().strftime("%B %Y")

    median_price = derived.get("median_price")
    median_ppsf = derived.get("median_ppsf")
    median_dom = derived.get("median_dom")
    listing_count = derived.get("comp_count") or 0
    source_note = (
        f"Figures above are calculated from {listing_count} nearby sale"
        f"{'' if listing_count == 1 else 's'} cached for this {month_label} report."
        if listing_count
        else f"Nearby sales for {zip_code} are not cached yet. The figures above use this home's current estimate."
    )
    if market and market.get("median_price"):
        median_price = float(market["median_price"])
        if market.get("median_ppsf") not in (None, ""):
            median_ppsf = float(market["median_ppsf"])
        if market.get("median_dom") not in (None, ""):
            median_dom = float(market["median_dom"])
        if market.get("listing_count") not in (None, ""):
            listing_count = int(market["listing_count"])
        as_of = market.get("as_of") or ""
        source_note = (
            f"ZIP listing stats for {zip_code}"
            + (f", updated {as_of}" if as_of else "")
            + ". Nearby sales from this report are listed on the dashboard."
        )

    if median_price and median_ppsf:
        headline = f"{zip_code} median {compact_money(median_price)} · {money(median_ppsf)}/sqft"
    elif median_price:
        headline = f"{zip_code} median nearby sale {compact_money(median_price)}"
    elif home_value:
        headline = f"{zip_code} · this home estimated at {compact_money(home_value)}"
    else:
        headline = f"{zip_code} market snapshot"

    details = []
    if median_price:
        details.append({"label": "Median price", "value": money(median_price)})
    if median_ppsf:
        details.append({"label": "Price per sq ft", "value": f"{money(median_ppsf)}/sqft"})
    if listing_count:
        details.append({"label": "Sales / listings", "value": str(int(listing_count))})
    if median_dom is not None:
        details.append({"label": "Days on market", "value": f"{int(round(median_dom))} days"})
    if home_value:
        details.append({"label": "This estimate", "value": money(home_value)})

    summary_bits = [source_note]
    compare = _compare_line(home_value, median_price if isinstance(median_price, (int, float)) else None)
    if compare:
        summary_bits.append(compare)
    summary_bits.append("Estimates only. Not an appraisal or a commitment to lend.")

    return {
        "zip": zip_code,
        "headline": headline,
        "details": details,
        "summary": " ".join(summary_bits),
        "median_price": median_price,
        "median_ppsf": median_ppsf,
        "median_dom": median_dom,
        "listing_count": listing_count,
        "source": "rentcast_market" if market and market.get("median_price") else "cached_comps",
    }
