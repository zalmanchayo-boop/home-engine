"""Email deliverability: List-Unsubscribe, one-click POST, plain text, Reply-To."""
from __future__ import annotations

import os
import tempfile
import unittest
from unittest.mock import patch

if not os.environ.get("DATA_DIR"):
    os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="homeworth-deliverability-")
os.environ.pop("PROPERTY_DATA_API_KEY", None)
os.environ.pop("RENTCAST_API_KEY", None)
os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "0"
os.environ["HOMEWORTH_LO_ALERTS_DISABLED"] = "1"
os.environ.pop("HOMEWORTH_AUTO_SCHEDULER", None)

from fastapi.testclient import TestClient  # noqa: E402

import server  # noqa: E402
from homeworth.fmt import money, percent  # noqa: E402
from homeworth.seed import by_scenario  # noqa: E402
from homeworth.services.digest import send_monthly_digest  # noqa: E402
from homeworth.services.lo_alerts import maybe_send_instant_alert  # noqa: E402
from homeworth.services.market_pulse import send_market_pulse  # noqa: E402
from tests.homeworth_fixtures import real_homeowner  # noqa: E402
from homeworth.store import (  # noqa: E402
    get_homeowner_by_email,
    get_homeowner_by_id,
    get_monthly_valuation,
    reset_tables,
    save_zip_market,
)
from providers.base import PropertyValuation  # noqa: E402


class FakeResponse:
    def __init__(self, payload=None, status_code=200):
        self._payload = payload or {"id": "email_deliverability"}
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"http {self.status_code}")

    def json(self):
        return self._payload


class DeliverabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ["HOMEWORTH_ADMIN_TOKEN"] = "deliverability-admin-token"
        os.environ["HOMEWORTH_BASE_URL"] = "https://myhomeequitynow.com"
        os.environ["HOMEWORTH_FROM_EMAIL"] = "HomeWorth <hello@myhomeequitynow.com>"
        os.environ["RESEND_API_KEY"] = "re_test_deliverability"
        cls.client = TestClient(server.app)

    def setUp(self):
        reset_tables()
        os.environ["HOMEWORTH_ADMIN_TOKEN"] = "deliverability-admin-token"
        os.environ["HOMEWORTH_BASE_URL"] = "https://myhomeequitynow.com"
        os.environ["HOMEWORTH_FROM_EMAIL"] = "HomeWorth <hello@myhomeequitynow.com>"
        os.environ["RESEND_API_KEY"] = "re_test_deliverability"
        os.environ.pop("HOMEWORTH_REPLY_TO", None)
        os.environ.pop("RENTCAST_API_KEY", None)
        os.environ["HOMEWORTH_LO_ALERTS_DISABLED"] = "1"
        self.resend_calls = []

    def _fake_resend(self, url, headers=None, json=None, timeout=None):
        self.resend_calls.append({"url": url, "headers": headers, "json": json})
        return FakeResponse()

    def _payload(self):
        self.assertTrue(self.resend_calls)
        return self.resend_calls[-1]["json"]

    def test_digest_and_market_pulse_send_one_click_unsubscribe_headers(self):
        homeowner = real_homeowner()
        save_zip_market(
            homeowner["zip"],
            {
                "zip": homeowner["zip"],
                "median_price": 910000,
                "median_ppsf": 620,
                "median_dom": 21,
                "listing_count": 14,
                "as_of": "2026-12-10",
                "source": "rentcast_market",
                "fetched_at": 1,
            },
        )
        expected = f"<https://myhomeequitynow.com/unsubscribe/{homeowner['token']}>"
        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            digest = send_monthly_digest(homeowner["id"], dry_run=False)
            self.assertTrue(digest["ok"])
            digest_headers = self._payload()["headers"]
            self.assertEqual(digest_headers["List-Unsubscribe"], expected)
            self.assertEqual(digest_headers["List-Unsubscribe-Post"], "List-Unsubscribe=One-Click")

            pulse = send_market_pulse(homeowner["id"], dry_run=False)
            self.assertTrue(pulse["ok"])
            pulse_headers = self._payload()["headers"]
            self.assertEqual(pulse_headers["List-Unsubscribe"], expected)
            self.assertEqual(pulse_headers["List-Unsubscribe-Post"], "List-Unsubscribe=One-Click")

    def test_post_one_click_unsubscribe_persists_without_auth(self):
        homeowner = get_homeowner_by_email(by_scenario("refinance")["email"])
        first = self.client.post(
            f"/unsubscribe/{homeowner['token']}",
            content="List-Unsubscribe=One-Click",
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        self.assertIn(first.status_code, {200, 204})
        saved = get_homeowner_by_id(homeowner["id"])
        self.assertTrue(saved["email_suppressed"])
        self.assertEqual(saved["suppressed_reason"], "unsubscribed")

        again = self.client.post(f"/unsubscribe/{homeowner['token']}")
        self.assertIn(again.status_code, {200, 204})
        saved = get_homeowner_by_id(homeowner["id"])
        self.assertTrue(saved["email_suppressed"])

        page = self.client.get(f"/unsubscribe/{homeowner['token']}")
        self.assertEqual(page.status_code, 200)
        self.assertIn("unsubscribed", page.text)

    def test_plain_text_fallback_on_homeowner_and_lo_emails(self):
        homeowner = real_homeowner()

        class _FixedValuation:
            def estimate_value(self, *, property_key, address=None):
                return PropertyValuation(
                    property_key=property_key,
                    address=address or homeowner["address"],
                    value=1_250_000,
                    value_low=1_180_000,
                    value_high=1_320_000,
                    source="test",
                )

        valuation = get_monthly_valuation(
            homeowner["property_key"],
            homeowner["address"],
            _FixedValuation(),
        )
        save_zip_market(
            homeowner["zip"],
            {
                "zip": homeowner["zip"],
                "median_dom": 22,
                "listing_count": 11,
                "fetched_at": 1,
            },
        )
        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            send_monthly_digest(homeowner["id"], dry_run=False)
            digest_text = self._payload()["text"]
            self.assertTrue(digest_text.strip())
            self.assertIn(f"Hi {homeowner['first_name']}", digest_text)
            self.assertIn("home value estimate is ready", digest_text)
            self.assertIn(f"/d/{homeowner['token']}?src=email", digest_text)
            self.assertIn("Zalman Chayo", digest_text)
            self.assertIn("NMLS #1775411", digest_text)
            self.assertIn("Meadowbrook Financial Mortgage Bankers Corp. NMLS #177308", digest_text)
            self.assertIn("Equal Housing Lender", digest_text)
            self.assertIn(f"/unsubscribe/{homeowner['token']}", digest_text)
            self.assertNotIn(money(valuation.value), digest_text)
            self.assertNotIn(str(int(valuation.value)), digest_text)
            equity_pct = None
            balance = homeowner.get("mortgage_balance") or homeowner.get("loan_amount")
            if valuation.value and balance:
                equity_pct = max(0.0, (float(valuation.value) - float(balance)) / float(valuation.value))
            if equity_pct is not None:
                self.assertNotIn(percent(equity_pct, 0), digest_text)
                self.assertNotIn(f"{round(equity_pct * 100)}%", digest_text)
            self.assertNotIn("Illustrated equity", digest_text)
            self.assertNotIn("Estimated home value", digest_text)

            send_market_pulse(homeowner["id"], dry_run=False)
            pulse_text = self._payload()["text"]
            self.assertTrue(pulse_text.strip())
            self.assertIn(f"/unsubscribe/{homeowner['token']}", pulse_text)

        os.environ.pop("HOMEWORTH_LO_ALERTS_DISABLED", None)
        os.environ["HOMEWORTH_LO_ALERTS_SYNC"] = "1"
        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            alert = maybe_send_instant_alert(homeowner, "dashboard_open", force=True)
            self.assertTrue(alert.get("ok"))
            lo_payload = self._payload()
            self.assertTrue(str(lo_payload.get("text") or "").strip())
            self.assertEqual(lo_payload["to"], ["zalman@wecanlendit.com"])

    def test_default_reply_to_avoids_cross_domain_mismatch(self):
        homeowner = real_homeowner(email="daniel.live@example.com", name="Daniel Live")
        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            send_monthly_digest(homeowner["id"], dry_run=False)
        payload = self._payload()
        self.assertEqual(payload["from"], "Zalman Chayo <hello@myhomeequitynow.com>")
        reply = payload.get("reply_to")
        if reply:
            self.assertIn("myhomeequitynow.com", reply)
            self.assertNotIn("mfmbankers.com", reply)
        else:
            self.assertNotIn("reply_to", payload)

        os.environ["HOMEWORTH_REPLY_TO"] = "zchayo@mfmbankers.com"
        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            send_monthly_digest(homeowner["id"], dry_run=False, force=True)
        self.assertEqual(self._payload()["reply_to"], "zchayo@mfmbankers.com")
        os.environ.pop("HOMEWORTH_REPLY_TO", None)
