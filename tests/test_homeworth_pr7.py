"""PR 7: Realtor.com MLS listing photos, cache upgrades, and accurate comp badges."""
from __future__ import annotations

import json
import os
import tempfile
import unittest

if not os.environ.get("DATA_DIR"):
    os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="homeworth-pr7-")
os.environ.pop("PROPERTY_DATA_API_KEY", None)
os.environ.pop("RENTCAST_API_KEY", None)
os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "0"
os.environ["HOMEWORTH_LO_ALERTS_DISABLED"] = "1"

from fastapi.testclient import TestClient  # noqa: E402

import server  # noqa: E402
from homeworth.providers.rentcast import client_listing_url  # noqa: E402
from homeworth.services.homeowners import upsert_homeowner  # noqa: E402
from homeworth.services.photos import (  # noqa: E402
    PHOTO_CACHE_VERSION,
    cached_photo_meta,
    cached_photo_path,
    enrich_comp_photo,
    pick_realtor_address_hit,
    select_realtor_photo_url,
    upgrade_realtor_photo_url,
)
from homeworth.store import month_key, reset_tables, save_comps  # noqa: E402

JPEG = b"\xff\xd8\xff" + (b"\x11" * 1200)
AERIAL_JPEG = b"\xff\xd8\xff" + (b"\x22" * 1200)
LISTING_JPEG = b"\xff\xd8\xff" + (b"\x33" * 2400)
ADMIN = "pr7-admin-token"
ADDRESS = "200 Cache Road, Ocala, FL 34471"
MPR_ID = "9022558713"
THUMB = "https://ap.rdcpix.com/abc123def456l-m991029558s.jpg"
FULL = "https://ap.rdcpix.com/abc123def456l-m991029558od.jpg"
HIST_THUMB = "https://ap.rdcpix.com/hist999l-m111s.jpg"
HIST_FULL = "https://ap.rdcpix.com/hist999l-m111od.jpg"
LISTING_HREF = "https://www.realtor.com/realestateandhomes-detail/200-Cache-Rd_Ocala_FL_34471_M90225-58713"


class FakeResponse:
    def __init__(self, *, status_code=200, content=b"", text="", payload=None, content_type="image/jpeg"):
        self.status_code = status_code
        self.content = content
        self.text = text if text else (json.dumps(payload) if payload is not None else "")
        self._payload = payload if payload is not None else {}
        self.headers = {"content-type": content_type}

    def json(self):
        return self._payload


def _suggest_payload(address=ADDRESS, mpr_id=MPR_ID):
    return {
        "autocomplete": [
            {
                "area_type": "address",
                "mpr_id": mpr_id,
                "line": "200 Cache Road",
                "city": "Ocala",
                "postal_code": "34471",
                "state_code": "FL",
                "full_address": [address.replace(",", "")],
            }
        ]
    }


def _home_payload(**overrides):
    home = {
        "status": "for_sale",
        "href": LISTING_HREF,
        "permalink": "200-Cache-Rd_Ocala_FL_34471_M90225-58713",
        "last_sold_date": "2019-04-01",
        "primary_photo": {"href": THUMB},
        "photos": [
            {"href": THUMB, "tags": [{"label": "exterior", "probability": 0.91}]},
        ],
        "property_history": [],
    }
    home.update(overrides)
    return {"data": {"home": home}}


class RealtorPhotoLookupTests(unittest.TestCase):
    def setUp(self):
        reset_tables()
        os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "1"
        self.address = ADDRESS
        path = cached_photo_path(self.address)
        meta = path.with_suffix(".json")
        if path.exists():
            path.unlink()
        if meta.exists():
            meta.unlink()

    def tearDown(self):
        os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "0"

    def test_thumbnail_url_upgrades_to_full_res_od_jpeg(self):
        self.assertEqual(upgrade_realtor_photo_url(THUMB), FULL)
        self.assertEqual(
            upgrade_realtor_photo_url("http://ap.rdcpix.com/abc123def456l-m991029558s.jpg"),
            FULL,
        )
        self.assertEqual(
            upgrade_realtor_photo_url("https://ap.rdcpix.com/abc123def456l-m991029558-w120_h80.jpg"),
            FULL,
        )
        self.assertEqual(upgrade_realtor_photo_url(FULL), FULL)

    def test_autocomplete_extracts_matching_mpr_id(self):
        hits = [
            {"area_type": "city", "mpr_id": "", "city": "Ocala"},
            {
                "area_type": "address",
                "mpr_id": "111",
                "line": "12 Other St",
                "city": "Ocala",
                "postal_code": "34471",
            },
            {
                "area_type": "address",
                "mpr_id": MPR_ID,
                "line": "200 Cache Road",
                "city": "Ocala",
                "postal_code": "34471",
            },
        ]
        match = pick_realtor_address_hit(hits, ADDRESS)
        self.assertEqual(match.get("mpr_id"), MPR_ID)

    def test_graphql_primary_photo_is_downloaded_and_cached(self):
        calls = {"get": [], "post": []}

        def fake_get(url, *args, **kwargs):
            calls["get"].append(url)
            if "parser/suggest" in url or "geo.moveaws.com/suggest" in url:
                self.assertIn("client_id=rdc-x", url)
                self.assertIn("area_types=address", url)
                return FakeResponse(payload=_suggest_payload(), content_type="application/json")
            if url == FULL:
                return FakeResponse(content=LISTING_JPEG)
            if "World_Imagery" in url or "googleapis.com" in url:
                raise AssertionError(f"fallback should not run: {url}")
            raise RuntimeError(url)

        def fake_post(url, *args, **kwargs):
            calls["post"].append(url)
            self.assertEqual(url, "https://www.realtor.com/frontdoor/graphql")
            headers = kwargs.get("headers") or {}
            self.assertEqual(headers.get("rdc-client-name"), "RDC_WEB_DETAILS_PAGE")
            self.assertEqual(headers.get("rdc-client-version"), "2.0.0")
            body = kwargs.get("json") or {}
            self.assertEqual(body.get("variables", {}).get("propertyId"), MPR_ID)
            self.assertIn("primary_photo", body.get("query") or "")
            self.assertIn("property_history", body.get("query") or "")
            return FakeResponse(payload=_home_payload(), content_type="application/json")

        photo = enrich_comp_photo(
            {"address": self.address, "lat": 29.18, "lon": -82.14},
            http_get=fake_get,
            http_post=fake_post,
        )
        self.assertTrue(photo.startswith("/hw-static/comp-cache/"))
        meta = cached_photo_meta(self.address)
        self.assertEqual(meta.get("source"), "listing")
        self.assertEqual(meta.get("provider"), "realtor")
        self.assertEqual(meta.get("listing_status"), "for_sale")
        self.assertEqual(meta.get("listing_url"), LISTING_HREF)
        self.assertEqual(cached_photo_path(self.address).read_bytes(), LISTING_JPEG)
        self.assertTrue(any(FULL == url for url in calls["get"]))
        post_count = len(calls["post"])
        again = enrich_comp_photo(
            {"address": self.address, "lat": 29.18, "lon": -82.14},
            http_get=fake_get,
            http_post=fake_post,
        )
        self.assertEqual(again, photo)
        self.assertEqual(len(calls["post"]), post_count)

    def test_aerial_primary_photo_yields_to_historical_listing_photo(self):
        home = _home_payload(
            primary_photo={"href": THUMB, "tags": [{"label": "aerial", "probability": 0.99}]},
            photos=[{"href": THUMB, "tags": [{"label": "aerial_view", "probability": 0.98}]}],
            property_history=[
                {
                    "date": "2024-06-01",
                    "event_name": "Listed",
                    "listing": {"photos": [{"href": HIST_THUMB}]},
                }
            ],
        )
        self.assertEqual(select_realtor_photo_url(home["data"]["home"]), HIST_FULL)

        def fake_get(url, *args, **kwargs):
            if "suggest" in url:
                return FakeResponse(payload=_suggest_payload(), content_type="application/json")
            if url == HIST_FULL:
                return FakeResponse(content=LISTING_JPEG)
            if url == FULL:
                raise AssertionError("aerial primary should not be downloaded")
            raise RuntimeError(url)

        def fake_post(url, *args, **kwargs):
            return FakeResponse(payload=home, content_type="application/json")

        photo = enrich_comp_photo(
            {"address": self.address, "lat": 29.18, "lon": -82.14},
            http_get=fake_get,
            http_post=fake_post,
        )
        self.assertTrue(photo.startswith("/hw-static/comp-cache/"))
        self.assertEqual(cached_photo_path(self.address).read_bytes(), LISTING_JPEG)
        self.assertEqual(cached_photo_meta(self.address).get("source"), "listing")

    def test_old_aerial_cache_upgrades_to_realtor_listing_photo(self):
        path = cached_photo_path(self.address)
        path.write_bytes(AERIAL_JPEG)
        meta_path = path.with_suffix(".json")
        meta_path.write_text(json.dumps({"source": "aerial", "zoom": 19}), encoding="utf-8")

        def fake_get(url, *args, **kwargs):
            if "suggest" in url:
                return FakeResponse(payload=_suggest_payload(), content_type="application/json")
            if url == FULL:
                return FakeResponse(content=LISTING_JPEG)
            if "World_Imagery" in url:
                raise AssertionError("cached aerial should upgrade without another aerial fetch")
            raise RuntimeError(url)

        def fake_post(url, *args, **kwargs):
            return FakeResponse(payload=_home_payload(), content_type="application/json")

        photo = enrich_comp_photo(
            {"address": self.address, "lat": 29.18, "lon": -82.14, "photo_url": "/hw-static/comp-cache/old.jpg"},
            http_get=fake_get,
            http_post=fake_post,
        )
        self.assertTrue(photo.startswith("/hw-static/comp-cache/"))
        self.assertEqual(path.read_bytes(), LISTING_JPEG)
        meta = cached_photo_meta(self.address)
        self.assertEqual(meta.get("source"), "listing")
        self.assertEqual(meta.get("version"), PHOTO_CACHE_VERSION)

    def test_realtor_timeout_falls_back_to_aerial_without_raising(self):
        def fake_get(url, *args, **kwargs):
            if "suggest" in url:
                raise TimeoutError("realtor suggest timed out")
            if "World_Imagery" in url:
                return FakeResponse(content=AERIAL_JPEG)
            raise RuntimeError(url)

        def fake_post(url, *args, **kwargs):
            raise TimeoutError("realtor graphql timed out")

        photo = enrich_comp_photo(
            {"address": self.address, "lat": 29.18, "lon": -82.14},
            http_get=fake_get,
            http_post=fake_post,
        )
        self.assertTrue(photo.startswith("/hw-static/comp-cache/"))
        self.assertEqual(cached_photo_meta(self.address).get("source"), "aerial")
        self.assertEqual(cached_photo_path(self.address).read_bytes(), AERIAL_JPEG)

    def test_no_realtor_photos_uses_aerial_fallback(self):
        def fake_get(url, *args, **kwargs):
            if "suggest" in url:
                return FakeResponse(payload=_suggest_payload(), content_type="application/json")
            if "World_Imagery" in url:
                return FakeResponse(content=AERIAL_JPEG)
            raise RuntimeError(url)

        def fake_post(url, *args, **kwargs):
            return FakeResponse(
                payload=_home_payload(primary_photo=None, photos=[], property_history=[]),
                content_type="application/json",
            )

        photo = enrich_comp_photo(
            {"address": self.address, "lat": 29.18, "lon": -82.14},
            http_get=fake_get,
            http_post=fake_post,
        )
        self.assertTrue(photo.startswith("/hw-static/comp-cache/"))
        meta = cached_photo_meta(self.address)
        self.assertEqual(meta.get("source"), "aerial")
        self.assertEqual(meta.get("realtor"), "miss")
        self.assertEqual(meta.get("listing_url"), LISTING_HREF)


class CompHeadingAndBadgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(server.app)

    def setUp(self):
        reset_tables()
        os.environ["HOMEWORTH_ADMIN_TOKEN"] = ADMIN
        os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "0"

    def test_dashboard_heading_and_status_badges(self):
        saved = upsert_homeowner(
            {
                "name": "Casey Ng",
                "email": "casey.ng.pr7@example.com",
                "address": "100 Sample Road",
                "city": "Ocala",
                "state": "FL",
                "zip": "34471",
                "mortgage_balance": 180000,
                "rate": 5.0,
            }
        )
        active_address = "14 Active Ave, Ocala, FL 34471"
        active_listing = "https://www.realtor.com/realestateandhomes-detail/14-Active-Ave_Ocala_FL_34471_M1"
        path = cached_photo_path(active_address)
        path.write_bytes(LISTING_JPEG)
        path.with_suffix(".json").write_text(
            json.dumps(
                {
                    "source": "listing",
                    "provider": "realtor",
                    "version": PHOTO_CACHE_VERSION,
                    "listing_status": "for_sale",
                    "listing_url": active_listing,
                }
            ),
            encoding="utf-8",
        )
        save_comps(
            saved["property_key"],
            month_key(),
            [
                {
                    "address": "12 Sale St, Ocala, FL 34471",
                    "city": "Ocala, FL 34471",
                    "sold_price": 250000,
                    "sold_date": "2026-08-14",
                    "sold_date_source": "rentcast",
                    "beds": 3,
                    "baths": 2,
                    "sqft": 1400,
                    "photo_url": "",
                    "listing_url": LISTING_HREF,
                    "source": "RentCast",
                },
                {
                    "address": active_address,
                    "city": "Ocala, FL 34471",
                    "sold_price": 265000,
                    "sold_date": "2026-12-01",
                    "sold_date_source": "rentcast",
                    "beds": 3,
                    "baths": 2,
                    "sqft": 1500,
                    "photo_url": "",
                    "listing_url": "",
                    "source": "RentCast",
                },
                {
                    "address": "16 Unknown Unknown, Ocala, FL 34471",
                    "city": "Ocala, FL 34471",
                    "sold_price": 240000,
                    "sold_date": "2026-12-22",
                    "sold_date_source": "",
                    "beds": 3,
                    "baths": 2,
                    "sqft": 1300,
                    "photo_url": "",
                    "listing_url": "",
                    "source": "RentCast",
                },
            ],
        )
        page = self.client.get(f"/d/{saved['token']}")
        self.assertEqual(page.status_code, 200)
        self.assertIn("Nearby comps", page.text)
        self.assertNotIn("Recent sales near you", page.text)
        self.assertIn("Sold Aug 2026", page.text)
        self.assertIn("For sale", page.text)
        self.assertIn("View listing", page.text)
        self.assertIn(LISTING_HREF, page.text)
        self.assertIn(active_listing, page.text)
        self.assertNotIn("Sold Dec 2026", page.text)
        self.assertEqual(
            client_listing_url({"address": ADDRESS, "listing_url": LISTING_HREF}),
            LISTING_HREF,
        )


if __name__ == "__main__":
    unittest.main()
