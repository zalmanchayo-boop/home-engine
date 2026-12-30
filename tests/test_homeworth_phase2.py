"""Phase 2 coverage: RentCast monthly cache, Resend digests, admin, and Bigin sync."""
from __future__ import annotations

import os
import tempfile
import unittest
from datetime import date
from unittest.mock import patch

if not os.environ.get("DATA_DIR"):
    os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="homeworth-phase2-")
os.environ.pop("PROPERTY_DATA_API_KEY", None)
os.environ.pop("RENTCAST_API_KEY", None)
os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "0"

from fastapi.testclient import TestClient  # noqa: E402

import server  # noqa: E402
from homeworth.providers.rentcast import parse_avm  # noqa: E402
from homeworth.seed import by_scenario  # noqa: E402
from homeworth.services.digest import send_due_digests, send_monthly_digest  # noqa: E402
from homeworth.services.homeowners import import_homeowners_csv, upsert_homeowner  # noqa: E402
from tests.homeworth_fixtures import real_homeowner  # noqa: E402
from homeworth.store import (  # noqa: E402
    api_usage_summary,
    get_cached_comps,
    get_homeowner_by_email,
    list_export_events,
    month_key,
    reset_tables,
)

AVM_PAYLOAD = {
    "price": 1250000,
    "priceRangeLow": 1180000,
    "priceRangeHigh": 1320000,
    "subjectProperty": {"formattedAddress": "217 Hancock Street, Brooklyn, NY 11216"},
    "comparables": [
        {
            "formattedAddress": "100 Test Ave, Brooklyn, NY 11216",
            "city": "Brooklyn",
            "state": "NY",
            "zipCode": "11216",
            "price": 1195000,
            "bedrooms": 3,
            "bathrooms": 2,
            "squareFootage": 1600,
            "distance": 0.3,
            "removedDate": "2026-11-12T00:00:00.000Z",
        },
        {
            "formattedAddress": "88 Sample St, Brooklyn, NY 11216",
            "city": "Brooklyn",
            "state": "NY",
            "zipCode": "11216",
            "price": 990000,
            "bedrooms": 2,
            "bathrooms": 1,
            "squareFootage": 1200,
            "distance": 0.5,
            "listedDate": "2026-10-01T00:00:00.000Z",
        },
    ],
}


class FakeResponse:
    def __init__(self, payload, status_code=200):
        self._payload = payload
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"http {self.status_code}")

    def json(self):
        return self._payload


class Phase2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(server.app)

    def setUp(self):
        reset_tables()
        self._rentcast = os.environ.get("RENTCAST_API_KEY")
        self._resend = os.environ.get("RESEND_API_KEY")
        self._admin = os.environ.get("HOMEWORTH_ADMIN_TOKEN")
        self._dev = os.environ.get("HOMEWORTH_DEV_ADMIN")
        os.environ.pop("RENTCAST_API_KEY", None)
        os.environ["HOMEWORTH_ADMIN_TOKEN"] = "phase2-admin-token"
        os.environ.pop("HOMEWORTH_DEV_ADMIN", None)
        os.environ["RESEND_API_KEY"] = "re_test_key"
        os.environ["HOMEWORTH_BASE_URL"] = "https://home-engine.onrender.com"
        os.environ["HOMEWORTH_LO_ALERTS_DISABLED"] = "1"
        os.environ.pop("HOMEWORTH_REPLY_TO", None)
        self.rentcast_calls = []
        self.resend_calls = []

    def tearDown(self):
        for key, value in (
            ("RENTCAST_API_KEY", self._rentcast),
            ("RESEND_API_KEY", self._resend),
            ("HOMEWORTH_ADMIN_TOKEN", self._admin),
            ("HOMEWORTH_DEV_ADMIN", self._dev),
        ):
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value

    def _auth(self):
        return {"Authorization": "Bearer phase2-admin-token"}

    def _fake_rentcast(self, *args, **kwargs):
        self.rentcast_calls.append({"args": args, "kwargs": kwargs})
        return FakeResponse(AVM_PAYLOAD)

    def _fake_resend(self, *args, **kwargs):
        self.resend_calls.append({"args": args, "kwargs": kwargs})
        return FakeResponse({"id": "email_123"})

    def test_demo_mode_without_keys_keeps_sample_dashboard(self):
        token = by_scenario("pmi_removal")["token"]
        page = self.client.get(f"/d/{token}")
        self.assertEqual(page.status_code, 200)
        self.assertIn("$1,095,000", page.text)
        self.assertIn("Nearby comps", page.text)
        self.assertEqual(self.client.get("/digest-demo").status_code, 200)
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_click_to_reveal_calls_rentcast_once_per_month(self):
        os.environ["RENTCAST_API_KEY"] = "rc_test"
        homeowner = by_scenario("pmi_removal")
        token = homeowner["token"]
        email = self.client.get(f"/digest-demo/email/{token}")
        self.assertEqual(email.status_code, 200)
        self.assertEqual(self.rentcast_calls, [])
        self.assertEqual(api_usage_summary()["calls"], 0)

        with patch("homeworth.providers.rentcast.httpx.get", side_effect=self._fake_rentcast):
            first = self.client.get(f"/d/{token}")
            self.assertEqual(first.status_code, 200)
            self.assertIn("$1,250,000", first.text)
            self.assertIn("100 Test Ave", first.text)
            self.assertEqual(len(self.rentcast_calls), 1)
            self.assertEqual(api_usage_summary()["calls"], 1)
            comps = get_cached_comps(homeowner["property_key"])
            self.assertGreaterEqual(len(comps), 2)
            self.assertEqual(comps[0]["sold_price"], 1195000)
            self.assertEqual(comps[0]["source"], "RentCast")

            tuned = self.client.post(f"/api/hw/{token}/value-feedback", json={"vote": "too_low"})
            self.assertEqual(tuned.status_code, 200)
            second = self.client.get(f"/d/{token}")
            self.assertIn('data-cache-hit="1"', second.text)
            self.assertEqual(len(self.rentcast_calls), 1)
            self.assertEqual(api_usage_summary()["calls"], 1)

    def test_email_send_burns_zero_rentcast_and_blocks_duplicates(self):
        os.environ["RENTCAST_API_KEY"] = "rc_test"
        homeowner = real_homeowner(email="priya.live@example.com", name="Priya Live", zip="11209")
        self.assertIsNotNone(homeowner)
        with patch("homeworth.providers.rentcast.httpx.get", side_effect=self._fake_rentcast), patch(
            "homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend
        ):
            preview = send_monthly_digest(homeowner["id"], dry_run=True)
            self.assertTrue(preview["ok"])
            self.assertTrue(preview["dry_run"])
            self.assertIn("https://home-engine.onrender.com/d/", preview["html"])
            self.assertIn("See your value", preview["html"])
            self.assertEqual(self.rentcast_calls, [])
            self.assertEqual(self.resend_calls, [])

            sent = send_monthly_digest(homeowner["id"], dry_run=False)
            self.assertTrue(sent["ok"])
            self.assertEqual(len(self.resend_calls), 1)
            self.assertEqual(self.rentcast_calls, [])
            self.assertEqual(api_usage_summary()["calls"], 0)
            payload = self.resend_calls[0]["kwargs"]["json"]
            self.assertNotEqual(payload.get("reply_to"), "zchayo@mfmbankers.com")
            self.assertTrue(str(payload.get("text") or "").strip())
            self.assertIn("https://home-engine.onrender.com/", payload["html"])

            again = send_monthly_digest(homeowner["id"], dry_run=False)
            self.assertTrue(again.get("skipped"))
            self.assertEqual(len(self.resend_calls), 1)

            batch = send_due_digests(month_key(), dry_run=True)
            self.assertEqual(batch["rentcast_calls"], 0)
            self.assertEqual(self.rentcast_calls, [])

    def test_upsert_csv_events_and_admin_auth(self):
        denied = self.client.get("/api/homeworth/events")
        self.assertEqual(denied.status_code, 401)

        os.environ.pop("HOMEWORTH_ADMIN_TOKEN", None)
        unset = self.client.get("/api/homeworth/status")
        self.assertEqual(unset.status_code, 401)
        self.assertIn("HOMEWORTH_ADMIN_TOKEN", unset.json()["message"])
        os.environ["HOMEWORTH_DEV_ADMIN"] = "1"
        local = self.client.get("/admin/homeworth")
        self.assertEqual(local.status_code, 200)
        self.assertIn("HomeWorth Admin", local.text)
        os.environ.pop("HOMEWORTH_DEV_ADMIN", None)
        os.environ["HOMEWORTH_ADMIN_TOKEN"] = "phase2-admin-token"

        created = self.client.post(
            "/api/homeworth/homeowners/upsert",
            headers=self._auth(),
            json={
                "name": "Amina Brooks",
                "email": "amina.brooks@example.com",
                "address": "12 Prospect Park West",
                "city": "Brooklyn",
                "state": "NY",
                "zip": "11215",
                "purchase_price": 1400000,
                "mortgage_balance": 820000,
                "rate": 5.75,
                "bigin_contact_id": "bigin-99",
            },
        )
        self.assertEqual(created.status_code, 200)
        body = created.json()
        self.assertTrue(body["dashboard_path"].startswith("/d/"))
        token = body["homeowner"]["token"]
        dash = self.client.get(f"/d/{token}")
        self.assertEqual(dash.status_code, 200)

        again = self.client.post(
            "/api/homeworth/homeowners/upsert",
            headers=self._auth(),
            json={
                "email": "amina.brooks@example.com",
                "name": "Amina Brooks",
                "address": "12 Prospect Park West",
                "city": "Brooklyn",
                "state": "NY",
                "zip": "11215",
                "bigin_contact_id": "bigin-99",
            },
        )
        self.assertEqual(again.json()["homeowner"]["token"], token)

        csv_text = (
            "name,email,address,city,state,zip,purchase_price,mortgage_balance,rate\n"
            "Noah Feld,noah.feld@example.com,9 Lincoln Place,Brooklyn,NY,11217,990000,610000,6.1\n"
        )
        imported = import_homeowners_csv(csv_text)
        self.assertEqual(imported["imported"], 1)
        self.assertTrue(get_homeowner_by_email("noah.feld@example.com"))

        self.client.post(f"/api/hw/{token}/value-feedback", json={"vote": "custom", "tunedValue": 1500000})
        self.client.post(f"/api/hw/{token}/event", json={"eventType": "expert_opinion", "detail": "Want an expert opinion"})
        self.client.post(f"/api/hw/{token}/cta", json={"intent": "ask_question"})
        self.client.post(f"/api/hw/{token}/event", json={"eventType": "refi_tap", "detail": "Refinance card"})
        events = self.client.get("/api/homeworth/events?unsynced=1", headers=self._auth())
        self.assertEqual(events.status_code, 200)
        kinds = {row["intent"] for row in events.json()["events"]}
        self.assertIn("tune_value", kinds)
        self.assertIn("expert_opinion_requested", kinds)
        self.assertIn("ask_advisor", kinds)
        self.assertIn("refi_tap", kinds)
        ids = [row["id"] for row in events.json()["events"]]
        marked = self.client.post(
            "/api/homeworth/events/mark-synced",
            headers=self._auth(),
            json={"ids": ids},
        )
        self.assertEqual(marked.status_code, 200)
        leftover = self.client.get("/api/homeworth/events?unsynced=1", headers=self._auth())
        leftover_ids = {row["id"] for row in leftover.json()["events"]}
        self.assertTrue(set(ids).isdisjoint(leftover_ids))

        send = self.client.post(
            "/api/homeworth/digests/send",
            headers=self._auth(),
            json={"homeowner_id": body["homeowner"]["id"], "dry_run": True},
        )
        self.assertEqual(send.status_code, 200)
        self.assertTrue(send.json()["dry_run"])
        self.assertEqual(send.json()["rentcast_calls"], 0)

        admin = self.client.get("/admin/homeworth?token=phase2-admin-token")
        self.assertEqual(admin.status_code, 200)
        self.assertIn("Amina Brooks", admin.text)
        self.assertIn("RentCast pulls", admin.text)
        self.assertIn("Monthly batch send", admin.text)

    def test_parse_avm_maps_price_fields_and_comps(self):
        estimate = parse_avm(AVM_PAYLOAD, property_key="hw-test", address="217 Hancock Street")
        self.assertEqual(estimate.value, 1250000)
        self.assertEqual(estimate.value_low, 1180000)
        self.assertEqual(estimate.value_high, 1320000)
        self.assertEqual(len(estimate.comps), 2)
        self.assertEqual(estimate.comps[0]["beds"], 3)

    def test_query_token_and_bearer_both_work(self):
        bearer = self.client.get("/api/homeworth/status", headers=self._auth())
        self.assertEqual(bearer.status_code, 200)
        query = self.client.get("/api/homeworth/status?token=phase2-admin-token")
        self.assertEqual(query.status_code, 200)
        self.assertEqual(self.client.get("/api/homeworth/status?token=wrong").status_code, 401)


if __name__ == "__main__":
    unittest.main()
