"""Homebot-parity upgrades: sender/headshot, click-to-reveal, ZIP pulse, snapshots, temperature, break-even."""
from __future__ import annotations

import os
import tempfile
import unittest
from datetime import datetime
from unittest.mock import patch
from zoneinfo import ZoneInfo

if not os.environ.get("DATA_DIR"):
    os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="homeworth-parity-")
os.environ.pop("PROPERTY_DATA_API_KEY", None)
os.environ.pop("RENTCAST_API_KEY", None)
os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "0"
os.environ["HOMEWORTH_LO_ALERTS_DISABLED"] = "1"
os.environ.pop("HOMEWORTH_AUTO_SCHEDULER", None)

from fastapi.testclient import TestClient  # noqa: E402

import server  # noqa: E402
from homeworth.config import homeowner_from_email  # noqa: E402
from homeworth.fmt import money  # noqa: E402
from homeworth.report import Assumptions, build_report  # noqa: E402
from homeworth.seed import by_scenario  # noqa: E402
from homeworth.services.cron import due_jobs, period_key_for, run_job  # noqa: E402
from homeworth.services.digest import send_monthly_digest  # noqa: E402
from homeworth.services.market import classify_market_temperature  # noqa: E402
from homeworth.services.market_pulse import send_due_market_pulses, send_market_pulse  # noqa: E402
from tests.homeworth_fixtures import real_homeowner  # noqa: E402
from homeworth.store import (  # noqa: E402
    get_homeowner_by_email,
    get_monthly_valuation,
    latest_cached_valuation,
    list_avm_snapshots,
    month_key,
    record_avm_snapshot,
    reset_tables,
    save_zip_market,
    suppress_homeowner_email,
)
from providers.demo import DemoProvider  # noqa: E402

ET = ZoneInfo("America/New_York")
ADMIN = "parity-admin-token"
BANNED = ("stress-free", "stress free", "guaranteed", "deals that actually get done")
SETTINGS = {
    "national_rate": "6.30",
    "national_source": "Freddie Mac PMMS (test)",
    "heloc_rate": "7.99",
    "national_asof": "2026-12-17",
}


class FakeResponse:
    def __init__(self, payload=None, status_code=200):
        self._payload = payload or {"id": "email_parity"}
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"http {self.status_code}")

    def json(self):
        return self._payload


class HomebotParityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ["HOMEWORTH_ADMIN_TOKEN"] = ADMIN
        os.environ["HOMEWORTH_BASE_URL"] = "https://myhomeequitynow.com"
        os.environ["HOMEWORTH_FROM_EMAIL"] = "HomeWorth <hello@myhomeequitynow.com>"
        os.environ["HOMEWORTH_REPLY_TO"] = "zchayo@mfmbankers.com"
        os.environ["RESEND_API_KEY"] = "re_test_parity"
        cls.client = TestClient(server.app)

    def setUp(self):
        reset_tables()
        os.environ["HOMEWORTH_ADMIN_TOKEN"] = ADMIN
        os.environ["HOMEWORTH_BASE_URL"] = "https://myhomeequitynow.com"
        os.environ["HOMEWORTH_FROM_EMAIL"] = "HomeWorth <hello@myhomeequitynow.com>"
        os.environ.pop("HOMEWORTH_ADVISOR_NAME", None)
        os.environ.pop("RENTCAST_API_KEY", None)
        self.resend_calls = []
        self.rentcast_calls = []

    def _fake_resend(self, url, headers=None, json=None, timeout=None):
        self.resend_calls.append({"url": url, "headers": headers, "json": json})
        return FakeResponse()

    def _fake_rentcast(self, *args, **kwargs):
        self.rentcast_calls.append({"args": args, "kwargs": kwargs})
        raise AssertionError("RentCast should not be called")

    def test_homeowner_email_uses_advisor_sender_and_headshot(self):
        homeowner = real_homeowner()
        self.assertEqual(homeowner_from_email(), "Zalman Chayo <hello@myhomeequitynow.com>")
        html = send_monthly_digest(homeowner["id"], dry_run=True)["html"]
        self.assertIn("https://myhomeequitynow.com/hw-static/zalman-headshot.jpg", html)
        self.assertIn("Zalman Chayo", html)
        self.assertIn("NMLS #1775411", html)
        self.assertIn("Meadowbrook Financial Mortgage Bankers Corp. NMLS #177308", html)
        self.assertIn("Equal Housing Lender", html)
        photo = self.client.get("/hw-static/zalman-headshot.jpg")
        self.assertEqual(photo.status_code, 200)
        self.assertEqual(photo.headers["content-type"], "image/jpeg")
        self.assertGreater(len(photo.content), 1000)

        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            sent = send_monthly_digest(homeowner["id"], dry_run=False)
        self.assertTrue(sent["ok"])
        payload = self.resend_calls[0]["json"]
        self.assertEqual(payload["from"], "Zalman Chayo <hello@myhomeequitynow.com>")
        self.assertEqual(payload["reply_to"], "zchayo@mfmbankers.com")
        self.assertIn("zalman-headshot.jpg", payload["html"])

        os.environ["HOMEWORTH_ADVISOR_NAME"] = "Alex Advisor"
        self.assertEqual(homeowner_from_email(), "Alex Advisor <hello@myhomeequitynow.com>")

    def test_monthly_digest_is_click_to_reveal_without_value_or_equity_leak(self):
        homeowner = get_homeowner_by_email(by_scenario("high_equity_low_rate")["email"])
        valuation = get_monthly_valuation(
            homeowner["property_key"],
            homeowner["address"],
            DemoProvider(),
        )
        preview = send_monthly_digest(homeowner["id"], dry_run=True)
        html = preview["html"]
        subject = preview["subject"]
        self.assertIn("See your value", html)
        self.assertIn(f"/d/{homeowner['token']}?src=email", html)
        self.assertIn("home value estimate is ready", html)
        self.assertIn("home value estimate is ready", subject)
        self.assertIn("Your home report has been updated for", html)
        self.assertNotIn(money(valuation.value), html)
        self.assertNotIn(str(int(valuation.value)), html)
        self.assertNotIn("Illustrated equity", html)
        self.assertNotIn("Estimated home value", html)
        self.assertNotIn("illustrated as equity", html)
        self.assertNotIn("% of this home", html)
        own_value = money(valuation.value)
        self.assertNotIn(own_value, subject)
        preheader = html.split("<table", 1)[0]
        self.assertNotIn(own_value, preheader)
        self.assertIn("Nearby comps", html)
        for phrase in BANNED:
            self.assertNotIn(phrase, html.lower())
            self.assertNotIn(phrase, subject.lower())

        with patch("homeworth.providers.rentcast.httpx.get", side_effect=self._fake_rentcast):
            send_monthly_digest(homeowner["id"], dry_run=True)
        self.assertEqual(self.rentcast_calls, [])
        self.assertEqual(preview["rentcast_calls"], 0)

    def test_market_temperature_thresholds_and_partial_fields(self):
        hot = classify_market_temperature(median_dom=18)
        balanced = classify_market_temperature(median_dom=45)
        cool = classify_market_temperature(median_dom=72)
        self.assertEqual(hot["key"], "hot")
        self.assertEqual(hot["market"], "Seller's market")
        self.assertEqual(balanced["key"], "balanced")
        self.assertEqual(cool["key"], "cool")
        self.assertEqual(cool["market"], "Buyer's market")
        self.assertEqual(classify_market_temperature(median_dom=None, listing_count=8)["key"], "hot")
        self.assertEqual(classify_market_temperature(listing_count=22)["key"], "balanced")
        self.assertEqual(classify_market_temperature(listing_count=48)["key"], "cool")
        self.assertIsNone(classify_market_temperature())
        self.assertIsNone(classify_market_temperature(median_dom="n/a", listing_count=""))

    def test_midmonth_zip_pulse_uses_cache_skips_missing_and_never_calls_rentcast(self):
        homeowner = real_homeowner(email="priya.live@example.com", name="Priya Live", zip="11209")
        skipped = send_market_pulse(homeowner["id"], dry_run=True)
        self.assertTrue(skipped.get("skipped"))
        self.assertEqual(skipped.get("reason"), "no_cached_market")
        self.assertEqual(skipped.get("rentcast_calls"), 0)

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
        preview = send_market_pulse(homeowner["id"], dry_run=True)
        self.assertTrue(preview["ok"])
        self.assertFalse(preview.get("skipped"))
        self.assertEqual(preview["rentcast_calls"], 0)
        self.assertIn("11209 market update: Hot market this month", preview["subject"])
        self.assertIn("See 11209 report", preview["html"])
        self.assertIn(f"/d/{homeowner['token']}?src=market_email#market", preview["html"])
        self.assertIn("Hot · Seller", preview["html"])
        self.assertIn("market", preview["html"])
        self.assertNotIn("Illustrated equity", preview["html"])
        cached = latest_cached_valuation(homeowner["property_key"])
        if cached:
            self.assertNotIn(money(cached["value"]), preview["html"])

        with patch("homeworth.providers.rentcast.httpx.get", side_effect=self._fake_rentcast), patch(
            "homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend
        ):
            sent = send_market_pulse(homeowner["id"], dry_run=False)
            self.assertTrue(sent["ok"])
            self.assertEqual(self.rentcast_calls, [])
            self.assertEqual(self.resend_calls[0]["json"]["from"], "Zalman Chayo <hello@myhomeequitynow.com>")
            again = send_market_pulse(homeowner["id"], dry_run=False)
            self.assertTrue(again.get("skipped"))
            self.assertEqual(again.get("reason"), "already_sent")

        suppress_homeowner_email(homeowner_id=homeowner["id"], reason="unsubscribed")
        blocked = send_market_pulse(homeowner["id"], dry_run=False, force=True)
        self.assertTrue(blocked.get("skipped"))
        self.assertEqual(blocked.get("reason"), "suppressed")

        mid_month = datetime(2026, 12, 15, 9, 30, tzinfo=ET)
        self.assertIn("market_pulse", due_jobs(mid_month))
        self.assertEqual(period_key_for("market_pulse", mid_month), "2026-12")
        early = datetime(2026, 12, 15, 9, 0, tzinfo=ET)
        self.assertNotIn("market_pulse", due_jobs(early))
        dry = run_job("market_pulse", dry_run=True, when=mid_month)
        self.assertTrue(dry["ok"])
        self.assertEqual(dry["result"]["rentcast_calls"], 0)

        batch = send_due_market_pulses(month_key(), dry_run=True)
        self.assertEqual(batch["rentcast_calls"], 0)

        denied = self.client.post("/api/homeworth/market-pulse/send", json={"dry_run": True})
        self.assertEqual(denied.status_code, 401)
        api = self.client.post(
            "/api/homeworth/market-pulse/send",
            headers={"X-Admin-Token": ADMIN},
            json={"dry_run": True, "homeowner_id": homeowner["id"]},
        )
        self.assertEqual(api.status_code, 200)

    def test_avm_snapshots_drive_tracked_chart_and_keep_illustrative_fallback(self):
        homeowner = get_homeowner_by_email(by_scenario("high_equity_low_rate")["email"])
        valuation = get_monthly_valuation(
            homeowner["property_key"],
            homeowner["address"],
            DemoProvider(),
        )
        snaps = list_avm_snapshots(homeowner["property_key"])
        self.assertEqual(len(snaps), 1)
        self.assertEqual(snaps[0]["snapshot_month"], month_key())
        self.assertEqual(snaps[0]["estimated_value"], float(valuation.value))

        report = build_report(
            homeowner,
            valuation,
            cache_hit=True,
            settings=SETTINGS,
            assumptions=Assumptions(),
        )
        self.assertEqual(report["history_kind"], "tracked")
        self.assertEqual(report["history"][0]["value"], 1_280_000)
        self.assertEqual(report["history"][-1]["value"], round(valuation.value))
        self.assertIn("Tracked monthly estimates", report["history_label"])

        bare = dict(homeowner)
        bare["purchase_price"] = None
        bare["purchase_date"] = None
        fallback = build_report(
            bare,
            valuation,
            cache_hit=True,
            settings=SETTINGS,
            assumptions=Assumptions(),
        )
        # One real snapshot and no purchase price stays on the illustrative path.
        self.assertEqual(fallback["history_kind"], "illustrative")
        self.assertIn("Illustrative path", fallback["history_label"])

        record_avm_snapshot(homeowner["property_key"], "2026-11", 2_080_000, source="demo")
        tracked = build_report(
            homeowner,
            valuation,
            cache_hit=True,
            settings=SETTINGS,
            assumptions=Assumptions(),
        )
        months = [point["t"] for point in tracked["history"]]
        self.assertIn("2026-11", months)
        self.assertEqual(tracked["history_kind"], "tracked")
        bare_tracked = build_report(
            bare,
            valuation,
            cache_hit=True,
            settings=SETTINGS,
            assumptions=Assumptions(),
        )
        self.assertEqual(bare_tracked["history_kind"], "tracked")

        page = self.client.get(f"/d/{homeowner['token']}")
        self.assertEqual(page.status_code, 200)
        self.assertIn("Tracked monthly estimates", page.text)
        self.assertIn('id="market"', page.text)
        self.assertIn("market temperature", page.text.lower())

        with patch("homeworth.providers.rentcast.httpx.get", side_effect=self._fake_rentcast):
            self.client.get(f"/d/{homeowner['token']}")
        self.assertEqual(self.rentcast_calls, [])

    def test_dashboard_market_temperature_and_refi_break_even(self):
        refinance = get_homeowner_by_email(by_scenario("refinance")["email"])
        save_zip_market(
            refinance["zip"],
            {
                "zip": refinance["zip"],
                "median_price": 880000,
                "median_dom": 64,
                "listing_count": 30,
                "fetched_at": 1,
            },
        )
        page = self.client.get(f"/d/{refinance['token']}?src=market_email")
        self.assertEqual(page.status_code, 200)
        self.assertIn('id="market"', page.text)
        self.assertIn("Cool · Buyer", page.text)
        self.assertIn("market", page.text)
        self.assertIn("Thinking about selling?", page.text)
        self.assertIn("Ask Zalman about the 11209 market", page.text)
        self.assertIn("Est. break-even:", page.text)
        self.assertIn("Nearby comps", page.text)
        for phrase in BANNED:
            self.assertNotIn(phrase, page.text.lower())

        opened = self.client.get(f"/d/{refinance['token']}?src=market_email")
        self.assertEqual(opened.status_code, 200)
        events = self.client.get(
            "/api/homeworth/events",
            headers={"X-Admin-Token": ADMIN},
        )
        # Event export is high-intent only; dashboard HTML is the source of truth for rendering.
        self.assertEqual(events.status_code, 200)

        low_rate = by_scenario("high_equity_low_rate")
        dash = self.client.get(f"/d/{low_rate['token']}")
        self.assertIn("Keep 3.25% + HELOC", dash.text)
