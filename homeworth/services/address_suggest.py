"""US address suggestions for the HomeWorth opt-in flow.

Uses Photon (OpenStreetMap) as the zero-key typeahead, then the US Census
geocoder if Photon is unreachable. Failures return an empty list so people
can still type an address by hand.
"""
from __future__ import annotations

import re
import threading
import time
from typing import Any, Callable

import httpx

HttpGet = Callable[..., Any]

USER_AGENT = "HomeWorth/1.0 (https://home-engine.onrender.com; address-suggest)"
PHOTON_URL = "https://photon.komoot.io/api/"
CENSUS_URL = "https://geocoding.geo.census.gov/geocoder/locations/onelineaddress"
TIMEOUT_SECS = 3.0
CACHE_TTL_SECS = 600
CACHE_MAX = 256
MIN_QUERY = 4
MAX_QUERY = 120
MAX_RESULTS = 6
NYC_BOROUGHS = {"brooklyn", "queens", "bronx", "staten island", "manhattan"}
KEEP_UPPER = {"NE", "NW", "SE", "SW", "US"}

US_STATES = {
    "alabama": "AL",
    "alaska": "AK",
    "arizona": "AZ",
    "arkansas": "AR",
    "california": "CA",
    "colorado": "CO",
    "connecticut": "CT",
    "delaware": "DE",
    "district of columbia": "DC",
    "florida": "FL",
    "georgia": "GA",
    "hawaii": "HI",
    "idaho": "ID",
    "illinois": "IL",
    "indiana": "IN",
    "iowa": "IA",
    "kansas": "KS",
    "kentucky": "KY",
    "louisiana": "LA",
    "maine": "ME",
    "maryland": "MD",
    "massachusetts": "MA",
    "michigan": "MI",
    "minnesota": "MN",
    "mississippi": "MS",
    "missouri": "MO",
    "montana": "MT",
    "nebraska": "NE",
    "nevada": "NV",
    "new hampshire": "NH",
    "new jersey": "NJ",
    "new mexico": "NM",
    "new york": "NY",
    "north carolina": "NC",
    "north dakota": "ND",
    "ohio": "OH",
    "oklahoma": "OK",
    "oregon": "OR",
    "pennsylvania": "PA",
    "rhode island": "RI",
    "south carolina": "SC",
    "south dakota": "SD",
    "tennessee": "TN",
    "texas": "TX",
    "utah": "UT",
    "vermont": "VT",
    "virginia": "VA",
    "washington": "WA",
    "west virginia": "WV",
    "wisconsin": "WI",
    "wyoming": "WY",
}

_lock = threading.Lock()
_cache: dict[str, tuple[float, list[dict[str, str]]]] = {}
_hits: dict[str, list[float]] = {}
RATE_LIMIT = 40
RATE_WINDOW = 60.0


def reset_suggest_cache() -> None:
    with _lock:
        _cache.clear()
        _hits.clear()


def _http_get(url: str, **kwargs):
    return httpx.get(url, **kwargs)


def normalize_query(raw: str | None) -> str:
    text = re.sub(r"\s+", " ", (raw or "").strip())
    return text[:MAX_QUERY]


def state_abbrev(value: str | None) -> str:
    text = (value or "").strip()
    if not text:
        return ""
    if len(text) == 2 and text.isalpha():
        return text.upper()
    return US_STATES.get(text.lower(), "")


def format_us_address(*, street: str, city: str, state: str, zip_code: str = "") -> str:
    street = _clean_part(street)
    city = _clean_part(city)
    state = state_abbrev(state)
    zip_code = _zip5(zip_code)
    if not street or not city or not state:
        return ""
    if zip_code:
        return f"{street}, {city}, {state} {zip_code}"
    return f"{street}, {city}, {state}"


def suggest_addresses(
    query: str | None,
    *,
    http_get: HttpGet | None = None,
    client_ip: str = "",
) -> list[dict[str, str]]:
    q = normalize_query(query)
    if len(q) < MIN_QUERY:
        return []
    cached = _cache_get(q)
    if cached is not None:
        return cached
    if client_ip and not _rate_ok(client_ip):
        return []
    getter = http_get or _http_get
    results = _from_photon(q, getter)
    if not results:
        results = _from_census(q, getter)
    _cache_put(q, results)
    return results


def _from_photon(query: str, http_get: HttpGet) -> list[dict[str, str]]:
    try:
        response = http_get(
            PHOTON_URL,
            params={
                "q": query,
                "limit": 8,
                "lang": "en",
                "countrycode": "US",
                "layer": ["house", "street"],
            },
            headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
            timeout=TIMEOUT_SECS,
        )
        payload = response.json() if hasattr(response, "json") else {}
    except Exception:
        return []
    features = payload.get("features") if isinstance(payload, dict) else None
    if not isinstance(features, list):
        return []
    results: list[dict[str, str]] = []
    seen: set[str] = set()
    for feature in features:
        props = feature.get("properties") if isinstance(feature, dict) else None
        if not isinstance(props, dict):
            continue
        label = _photon_label(props)
        key = label.lower()
        if not label or key in seen:
            continue
        seen.add(key)
        results.append({"label": label})
        if len(results) >= MAX_RESULTS:
            break
    return results


def _from_census(query: str, http_get: HttpGet) -> list[dict[str, str]]:
    try:
        response = http_get(
            CENSUS_URL,
            params={"address": query, "benchmark": "Public_AR_Current", "format": "json"},
            headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
            timeout=TIMEOUT_SECS,
        )
        payload = response.json() if hasattr(response, "json") else {}
    except Exception:
        return []
    matches = ((payload.get("result") or {}).get("addressMatches") if isinstance(payload, dict) else None) or []
    results: list[dict[str, str]] = []
    seen: set[str] = set()
    for match in matches:
        if not isinstance(match, dict):
            continue
        label = _census_label(match)
        key = label.lower()
        if not label or key in seen:
            continue
        seen.add(key)
        results.append({"label": label})
        if len(results) >= MAX_RESULTS:
            break
    return results


def _photon_label(props: dict) -> str:
    country = str(props.get("countrycode") or props.get("country") or "").strip().upper()
    if country and country not in {"US", "USA", "UNITED STATES"}:
        return ""
    kind = str(props.get("type") or "").strip().lower()
    street = _photon_street(props)
    if not street:
        return ""
    if kind and kind not in {"house", "street"} and not props.get("housenumber"):
        return ""
    city = _photon_city(props)
    state = str(props.get("state") or "")
    zip_code = str(props.get("postcode") or "")
    return format_us_address(street=street, city=city, state=state, zip_code=zip_code)


def _photon_street(props: dict) -> str:
    number = str(props.get("housenumber") or "").strip()
    street = str(props.get("street") or "").strip()
    name = str(props.get("name") or "").strip()
    if number and street:
        return f"{number} {street}"
    if street:
        return street
    if number and name:
        return f"{number} {name}"
    return name


def _photon_city(props: dict) -> str:
    city = str(props.get("city") or "").strip()
    district = str(props.get("district") or "").strip()
    locality = str(props.get("locality") or "").strip()
    county = str(props.get("county") or "").strip()
    if city.lower() in {"new york", "new york city"} and district.lower() in NYC_BOROUGHS:
        return district
    return city or locality or district or county


def _census_label(match: dict) -> str:
    components = match.get("addressComponents") if isinstance(match.get("addressComponents"), dict) else {}
    matched = str(match.get("matchedAddress") or "").strip()
    street = ""
    city = str(components.get("city") or "").strip()
    state = str(components.get("state") or "").strip()
    zip_code = str(components.get("zip") or "").strip()
    if matched:
        parts = [part.strip() for part in matched.split(",") if part.strip()]
        if parts:
            street = _title_address(parts[0])
        if not city and len(parts) >= 2:
            city = _title_address(parts[1])
        if not state and len(parts) >= 3:
            state = parts[2]
        if not zip_code and len(parts) >= 4:
            zip_code = parts[3]
    city = _title_address(city)
    return format_us_address(street=street, city=city, state=state, zip_code=zip_code)


def _clean_part(value: str) -> str:
    return re.sub(r"\s+", " ", (value or "").strip())


def _zip5(value: str) -> str:
    digits = re.sub(r"[^0-9]", "", value or "")
    return digits[:5] if len(digits) >= 5 else ""


def _title_address(value: str) -> str:
    words = []
    for word in (value or "").split():
        upper = word.upper()
        if upper in KEEP_UPPER:
            words.append(upper)
        else:
            words.append(word[:1].upper() + word[1:].lower() if word else word)
    return " ".join(words)


def _cache_get(query: str) -> list[dict[str, str]] | None:
    key = query.lower()
    now = time.time()
    with _lock:
        row = _cache.get(key)
        if not row:
            return None
        expires, results = row
        if expires < now:
            _cache.pop(key, None)
            return None
        return [dict(item) for item in results]


def _cache_put(query: str, results: list[dict[str, str]]) -> None:
    key = query.lower()
    with _lock:
        if len(_cache) >= CACHE_MAX:
            oldest = min(_cache.items(), key=lambda item: item[1][0])[0]
            _cache.pop(oldest, None)
        _cache[key] = (time.time() + CACHE_TTL_SECS, [dict(item) for item in results])


def _rate_ok(client_ip: str) -> bool:
    now = time.time()
    with _lock:
        hits = [stamp for stamp in _hits.get(client_ip, []) if now - stamp < RATE_WINDOW]
        if len(hits) >= RATE_LIMIT:
            _hits[client_ip] = hits
            return False
        hits.append(now)
        _hits[client_ip] = hits
        return True
