"""HomeWorth valuation path: monthly cache, live RentCast, sample fallback."""
from __future__ import annotations

from ..config import google_maps_api_key, rentcast_configured
from ..providers.rentcast import RentCastValuationProvider, street_view_url
from ..seed import nearby_sales
from ..store import get_cached_comps


class SampleOrFallbackProvider:
    """Demo catalog first, then purchase-price fallback for imported homeowners."""

    def __init__(self, fallback):
        self.fallback = fallback
        self.last_usage = None

    def estimate_value(self, *, property_key: str, address: str | None = None):
        estimate = self.fallback.estimate_value(property_key=property_key, address=address)
        if estimate is not None:
            return estimate
        from ..providers.rentcast import _purchase_fallback

        return _purchase_fallback(property_key, address or "")


def valuation_provider(http_get=None):
    import server

    sample = SampleOrFallbackProvider(server.provider)
    if rentcast_configured():
        return RentCastValuationProvider(fallback=sample, http_get=http_get)
    return sample


def _with_photo(comp: dict) -> dict:
    row = dict(comp)
    photo = row.get("photo_src") or row.get("photo_url") or ""
    if not photo and google_maps_api_key():
        photo = street_view_url(row.get("address") or "")
    row["photo_url"] = photo
    row["photo_src"] = photo
    if not row.get("sold_date"):
        row["sold_date"] = "2026-01-01"
    if not row.get("listing_url"):
        row["listing_url"] = "#"
    if not row.get("source"):
        row["source"] = "RentCast"
    if row.get("neighborhood") in (None, ""):
        row["neighborhood"] = row.get("city") or ""
    return row


def comps_for_homeowner(homeowner: dict, *, allow_sample: bool = True) -> list[dict]:
    """Cached live comps first. Sample ZIP sales only when nothing is cached.

    Email rendering uses this and never calls RentCast.
    """
    cached = get_cached_comps(homeowner["property_key"])
    if cached:
        return [_with_photo(item) for item in cached]
    if allow_sample:
        return nearby_sales(homeowner.get("zip") or "", homeowner)
    return []
