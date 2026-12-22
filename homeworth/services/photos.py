"""Comp photo lookup with a local cache. Never raises into page rendering.

RentCast AVM comps do not include listing photos. This module looks up the
Realtor.com property by address, downloads a cached MLS listing JPEG, and
falls back to a tight aerial crop of the lot when Realtor.com has no image.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
from pathlib import Path
from typing import Any, Callable
from urllib.parse import quote, quote_plus

import httpx

from ..store import db_path

HttpGet = Callable[..., Any]
HttpPost = Callable[..., Any]
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
)
PHOTO_TIMEOUT = 4.5
CACHE_ROUTE = "/hw-static/comp-cache"
AERIAL_ZOOM = 19
PHOTO_CACHE_VERSION = 2
PREFERRED_SOURCES = {"listing"}
REALTOR_GRAPHQL_URL = "https://www.realtor.com/frontdoor/graphql"
REALTOR_SUGGEST_URLS = (
    "https://parser-external.geo.moveaws.com/suggest"
    "?input={query}&client_id=rdc-x&limit=5&area_types=address",
    # Same public suggest API on the current Realtor.com parser host. The
    # moveaws hostname can 410 during Realtor.com parser migrations.
    "https://api.frontdoor.realtor.com/parser/suggest"
    "?input={query}&client_id=rdc-x&limit=5&area_types=address",
)
REALTOR_GRAPHQL_QUERY = """
query Home($propertyId: ID!) {
  home(property_id: $propertyId) {
    status
    href
    permalink
    last_sold_date
    primary_photo { href }
    photos { href tags { label probability } }
    property_history { date event_name listing { photos { href } } }
  }
}
""".strip()
REALTOR_HEADERS = {
    "Content-Type": "application/json",
    "rdc-client-name": "RDC_WEB_DETAILS_PAGE",
    "rdc-client-version": "2.0.0",
    "Accept": "application/json",
    "Origin": "https://www.realtor.com",
    "Referer": "https://www.realtor.com/",
}
AERIAL_TAG_MARKERS = ("aerial", "map", "parcel", "satellite", "lot_map")
ACTIVE_STATUSES = {"for_sale", "for sale", "active", "new", "ready_to_build", "pending"}


def photo_lookup_enabled() -> bool:
    raw = (os.environ.get("HOMEWORTH_PHOTO_LOOKUP") or "1").strip().lower()
    return raw not in {"0", "false", "no", "off"}


def cache_dir() -> Path:
    path = db_path().parent / "comp-photos"
    path.mkdir(parents=True, exist_ok=True)
    return path


def cache_key(address: str) -> str:
    normalized = re.sub(r"\s+", " ", (address or "").strip().lower())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:24]


def cached_photo_path(address: str) -> Path:
    return cache_dir() / f"{cache_key(address)}.jpg"


def cached_meta_path(address: str) -> Path:
    return cache_dir() / f"{cache_key(address)}.json"


def cached_photo_meta(address: str) -> dict[str, Any]:
    path = cached_meta_path(address)
    if not path.is_file():
        return {}
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return payload if isinstance(payload, dict) else {}


def cached_photo_src(address: str) -> str:
    path = cached_photo_path(address)
    if path.is_file() and path.stat().st_size > 800:
        return f"{CACHE_ROUTE}/{path.name}"
    return ""


def _looks_like_image(content: bytes, content_type: str = "") -> bool:
    if not content or len(content) < 800:
        return False
    if content[:3] == b"\xff\xd8\xff" or content[:8] == b"\x89PNG\r\n\x1a\n" or content[:4] == b"RIFF":
        return True
    return "image/" in (content_type or "").lower()


def _write_meta(address: str, meta: dict[str, Any]) -> None:
    path = cached_meta_path(address)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(meta, separators=(",", ":")), encoding="utf-8")
    tmp.replace(path)


def _save_bytes(address: str, content: bytes, *, source: str, extra: dict[str, Any] | None = None) -> str:
    path = cached_photo_path(address)
    tmp = path.with_suffix(".tmp")
    tmp.write_bytes(content)
    tmp.replace(path)
    meta = {"source": source, "version": PHOTO_CACHE_VERSION, **(extra or {})}
    _write_meta(address, meta)
    return f"{CACHE_ROUTE}/{path.name}"


def _headers(extra: dict | None = None) -> dict[str, str]:
    return {"User-Agent": USER_AGENT, **(extra or {})}


def _get(http_get: HttpGet, url: str, *, timeout: float = PHOTO_TIMEOUT, headers: dict | None = None):
    return http_get(
        url,
        headers=_headers(headers),
        timeout=timeout,
        follow_redirects=True,
    )


def _post(http_post: HttpPost, url: str, *, payload: dict, timeout: float = PHOTO_TIMEOUT, headers: dict | None = None):
    return http_post(
        url,
        json=payload,
        headers=_headers(headers),
        timeout=timeout,
        follow_redirects=True,
    )


def _download_image(url: str, *, http_get: HttpGet, timeout: float = PHOTO_TIMEOUT) -> bytes:
    if not url or not str(url).startswith("http"):
        return b""
    response = _get(http_get, url, timeout=timeout)
    status = getattr(response, "status_code", 0)
    if status >= 400:
        return b""
    content = getattr(response, "content", b"") or b""
    headers = getattr(response, "headers", {}) or {}
    content_type = headers.get("content-type") or headers.get("Content-Type") or ""
    return content if _looks_like_image(content, str(content_type)) else b""


def upgrade_realtor_photo_url(url: str) -> str:
    """Turn Realtor.com thumbnail URLs into the ~1024px original JPEG."""
    text = str(url or "").strip()
    if not text:
        return ""
    if text.startswith("http://"):
        text = "https://" + text[len("http://") :]
    text = re.sub(r"-w\d+(?:_h\d+)?(?=\.(?:jpg|jpeg|webp)$)", "od", text, flags=re.I)
    text = re.sub(r"(?<=[0-9a-f])[smltr](?=\.(?:jpg|jpeg|webp)$)", "od", text, flags=re.I)
    return text


def _norm_addr(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (value or "").lower()).strip()


def pick_realtor_address_hit(hits: list, address: str) -> dict[str, Any]:
    wanted = _norm_addr(address)
    best: dict[str, Any] = {}
    best_score = -1
    for hit in hits or []:
        if not isinstance(hit, dict):
            continue
        area = str(hit.get("area_type") or "address")
        if area and area != "address":
            continue
        mpr_id = str(hit.get("mpr_id") or "").strip()
        if not mpr_id:
            continue
        line = _norm_addr(str(hit.get("line") or ""))
        city = _norm_addr(str(hit.get("city") or ""))
        postal = str(hit.get("postal_code") or "")
        full = " ".join(_norm_addr(str(item)) for item in (hit.get("full_address") or []) if item)
        score = 0
        if line and line in wanted:
            score += 4
        if city and city in wanted:
            score += 2
        if postal and postal in (address or ""):
            score += 2
        if full and any(part and part in wanted for part in full.split("  ")):
            score += 1
        if score > best_score:
            best = hit
            best_score = score
    if best_score >= 4:
        return best
    return best if best_score >= 0 else {}


def _photo_href(photo: Any) -> str:
    if isinstance(photo, str):
        return photo.strip()
    if isinstance(photo, dict):
        return str(photo.get("href") or "").strip()
    return ""


def _photo_labels(photo: Any) -> list[str]:
    if not isinstance(photo, dict):
        return []
    labels = []
    for tag in photo.get("tags") or []:
        if isinstance(tag, dict):
            labels.append(str(tag.get("label") or "").strip().lower())
        elif isinstance(tag, str):
            labels.append(tag.strip().lower())
    return [label for label in labels if label]


def is_aerial_photo(photo: Any) -> bool:
    labels = _photo_labels(photo)
    return any(any(marker in label for marker in AERIAL_TAG_MARKERS) for label in labels)


def _first_non_aerial(photos: list) -> str:
    aerial = ""
    for photo in photos or []:
        href = _photo_href(photo)
        if not href:
            continue
        if is_aerial_photo(photo):
            if not aerial:
                aerial = href
            continue
        return href
    return ""


def _history_photos(home: dict) -> list:
    events = [item for item in (home.get("property_history") or []) if isinstance(item, dict)]
    events.sort(key=lambda item: str(item.get("date") or ""), reverse=True)
    photos = []
    for event in events:
        listing = event.get("listing") or {}
        if not isinstance(listing, dict):
            continue
        for photo in listing.get("photos") or []:
            photos.append(photo)
    return photos


def select_realtor_photo_url(home: dict) -> str:
    """Prefer a front/exterior listing photo, then historical listing photos, then primary."""
    if not isinstance(home, dict):
        return ""
    current = list(home.get("photos") or [])
    primary = home.get("primary_photo")
    chosen = _first_non_aerial(current)
    if not chosen and primary and not is_aerial_photo(primary):
        chosen = _photo_href(primary)
    if not chosen:
        chosen = _first_non_aerial(_history_photos(home))
    if not chosen:
        chosen = _photo_href(primary)
    if not chosen and current:
        chosen = _photo_href(current[0])
    if not chosen:
        history = _history_photos(home)
        if history:
            chosen = _photo_href(history[0])
    return upgrade_realtor_photo_url(chosen)


def realtor_listing_url(home: dict) -> str:
    href = str((home or {}).get("href") or "").strip()
    if href.startswith("http"):
        return href
    permalink = str((home or {}).get("permalink") or "").strip().strip("/")
    if permalink:
        return f"https://www.realtor.com/realestateandhomes-detail/{permalink}"
    return ""


def _json_payload(response: Any) -> dict:
    try:
        payload = response.json() if hasattr(response, "json") else {}
    except Exception:
        payload = {}
    return payload if isinstance(payload, dict) else {}


def realtor_mpr_id(address: str, *, http_get: HttpGet) -> tuple[str, bool]:
    """Return (mpr_id, reached). reached is False when every suggest call failed."""
    query = quote(address or "", safe="")
    if not query:
        return "", False
    reached = False
    for template in REALTOR_SUGGEST_URLS:
        try:
            response = _get(
                http_get,
                template.format(query=query),
                headers={"Accept": "application/json"},
            )
            if getattr(response, "status_code", 0) >= 400:
                continue
            reached = True
            payload = _json_payload(response)
            hits = payload.get("autocomplete") or payload.get("results") or []
            match = pick_realtor_address_hit(hits if isinstance(hits, list) else [], address)
            mpr_id = str(match.get("mpr_id") or "").strip()
            if mpr_id:
                return mpr_id, True
        except Exception:
            continue
    return "", reached


def realtor_home(mpr_id: str, *, http_post: HttpPost) -> tuple[dict[str, Any], bool]:
    if not mpr_id or http_post is None:
        return {}, False
    response = _post(
        http_post,
        REALTOR_GRAPHQL_URL,
        payload={
            "operationName": "Home",
            "query": REALTOR_GRAPHQL_QUERY,
            "variables": {"propertyId": str(mpr_id)},
        },
        headers=REALTOR_HEADERS,
    )
    if getattr(response, "status_code", 0) >= 400:
        return {}, False
    payload = _json_payload(response)
    home = ((payload.get("data") or {}).get("home") or {})
    if not isinstance(home, dict) or not home:
        return {}, True
    return home, True


def lookup_realtor_listing(
    address: str,
    *,
    http_get: HttpGet,
    http_post: HttpPost | None,
) -> dict[str, Any]:
    """Return Realtor.com photo + listing metadata. Empty dict on miss or failure."""
    if not address or http_post is None:
        return {}
    mpr_id, suggest_reached = realtor_mpr_id(address, http_get=http_get)
    if not mpr_id:
        return {"realtor": "miss"} if suggest_reached else {}
    home, graphql_reached = realtor_home(mpr_id, http_post=http_post)
    if not graphql_reached:
        return {}
    if not home:
        return {"realtor": "miss", "mpr_id": mpr_id}
    photo_url = select_realtor_photo_url(home)
    status = str(home.get("status") or "").strip().lower()
    listing_url = realtor_listing_url(home)
    sold_date = str(home.get("last_sold_date") or "").strip()[:10]
    result = {
        "realtor": "ok" if photo_url else "miss",
        "mpr_id": mpr_id,
        "photo_url": photo_url,
        "listing_url": listing_url,
        "listing_status": status,
        "sold_date": sold_date if status == "sold" else "",
        "home": home,
    }
    return result


def aerial_url(lat: float, lon: float, *, zoom: int = AERIAL_ZOOM, width: int = 640, height: int = 420) -> str:
    lat_rad = math.radians(lat)
    meters_per_px = 156543.03392 * math.cos(lat_rad) / (2 ** int(zoom))
    half_w = meters_per_px * width / 2
    half_h = meters_per_px * height / 2
    delta_lat = half_h / 111_320.0
    delta_lon = half_w / (111_320.0 * max(math.cos(lat_rad), 0.2))
    west, south, east, north = lon - delta_lon, lat - delta_lat, lon + delta_lon, lat + delta_lat
    return (
        "https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export"
        f"?bbox={west},{south},{east},{north}&bboxSR=4326&imageSR=4326&size={width},{height}&format=jpg&f=image"
    )


def census_geocode(address: str, *, http_get: HttpGet) -> tuple[float, float] | None:
    if not address:
        return None
    url = (
        "https://geocoding.geo.census.gov/geocoder/locations/onelineaddress"
        f"?address={quote_plus(address)}&benchmark=Public_AR_Current&format=json"
    )
    response = _get(http_get, url, timeout=3.0, headers={"Accept": "application/json"})
    try:
        payload = response.json()
    except Exception:
        return None
    matches = (((payload or {}).get("result") or {}).get("addressMatches") or [])
    if not matches:
        return None
    coords = matches[0].get("coordinates") or {}
    try:
        return float(coords["y"]), float(coords["x"])
    except (KeyError, TypeError, ValueError):
        return None


def _is_sample_photo(src: str) -> bool:
    return src.startswith("/hw-static/comps/")


def _cache_is_fresh(address: str) -> bool:
    if not cached_photo_src(address):
        return False
    meta = cached_photo_meta(address)
    source = str(meta.get("source") or "")
    version = int(meta.get("version") or 0)
    if source in PREFERRED_SOURCES and version >= PHOTO_CACHE_VERSION:
        return True
    if source == "aerial" and version >= PHOTO_CACHE_VERSION and meta.get("realtor") == "miss":
        return True
    if not photo_lookup_enabled():
        return True
    return False


def apply_cached_listing_meta(comp: dict) -> dict:
    """Overlay Realtor.com listing URL, status, and sold date from the photo cache."""
    row = dict(comp)
    address = (row.get("address") or "").strip()
    if not address:
        return row
    meta = cached_photo_meta(address)
    listing_url = str(meta.get("listing_url") or "").strip()
    if listing_url:
        row["listing_url"] = listing_url
    status = str(meta.get("listing_status") or "").strip().lower()
    if status:
        row["listing_status"] = status
    sold_date = str(meta.get("sold_date") or "").strip()
    if status == "sold" and sold_date:
        row["sold_date"] = sold_date
        row["sold_date_source"] = "realtor"
    if status in ACTIVE_STATUSES:
        row["sold_date"] = ""
    return row


def _download_realtor_photo(photo_url: str, *, http_get: HttpGet) -> bytes:
    upgraded = upgrade_realtor_photo_url(photo_url)
    blob = _download_image(upgraded, http_get=http_get) if upgraded else b""
    if blob:
        return blob
    if photo_url and photo_url != upgraded:
        return _download_image(photo_url, http_get=http_get)
    return b""


def enrich_comp_photo(
    comp: dict,
    *,
    http_get: HttpGet | None = None,
    http_post: HttpPost | None = None,
) -> str:
    """Return a local or remote photo URL. Empty string if nothing could be fetched."""
    existing = (comp.get("photo_src") or comp.get("photo_url") or "").strip()
    if _is_sample_photo(existing):
        return existing
    address = (comp.get("address") or "").strip()
    if not address:
        return existing
    cached = cached_photo_src(address)
    if cached and _cache_is_fresh(address):
        return cached
    if not photo_lookup_enabled():
        return cached or ""
    getter = http_get or httpx.get
    poster = http_post if http_post is not None else (None if http_get is not None else httpx.post)
    realtor_mark = ""
    listing_extra: dict[str, Any] = {}
    try:
        listing = lookup_realtor_listing(address, http_get=getter, http_post=poster)
        if listing:
            realtor_mark = str(listing.get("realtor") or "")
            listing_extra = {
                key: listing[key]
                for key in ("mpr_id", "listing_url", "listing_status", "sold_date")
                if listing.get(key)
            }
            photo_url = str(listing.get("photo_url") or "")
            blob = _download_realtor_photo(photo_url, http_get=getter) if photo_url else b""
            if blob:
                extra = {"provider": "realtor", "realtor": "ok", **listing_extra}
                return _save_bytes(address, blob, source="listing", extra=extra)
        if cached and realtor_mark != "miss":
            return cached
        lat = comp.get("lat")
        lon = comp.get("lon")
        if lat in (None, "") or lon in (None, ""):
            located = census_geocode(address, http_get=getter)
            if located:
                lat, lon = located
        if lat not in (None, "") and lon not in (None, ""):
            blob = _download_image(aerial_url(float(lat), float(lon)), http_get=getter)
            if blob:
                extra = {"zoom": AERIAL_ZOOM, **listing_extra}
                if realtor_mark:
                    extra["realtor"] = realtor_mark
                elif cached:
                    extra["realtor"] = cached_photo_meta(address).get("realtor") or ""
                return _save_bytes(address, blob, source="aerial", extra=extra)
    except Exception:
        return cached or ""
    return cached or ""


def enrich_comps(
    comps: list[dict],
    *,
    http_get: HttpGet | None = None,
    http_post: HttpPost | None = None,
) -> list[dict]:
    rows = []
    for comp in comps:
        row = dict(comp)
        photo = enrich_comp_photo(row, http_get=http_get, http_post=http_post)
        if photo:
            row["photo_url"] = photo
            row["photo_src"] = photo
        rows.append(apply_cached_listing_meta(row))
    return rows
