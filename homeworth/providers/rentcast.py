"""RentCast AVM + sold comps. One GET returns value, range, and comparables."""
from __future__ import annotations

import re
from datetime import datetime
from typing import Any, Callable, Optional
import httpx

from providers.base import PropertyValuation

from ..config import rentcast_api_key, rentcast_configured

AVM_URL = "https://api.rentcast.io/v1/avm/value"
COMP_COUNT = 6
HttpGet = Callable[..., Any]


def public_listing_url(address: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9]+", "-", (address or "").strip()).strip("-")
    if not slug:
        return ""
    return f"https://www.zillow.com/homes/{slug}_rb/"


def client_listing_url(comp: dict) -> str:
    url = str(comp.get("listing_url") or "").strip()
    lowered = url.lower()
    if "zillow.com/" in lowered or ("redfin.com/" in lowered and "/home/" in lowered):
        return url
    if "realtor.com/" in lowered and (
        "realestateandhomes-detail" in lowered or "/homedetails/" in lowered
    ):
        return url
    return public_listing_url(str(comp.get("address") or ""))


def _iso_date(value: Any) -> str:
    text = str(value or "").strip()
    if not text:
        return ""
    if "T" in text:
        text = text.split("T", 1)[0]
    try:
        datetime.strptime(text[:10], "%Y-%m-%d")
        return text[:10]
    except ValueError:
        return ""


def _listing_url(address: str) -> str:
    return public_listing_url(address)


def _sold_date_from_raw(raw: dict, *, fallback_date: str = "") -> tuple[str, str]:
    sale = _iso_date(raw.get("lastSaleDate")) or _iso_date(raw.get("soldDate")) or _iso_date(raw.get("sold_date"))
    if sale:
        return sale, "rentcast"
    listed = (
        _iso_date(raw.get("removedDate"))
        or _iso_date(raw.get("lastSeenDate"))
        or _iso_date(raw.get("listedDate"))
    )
    if listed:
        return listed, "rentcast"
    if fallback_date:
        return fallback_date, ""
    return "", ""


def normalize_comp(raw: dict, *, fallback_date: str = "") -> dict:
    address = (
        raw.get("formattedAddress")
        or raw.get("addressLine1")
        or raw.get("address")
        or ""
    )
    city_bits = [raw.get("city"), raw.get("state"), raw.get("zipCode") or raw.get("zip")]
    city = ", ".join(str(bit) for bit in city_bits[:2] if bit)
    if city_bits[2]:
        city = f"{city} {city_bits[2]}".strip()
    sold_date, sold_date_source = _sold_date_from_raw(raw, fallback_date=fallback_date)
    listed_date = _iso_date(raw.get("listedDate") or raw.get("listed_date"))
    days_on_market = raw.get("daysOnMarket", raw.get("days_on_market"))
    if days_on_market in (None, "") and listed_date and sold_date:
        try:
            days_on_market = (
                datetime.strptime(sold_date[:10], "%Y-%m-%d") - datetime.strptime(listed_date[:10], "%Y-%m-%d")
            ).days
        except ValueError:
            days_on_market = None
    photo = raw.get("photo_url") or raw.get("photoUrl") or ""
    status = str(raw.get("listing_status") or raw.get("status") or "").strip()
    return {
        "address": address,
        "city": city or (raw.get("city") or ""),
        "neighborhood": raw.get("neighborhood") or raw.get("city") or "",
        "sold_price": float(raw.get("price") or raw.get("sold_price") or 0),
        "sold_date": sold_date,
        "sold_date_source": sold_date_source,
        "listed_date": listed_date,
        "days_on_market": days_on_market,
        "listing_status": status,
        "beds": raw.get("bedrooms", raw.get("beds")),
        "baths": raw.get("bathrooms", raw.get("baths")),
        "sqft": raw.get("squareFootage", raw.get("sqft")),
        "distance_miles": raw.get("distance", raw.get("distance_miles")),
        "photo_url": photo,
        "photo_src": photo,
        "listing_url": client_listing_url({"listing_url": raw.get("listing_url"), "address": address}),
        "source": raw.get("source") or "RentCast",
        "lat": raw.get("latitude", raw.get("lat")),
        "lon": raw.get("longitude", raw.get("lon")),
    }


def parse_avm(payload: dict, *, property_key: str, address: str) -> Optional[PropertyValuation]:
    if not isinstance(payload, dict):
        return None
    value = payload.get("price", payload.get("value"))
    if value in (None, ""):
        return None
    low = payload.get("priceRangeLow", payload.get("valueRangeLow", value))
    high = payload.get("priceRangeHigh", payload.get("valueRangeHigh", value))
    subject = payload.get("subjectProperty") or {}
    formatted = subject.get("formattedAddress") or address
    comps = [
        normalize_comp(item)
        for item in (payload.get("comparables") or [])
        if isinstance(item, dict)
    ]
    estimate = PropertyValuation(
        property_key=property_key,
        address=formatted or address,
        value=float(value),
        value_low=float(low or value),
        value_high=float(high or value),
        source="rentcast",
        confidence="avm",
    )
    estimate.comps = comps  # type: ignore[attr-defined]
    return estimate


def fetch_avm(
    address: str,
    *,
    api_key: str | None = None,
    comp_count: int = COMP_COUNT,
    http_get: HttpGet | None = None,
    timeout: float = 20.0,
) -> dict:
    key = (api_key if api_key is not None else rentcast_api_key()).strip()
    if not key:
        raise RuntimeError("RENTCAST_API_KEY is not configured")
    getter = http_get or httpx.get
    response = getter(
        AVM_URL,
        params={"address": address, "compCount": int(comp_count)},
        headers={"Accept": "application/json", "X-Api-Key": key},
        timeout=timeout,
    )
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, dict):
        raise ValueError("RentCast AVM response was not an object")
    return payload


class RentCastValuationProvider:
    """Live AVM with a demo/sample fallback so dashboards never hard-fail."""

    def __init__(self, fallback=None, *, http_get: HttpGet | None = None):
        self.fallback = fallback
        self.http_get = http_get
        self.value_calls = 0
        self.live_calls = 0
        self.last_usage = None

    def estimate_value(self, *, property_key: str, address: Optional[str] = None):
        self.value_calls += 1
        self.last_usage = None
        addr = (address or "").strip()
        if rentcast_configured() and addr:
            try:
                payload = fetch_avm(addr, http_get=self.http_get)
                self.live_calls += 1
                parsed = parse_avm(payload, property_key=property_key, address=addr)
                if parsed is not None:
                    self.last_usage = {
                        "provider": "rentcast",
                        "endpoint": "avm/value",
                        "property_key": property_key,
                        "address": addr,
                        "status": "ok",
                        "http_status": 200,
                    }
                    return parsed
                self.last_usage = {
                    "provider": "rentcast",
                    "endpoint": "avm/value",
                    "property_key": property_key,
                    "address": addr,
                    "status": "error",
                    "http_status": 200,
                    "detail": "AVM payload missing price",
                }
            except Exception as exc:
                self.live_calls += 1
                status_code = getattr(getattr(exc, "response", None), "status_code", None)
                self.last_usage = {
                    "provider": "rentcast",
                    "endpoint": "avm/value",
                    "property_key": property_key,
                    "address": addr,
                    "status": "error",
                    "http_status": status_code,
                    "detail": str(exc)[:240],
                }
        if self.fallback is not None:
            estimate = self.fallback.estimate_value(property_key=property_key, address=address)
            if estimate is not None:
                return estimate
        return _purchase_fallback(property_key, addr)


def _purchase_fallback(property_key: str, address: str):
    from ..seed import get_homeowner_by_property

    homeowner = get_homeowner_by_property(property_key)
    if not homeowner:
        return None
    price = float(homeowner.get("purchase_price") or 0)
    if price <= 0:
        price = 500_000
    return PropertyValuation(
        property_key=property_key,
        address=address or "",
        value=price,
        value_low=round(price * 0.95),
        value_high=round(price * 1.05),
        source="fallback",
        confidence="purchase-price",
    )
