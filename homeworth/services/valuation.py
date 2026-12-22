"""HomeWorth valuation path: monthly cache, live RentCast, sample fallback."""
from __future__ import annotations

from ..config import rentcast_configured
from ..providers.rentcast import RentCastValuationProvider, client_listing_url
from ..seed import nearby_sales
from ..store import get_cached_comps, verified_sold_date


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
    from .photos import apply_cached_listing_meta, enrich_comp_photo

    row = dict(comp)
    photo = enrich_comp_photo(row)
    if photo:
        row["photo_url"] = photo
        row["photo_src"] = photo
    elif not (row.get("photo_src") or row.get("photo_url")):
        row["photo_url"] = ""
        row["photo_src"] = ""
    row = apply_cached_listing_meta(row)
    row["listing_url"] = client_listing_url(row) or "#"
    if not row.get("source"):
        row["source"] = "RentCast"
    if row.get("neighborhood") in (None, ""):
        row["neighborhood"] = row.get("city") or ""
    status = str(row.get("listing_status") or "").strip().lower()
    if status in {"for_sale", "for sale", "active", "new", "ready_to_build", "pending"}:
        row["sold_date"] = ""
    elif not verified_sold_date(row.get("source") or "", row.get("sold_date") or "", row.get("sold_date_source") or ""):
        row["sold_date"] = ""
    return row


def comps_for_homeowner(homeowner: dict, *, allow_sample: bool = True) -> list[dict]:
    """Cached live comps first. Sample ZIP sales only when nothing is cached.

    Email rendering uses this and never calls RentCast.
    """
    cached = get_cached_comps(homeowner["property_key"])
    if cached:
        enriched = [_with_photo(item) for item in cached]
        try:
            from ..store import update_cached_comp_photos

            update_cached_comp_photos(homeowner["property_key"], enriched)
        except Exception:
            pass
        return enriched
    if allow_sample:
        return nearby_sales(homeowner.get("zip") or "", homeowner)
    return []
