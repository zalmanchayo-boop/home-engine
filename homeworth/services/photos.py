"""Comp photo lookup with a local cache. Never raises into page rendering.

RentCast AVM comps do not include listing photos. This module tries a public
listing image by address, then Google Street View when a Maps key is set, then
a tight aerial crop of the lot. Successful bytes are cached under DATA_DIR.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
from pathlib import Path
from typing import Any, Callable
from urllib.parse import quote_plus

import httpx

from ..config import google_street_view_api_key
from ..store import db_path

HttpGet = Callable[..., Any]
USER_AGENT = "HomeWorth/1.0 (comp photo cache; +https://home-engine.onrender.com)"
PHOTO_TIMEOUT = 2.5
STREET_VIEW_TIMEOUT = 4.0
CACHE_ROUTE = "/hw-static/comp-cache"
STREET_VIEW_SIZE = "640x420"
AERIAL_ZOOM = 19
PREFERRED_SOURCES = {"listing", "streetview"}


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
    meta = {"source": source, **(extra or {})}
    _write_meta(address, meta)
    return f"{CACHE_ROUTE}/{path.name}"


def _get(http_get: HttpGet, url: str, *, timeout: float = PHOTO_TIMEOUT, headers: dict | None = None):
    return http_get(
        url,
        headers={"User-Agent": USER_AGENT, **(headers or {})},
        timeout=timeout,
        follow_redirects=True,
    )


def _download_image(url: str, *, http_get: HttpGet, timeout: float = PHOTO_TIMEOUT) -> bytes:
    if not url or not url.startswith("http"):
        return b""
    response = _get(http_get, url, timeout=timeout)
    status = getattr(response, "status_code", 0)
    if status >= 400:
        return b""
    content = getattr(response, "content", b"") or b""
    headers = getattr(response, "headers", {}) or {}
    content_type = headers.get("content-type") or headers.get("Content-Type") or ""
    return content if _looks_like_image(content, str(content_type)) else b""


def _redfin_photo_url(address: str, *, http_get: HttpGet) -> str:
    query = quote_plus(address)
    url = f"https://www.redfin.com/stingray/do/location-autocomplete?location={query}&v=2"
    response = _get(http_get, url, headers={"Accept": "application/json"})
    text = getattr(response, "text", "") or ""
    if text.startswith("{}&&"):
        text = text[4:]
    match = re.search(r'"url"\s*:\s*"(/[^"]+/home/\d+)"', text)
    if not match:
        match = re.search(r"(/[A-Z]{2}/[^\"']+/home/\d+)", text)
    if not match:
        return ""
    listing = "https://www.redfin.com" + match.group(1).encode("utf-8").decode("unicode_escape")
    page = _get(http_get, listing, headers={"Accept": "text/html"})
    html = getattr(page, "text", "") or ""
    og = re.search(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)', html, flags=re.I)
    if not og:
        og = re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image["\']', html, flags=re.I)
    if og:
        return og.group(1).replace("\\u002F", "/")
    cdn = re.search(r"https://ssl\.cdn-redfin\.com/photo/[^\"'\s]+", html)
    return cdn.group(0) if cdn else ""


def _realtor_photo_url(address: str, *, http_get: HttpGet) -> str:
    query = quote_plus(address)
    url = (
        "https://parser-external.geo.moveaws.com/suggest"
        f"?input={query}&client_id=rdc-home&limit=1&area_types=address"
    )
    response = _get(http_get, url, headers={"Accept": "application/json"})
    payload = {}
    try:
        payload = response.json() if hasattr(response, "json") else {}
    except Exception:
        payload = {}
    hits = []
    if isinstance(payload, dict):
        hits = payload.get("autocomplete") or payload.get("results") or []
    slug = ""
    if hits and isinstance(hits[0], dict):
        slug = hits[0].get("slug_id") or hits[0].get("mpr_id") or ""
        photo = hits[0].get("photo") or hits[0].get("image") or ""
        if isinstance(photo, str) and photo.startswith("http"):
            return photo
    if not slug:
        return ""
    listing = f"https://www.realtor.com/realestateandhomes-detail/{slug}"
    page = _get(http_get, listing, headers={"Accept": "text/html"})
    html = getattr(page, "text", "") or ""
    og = re.search(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)', html, flags=re.I)
    return og.group(1) if og else ""


def _location_param(address: str, lat: Any = None, lon: Any = None) -> str:
    if lat not in (None, "") and lon not in (None, ""):
        try:
            return f"{float(lat)},{float(lon)}"
        except (TypeError, ValueError):
            pass
    return address


def street_view_metadata_url(address: str, *, lat: Any = None, lon: Any = None) -> str:
    key = google_street_view_api_key()
    location = _location_param(address, lat, lon)
    if not key or not location:
        return ""
    return (
        "https://maps.googleapis.com/maps/api/streetview/metadata"
        f"?location={quote_plus(location)}&source=outdoor&key={quote_plus(key)}"
    )


def street_view_url(address: str, *, lat: Any = None, lon: Any = None, size: str = STREET_VIEW_SIZE) -> str:
    key = google_street_view_api_key()
    location = _location_param(address, lat, lon)
    if not key or not location:
        return ""
    return (
        "https://maps.googleapis.com/maps/api/streetview"
        f"?size={size}&location={quote_plus(location)}&source=outdoor"
        f"&return_error_code=true&key={quote_plus(key)}"
    )


def street_view_available(address: str, *, lat: Any = None, lon: Any = None, http_get: HttpGet) -> bool:
    url = street_view_metadata_url(address, lat=lat, lon=lon)
    if not url:
        return False
    response = _get(http_get, url, timeout=STREET_VIEW_TIMEOUT, headers={"Accept": "application/json"})
    try:
        payload = response.json() if hasattr(response, "json") else {}
    except Exception:
        payload = {}
    return isinstance(payload, dict) and str(payload.get("status") or "") == "OK"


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
    if source in PREFERRED_SOURCES:
        return True
    if google_street_view_api_key() and meta.get("streetview") != "miss" and source != "streetview":
        return False
    if source == "aerial" and int(meta.get("zoom") or 0) >= AERIAL_ZOOM:
        return True
    if not meta:
        # Legacy aerial/listing bytes: refresh when a better provider can run.
        return not photo_lookup_enabled()
    return source == "aerial"


def _listing_photo(address: str, *, http_get: HttpGet) -> bytes:
    for finder in (_redfin_photo_url, _realtor_photo_url):
        try:
            remote = finder(address, http_get=http_get)
            blob = _download_image(remote, http_get=http_get) if remote else b""
            if blob:
                return blob
        except Exception:
            continue
    return b""


def _street_view_photo(comp: dict, *, http_get: HttpGet) -> tuple[bytes, str]:
    address = (comp.get("address") or "").strip()
    if not google_street_view_api_key() or not address:
        return b"", "skip"
    lat, lon = comp.get("lat"), comp.get("lon")
    try:
        if not street_view_available(address, lat=lat, lon=lon, http_get=http_get):
            return b"", "miss"
        blob = _download_image(
            street_view_url(address, lat=lat, lon=lon),
            http_get=http_get,
            timeout=STREET_VIEW_TIMEOUT,
        )
        return (blob, "ok") if blob else (b"", "miss")
    except Exception:
        return b"", "miss"


def enrich_comp_photo(comp: dict, *, http_get: HttpGet | None = None) -> str:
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
    streetview_mark = cached_photo_meta(address).get("streetview") or ""
    try:
        listing = _listing_photo(address, http_get=getter)
        if listing:
            return _save_bytes(address, listing, source="listing")
        if streetview_mark != "miss":
            street, status = _street_view_photo(comp, http_get=getter)
            if street:
                return _save_bytes(address, street, source="streetview", extra={"streetview": "ok"})
            if status == "miss":
                streetview_mark = "miss"
        lat = comp.get("lat")
        lon = comp.get("lon")
        if lat in (None, "") or lon in (None, ""):
            located = census_geocode(address, http_get=getter)
            if located:
                lat, lon = located
        if lat not in (None, "") and lon not in (None, ""):
            blob = _download_image(aerial_url(float(lat), float(lon)), http_get=getter)
            if blob:
                extra = {"zoom": AERIAL_ZOOM}
                if streetview_mark:
                    extra["streetview"] = streetview_mark
                return _save_bytes(address, blob, source="aerial", extra=extra)
    except Exception:
        return cached or ""
    return cached or ""


def enrich_comps(comps: list[dict], *, http_get: HttpGet | None = None) -> list[dict]:
    rows = []
    for comp in comps:
        row = dict(comp)
        photo = enrich_comp_photo(row, http_get=http_get)
        if photo:
            row["photo_url"] = photo
            row["photo_src"] = photo
        rows.append(row)
    return rows
