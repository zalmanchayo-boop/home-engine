"""PR 6: loan officer display names, Street View comps, listing links, sold dates."""
from __future__ import annotations

import os
import tempfile
import unittest
if not os.environ.get("DATA_DIR"):
    os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="homeworth-pr6-")
os.environ.pop("PROPERTY_DATA_API_KEY", None)
os.environ.pop("RENTCAST_API_KEY", None)
os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "0"
os.environ["HOMEWORTH_LO_ALERTS_DISABLED"] = "1"

from fastapi.testclient import TestClient  # noqa: E402

import server  # noqa: E402
from homeworth.providers.rentcast import client_listing_url, normalize_comp  # noqa: E402
from homeworth.services.homeowners import upsert_homeowner  # noqa: E402
from homeworth.services.loan_officers import (  # noqa: E402
    first_name,
    repair_loan_officer_display_names,
    upsert_loan_officer,
)
from homeworth.services.photos import (  # noqa: E402
    aerial_url,
    cached_photo_meta,
    cached_photo_path,
    enrich_comp_photo,
)
from homeworth.store import (  # noqa: E402
    get_loan_officer_by_email,
    month_key,
    reset_tables,
    save_comps,
    save_loan_officer,
)

JPEG = b"\xff\xd8\xff" + (b"\x00" * 1200)
ADMIN = "pr6-admin-token"


class FakeResponse:
    def __init__(self, *, status_code=200, content=b"", text="", payload=None, content_type="image/jpeg"):
        self.status_code = status_code
        self.content = content
        self.text = text
        self._payload = payload if payload is not None else {}
        self.headers = {"content-type": content_type}

    def json(self):
        return self._payload


class LoanOfficerNameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(server.app)

    def setUp(self):
        reset_tables()
        os.environ["HOMEWORTH_ADMIN_TOKEN"] = ADMIN
        os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "0"
        os.environ.pop("HOMEWORTH_DEV_ADMIN", None)

    def _auth(self):
        return {"Authorization": f"Bearer {ADMIN}"}

    def test_upsert_updates_handle_derived_loan_officer_name(self):
        officer = save_loan_officer(
            {
                "name": "Zalmanchayo",
                "email": "zalmanchayo@gmail.com",
                "phone": "917-499-9599",
                "nmls": "1775411",
            }
        )
        self.assertEqual(officer["name"], "Zalmanchayo")
        created = self.client.post(
            "/api/homeworth/homeowners/upsert",
            headers=self._auth(),
            json={
                "name": "Pat Homeowner",
                "email": "pat.homeowner@example.com",
                "address": "100 Sample Road",
                "city": "Ocala",
                "state": "FL",
                "zip": "34471",
                "loan_officer_email": "zalmanchayo@gmail.com",
                "lo_name": "Zalman Chayo",
                "mortgage_balance": 180000,
                "rate": 5.0,
            },
        )
        self.assertEqual(created.status_code, 200)
        saved = get_loan_officer_by_email("zalmanchayo@gmail.com")
        self.assertEqual(saved["name"], "Zalman Chayo")
        dash = self.client.get(f"/d/{created.json()['homeowner']['token']}")
        self.assertEqual(dash.status_code, 200)
        self.assertIn("Zalman Chayo", dash.text)
        self.assertIn("Ask Zalman about this", dash.text)
        self.assertNotIn("Ask Zalmanchayo about this", dash.text)
        self.assertNotIn("Zalmanchayo", dash.text)

    def test_intro_contacts_updates_existing_loan_officer_name(self):
        save_loan_officer({"name": "Zalmanchayo", "email": "zalmanchayo@gmail.com"})
        prospect = self.client.post(
            "/api/homeworth/intro/contacts",
            headers=self._auth(),
            json={
                "name": "Morgan Lee",
                "email": "morgan.lee@example.com",
                "loan_officer_email": "zalmanchayo@gmail.com",
                "lo_name": "Zalman Chayo",
            },
        )
        self.assertEqual(prospect.status_code, 200)
        self.assertEqual(get_loan_officer_by_email("zalmanchayo@gmail.com")["name"], "Zalman Chayo")

    def test_startup_repair_and_admin_edit_fix_display_name(self):
        save_loan_officer({"name": "Zalmanchayo", "email": "zalmanchayo@gmail.com"})
        self.assertEqual(repair_loan_officer_display_names(), 1)
        self.assertEqual(get_loan_officer_by_email("zalmanchayo@gmail.com")["name"], "Zalman Chayo")
        save_loan_officer({"name": "Zalmanchayo", "email": "zalmanchayo@gmail.com"})
        officer = upsert_loan_officer(
            {"loan_officer_email": "zalmanchayo@gmail.com", "lo_name": "Zalman Chayo"}
        )
        self.assertEqual(officer["name"], "Zalman Chayo")
        self.assertEqual(first_name("Zalman Chayo"), "Zalman")
        self.assertEqual(first_name("Zalmanchayo"), "Zalman")

        edited = self.client.post(
            "/api/homeworth/loan-officers/upsert",
            headers=self._auth(),
            json={"loan_officer_email": "zalmanchayo@gmail.com", "lo_name": "Zalman Chayo"},
        )
        self.assertEqual(edited.status_code, 200)
        self.assertEqual(edited.json()["loan_officer"]["name"], "Zalman Chayo")


class CompPhotoAndListingTests(unittest.TestCase):
    def setUp(self):
        reset_tables()
        os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "1"
        os.environ.pop("GOOGLE_MAPS_API_KEY", None)
        os.environ.pop("GOOGLE_STREET_VIEW_API_KEY", None)
        self.address = "200 Cache Road, Ocala, FL 34471"
        path = cached_photo_path(self.address)
        meta = path.with_suffix(".json")
        if path.exists():
            path.unlink()
        if meta.exists():
            meta.unlink()

    def tearDown(self):
        os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "0"
        os.environ.pop("GOOGLE_MAPS_API_KEY", None)
        os.environ.pop("GOOGLE_STREET_VIEW_API_KEY", None)

    def test_street_view_is_fetched_cached_and_preferred_over_aerial(self):
        os.environ["GOOGLE_STREET_VIEW_API_KEY"] = "sv-test-key"
        calls = []

        def fake_get(url, *args, **kwargs):
            calls.append(url)
            if "streetview/metadata" in url:
                self.assertIn("source=outdoor", url)
                return FakeResponse(payload={"status": "OK"}, content_type="application/json", content=b"{}")
            if "/streetview?" in url:
                self.assertIn("size=640x420", url)
                self.assertIn("source=outdoor", url)
                self.assertIn("return_error_code=true", url)
                return FakeResponse(content=JPEG)
            raise RuntimeError("listing lookup blocked")

        photo = enrich_comp_photo(
            {"address": self.address, "lat": 29.18, "lon": -82.14},
            http_get=fake_get,
        )
        self.assertTrue(photo.startswith("/hw-static/comp-cache/"))
        self.assertEqual(cached_photo_meta(self.address).get("source"), "streetview")
        self.assertTrue(any("streetview/metadata" in url for url in calls))
        google_calls = [url for url in calls if "googleapis.com" in url]
        again = enrich_comp_photo({"address": self.address, "lat": 29.18, "lon": -82.14}, http_get=fake_get)
        self.assertEqual(again, photo)
        self.assertEqual([url for url in calls if "googleapis.com" in url], google_calls)
        self.assertFalse(any("World_Imagery" in url for url in calls))

    def test_listing_photo_wins_before_street_view(self):
        os.environ["GOOGLE_STREET_VIEW_API_KEY"] = "sv-test-key"
        listing_url = "https://ssl.cdn-redfin.com/photo/example.jpg"

        def fake_get(url, *args, **kwargs):
            if "location-autocomplete" in url:
                return FakeResponse(
                    text='{"url":"/FL/Ocala/200-Cache-Rd-34471/home/123"}',
                    content_type="application/json",
                    content=b"{}",
                )
            if "redfin.com/FL/Ocala" in url:
                return FakeResponse(
                    text=f'<meta property="og:image" content="{listing_url}">',
                    content_type="text/html",
                    content=b"<html></html>",
                )
            if url == listing_url:
                return FakeResponse(content=JPEG)
            if "googleapis.com" in url:
                raise AssertionError("Street View should not run when a listing photo exists")
            raise RuntimeError(url)

        photo = enrich_comp_photo({"address": self.address, "lat": 29.18, "lon": -82.14}, http_get=fake_get)
        self.assertTrue(photo.startswith("/hw-static/comp-cache/"))
        self.assertEqual(cached_photo_meta(self.address).get("source"), "listing")

    def test_aerial_fallback_zooms_onto_the_lot_and_refreshes_when_street_view_is_configured(self):
        aerial_calls = []

        def aerial_only(url, *args, **kwargs):
            if "World_Imagery" in url:
                aerial_calls.append(url)
                return FakeResponse(content=JPEG)
            raise RuntimeError("skip listing lookup")

        photo = enrich_comp_photo(
            {"address": self.address, "lat": 29.18, "lon": -82.14},
            http_get=aerial_only,
        )
        self.assertTrue(photo.startswith("/hw-static/comp-cache/"))
        self.assertEqual(cached_photo_meta(self.address).get("source"), "aerial")
        self.assertEqual(cached_photo_meta(self.address).get("zoom"), 19)
        tight = aerial_url(29.18, -82.14, zoom=19)
        wide = aerial_url(29.18, -82.14, zoom=16)
        self.assertEqual(aerial_calls[0], tight)
        self.assertNotEqual(tight, wide)

        os.environ["GOOGLE_MAPS_API_KEY"] = "maps-test-key"
        street_calls = []

        def street_after_aerial(url, *args, **kwargs):
            street_calls.append(url)
            if "streetview/metadata" in url:
                return FakeResponse(payload={"status": "OK"}, content_type="application/json", content=b"{}")
            if "/streetview?" in url:
                return FakeResponse(content=JPEG)
            raise RuntimeError("listing lookup blocked")

        refreshed = enrich_comp_photo(
            {"address": self.address, "lat": 29.18, "lon": -82.14, "photo_url": photo},
            http_get=street_after_aerial,
        )
        self.assertEqual(refreshed, photo)
        self.assertEqual(cached_photo_meta(self.address).get("source"), "streetview")
        self.assertTrue(any("streetview/metadata" in url for url in street_calls))
        self.assertFalse(any("World_Imagery" in url for url in street_calls))

    def test_dashboard_uses_view_listing_and_hides_unverified_sold_dates(self):
        os.environ["HOMEWORTH_ADMIN_TOKEN"] = ADMIN
        os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "0"
        saved = upsert_homeowner(
            {
                "name": "Casey Ng",
                "email": "casey.ng@example.com",
                "address": "100 Sample Road",
                "city": "Ocala",
                "state": "FL",
                "zip": "34471",
                "mortgage_balance": 180000,
                "rate": 5.0,
            }
        )
        save_comps(
            saved["property_key"],
            month_key(),
            [
                {
                    "address": "12 Sale St, Ocala, FL 34471",
                    "city": "Ocala, FL 34471",
                    "sold_price": 250000,
                    "sold_date": "2026-12-22",
                    "sold_date_source": "",
                    "beds": 3,
                    "baths": 2,
                    "sqft": 1400,
                    "photo_url": "",
                    "listing_url": "https://www.google.com/maps/search/?api=1&query=12+Sale+St",
                    "source": "RentCast",
                }
            ],
        )
        client = TestClient(server.app)
        page = client.get(f"/d/{saved['token']}")
        self.assertEqual(page.status_code, 200)
        self.assertIn("12 Sale St", page.text)
        self.assertIn("View listing", page.text)
        self.assertNotIn("View on RentCast", page.text)
        self.assertIn("https://www.zillow.com/homes/12-Sale-St-Ocala-FL-34471_rb/", page.text)
        self.assertNotIn("Sold Dec 2026", page.text)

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
                    "listing_url": "",
                    "source": "RentCast",
                }
            ],
        )
        verified = client.get(f"/d/{saved['token']}")
        self.assertIn("Sold Aug 2026", verified.text)
        self.assertEqual(
            client_listing_url({"address": "12 Sale St, Ocala, FL 34471", "listing_url": ""}),
            "https://www.zillow.com/homes/12-Sale-St-Ocala-FL-34471_rb/",
        )
        dated = normalize_comp(
            {
                "formattedAddress": "10 Sale St, Brooklyn, NY 11215",
                "price": 900000,
                "lastSaleDate": "2026-08-14T00:00:00.000Z",
            }
        )
        self.assertEqual(dated["sold_date_source"], "rentcast")
        self.assertTrue(dated["listing_url"].startswith("https://www.zillow.com/homes/"))


if __name__ == "__main__":
    unittest.main()
