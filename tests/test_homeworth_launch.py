"""Launch blockers: unsubscribe, suppression, Resend webhooks, cron, and digest teasers."""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import tempfile
import time
import unittest
from datetime import datetime
from unittest.mock import patch
from zoneinfo import ZoneInfo

if not os.environ.get("DATA_DIR"):
    os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="homeworth-launch-")
os.environ.pop("PROPERTY_DATA_API_KEY", None)
os.environ.pop("RENTCAST_API_KEY", None)
os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "0"
os.environ["HOMEWORTH_LO_ALERTS_DISABLED"] = "1"
os.environ.pop("HOMEWORTH_AUTO_SCHEDULER", None)
os.environ.pop("RESEND_WEBHOOK_SECRET", None)

from fastapi.testclient import TestClient  # noqa: E402

import server  # noqa: E402
from homeworth.seed import by_scenario  # noqa: E402
from homeworth.services.cron import due_jobs, period_key_for, run_job  # noqa: E402
from homeworth.services.digest import cached_email_teaser, send_monthly_digest  # noqa: E402
from homeworth.services.intro import send_due_intro_sequence, send_intro_touch  # noqa: E402
from homeworth.services.optin import upsert_prospect  # noqa: E402
from homeworth.services.scheduler import start_scheduler  # noqa: E402
from homeworth.services.webhooks import verify_svix_signature  # noqa: E402
from homeworth.store import (  # noqa: E402
    get_homeowner_by_email,
    get_homeowner_by_id,
    get_monthly_valuation,
    reset_tables,
)
from providers.demo import DemoProvider  # noqa: E402

ET = ZoneInfo("America/New_York")
ADMIN = "launch-admin-token"
WEBHOOK_SECRET = "whsec_" + base64.b64encode(b"homeworth-launch-secret").decode("ascii")


class FakeResponse:
    def __init__(self, payload=None, status_code=200):
        self._payload = payload or {"id": "email_launch"}
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"http {self.status_code}")

    def json(self):
        return self._payload


def _auth():
    return {"Authorization": f"Bearer {ADMIN}"}


def _svix_headers(payload: bytes, secret: str = WEBHOOK_SECRET, msg_id: str = "msg_launch"):
    timestamp = str(int(time.time()))
    raw = secret[6:] if secret.startswith("whsec_") else secret
    signed = f"{msg_id}.{timestamp}.".encode("utf-8") + payload
    digest = base64.b64encode(hmac.new(base64.b64decode(raw), signed, hashlib.sha256).digest()).decode("ascii")
    return {
        "svix-id": msg_id,
        "svix-timestamp": timestamp,
        "svix-signature": f"v1,{digest}",
        "content-type": "application/json",
    }


class LaunchBlockerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ["HOMEWORTH_ADMIN_TOKEN"] = ADMIN
        os.environ["HOMEWORTH_BASE_URL"] = "https://home-engine.onrender.com"
        os.environ["RESEND_API_KEY"] = "re_test_launch"
        cls.client = TestClient(server.app)

    def setUp(self):
        reset_tables()
        os.environ["HOMEWORTH_ADMIN_TOKEN"] = ADMIN
        os.environ.pop("RESEND_WEBHOOK_SECRET", None)
        os.environ.pop("HOMEWORTH_AUTO_SCHEDULER", None)
        self.resend_calls = []

    def _fake_resend(self, url, headers=None, json=None, timeout=None):
        self.resend_calls.append({"url": url, "headers": headers, "json": json})
        return FakeResponse()

    def test_scheduler_stays_off_unless_enabled(self):
        self.assertFalse(start_scheduler())

    def test_get_unsubscribe_marks_homeowner_and_offers_resubscribe(self):
        homeowner = get_homeowner_by_email(by_scenario("high_equity_low_rate")["email"])
        page = self.client.get(f"/unsubscribe/{homeowner['token']}")
        self.assertEqual(page.status_code, 200)
        self.assertIn("unsubscribed", page.text)
        self.assertIn("Resubscribe", page.text)
        self.assertIn("Zalman Chayo", page.text)
        self.assertIn("NMLS #1775411", page.text)
        self.assertIn("Equal Housing Lender", page.text)
        self.assertNotIn("guaranteed", page.text.lower())
        saved = get_homeowner_by_id(homeowner["id"])
        self.assertTrue(saved["email_suppressed"])
        self.assertEqual(saved["suppressed_reason"], "unsubscribed")

        restored = self.client.post(f"/unsubscribe/{homeowner['token']}/resubscribe")
        self.assertEqual(restored.status_code, 200)
        self.assertIn("subscribed again", restored.text)
        saved = get_homeowner_by_id(homeowner["id"])
        self.assertFalse(saved["email_suppressed"])

    def test_post_one_click_unsubscribe(self):
        homeowner = get_homeowner_by_email(by_scenario("refinance")["email"])
        response = self.client.post(
            f"/unsubscribe/{homeowner['token']}",
            content="List-Unsubscribe=One-Click",
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        self.assertEqual(response.status_code, 200)
        saved = get_homeowner_by_id(homeowner["id"])
        self.assertTrue(saved["email_suppressed"])

        rfc = self.client.post(f"/unsubscribe/{homeowner['token']}")
        self.assertEqual(rfc.status_code, 200)
        self.assertTrue(rfc.json()["unsubscribed"])

    def test_digest_and_intro_include_unsubscribe_headers_and_skip_suppressed(self):
        homeowner = get_homeowner_by_email(by_scenario("pmi_removal")["email"])
        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            sent = send_monthly_digest(homeowner["id"], dry_run=False)
            self.assertTrue(sent["ok"])
            payload = self.resend_calls[0]["json"]
            headers = payload["headers"]
            self.assertEqual(
                headers["List-Unsubscribe"],
                f"<https://home-engine.onrender.com/unsubscribe/{homeowner['token']}>",
            )
            self.assertEqual(headers["List-Unsubscribe-Post"], "List-Unsubscribe=One-Click")
            self.assertIn(f"/unsubscribe/{homeowner['token']}", payload["html"])
            self.assertIn("Unsubscribe", payload["html"])

        self.client.get(f"/unsubscribe/{homeowner['token']}")
        self.resend_calls.clear()
        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            skipped = send_monthly_digest(homeowner["id"], dry_run=False, force=True)
            self.assertTrue(skipped.get("skipped"))
            self.assertEqual(skipped.get("reason"), "suppressed")
            self.assertEqual(self.resend_calls, [])

        prospect = upsert_prospect({"name": "Riley Chen", "email": "riley.chen@example.com"})
        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            intro = send_intro_touch(prospect["id"], dry_run=False)
            self.assertTrue(intro.get("sent"))
            intro_headers = self.resend_calls[-1]["json"]["headers"]
            self.assertIn("/unsubscribe/", intro_headers["List-Unsubscribe"])
            self.assertEqual(intro_headers["List-Unsubscribe-Post"], "List-Unsubscribe=One-Click")
            self.assertIn("Unsubscribe", self.resend_calls[-1]["json"]["html"])

        self.client.post(f"/unsubscribe/{prospect['token']}")
        self.resend_calls.clear()
        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            blocked = send_intro_touch(prospect["id"], dry_run=False)
            self.assertTrue(blocked.get("skipped"))
            self.assertEqual(blocked.get("reason"), "suppressed")
            self.assertEqual(self.resend_calls, [])

        admin = self.client.get(f"/admin/homeworth?token={ADMIN}")
        self.assertEqual(admin.status_code, 200)
        self.assertIn("Suppressed", admin.text)
        self.assertIn("Re-enable emails", admin.text)
        enabled = self.client.post(
            "/admin/homeworth/resubscribe",
            data={"homeowner_id": str(homeowner["id"])},
            headers=_auth(),
        )
        self.assertEqual(enabled.status_code, 200)
        self.assertFalse(get_homeowner_by_id(homeowner["id"])["email_suppressed"])

    def test_resend_webhook_without_secret_suppresses_bounce_and_complaint(self):
        bounced = get_homeowner_by_email(by_scenario("high_equity_low_rate")["email"])
        complained = get_homeowner_by_email(by_scenario("refinance")["email"])
        bounce = self.client.post(
            "/api/homeworth/webhooks/resend",
            json={
                "type": "email.bounced",
                "data": {"email_id": "em_bounce", "to": [bounced["email"]]},
            },
        )
        self.assertEqual(bounce.status_code, 200)
        self.assertEqual(bounce.json()["suppressed"], 1)
        self.assertEqual(get_homeowner_by_id(bounced["id"])["suppressed_reason"], "bounce")

        complaint = self.client.post(
            "/api/homeworth/webhooks/resend",
            json={
                "type": "email.complained",
                "data": {"email_id": "em_complaint", "to": [complained["email"]]},
            },
        )
        self.assertEqual(complaint.status_code, 200)
        self.assertEqual(get_homeowner_by_id(complained["id"])["suppressed_reason"], "complaint")

        bad = self.client.post("/api/homeworth/webhooks/resend", content=b"not-json")
        self.assertEqual(bad.status_code, 400)

        paused = self.client.get(f"/unsubscribe/{bounced['token']}")
        self.assertIn("paused", paused.text)
        self.assertNotIn("Resubscribe", paused.text)

    def test_resend_webhook_verifies_svix_when_secret_set(self):
        os.environ["RESEND_WEBHOOK_SECRET"] = WEBHOOK_SECRET
        homeowner = get_homeowner_by_email(by_scenario("pmi_removal")["email"])
        payload = json.dumps(
            {"type": "email.bounced", "data": {"email_id": "em_signed", "to": [homeowner["email"]]}}
        ).encode("utf-8")
        denied = self.client.post(
            "/api/homeworth/webhooks/resend",
            content=payload,
            headers={"content-type": "application/json"},
        )
        self.assertEqual(denied.status_code, 401)
        self.assertFalse(get_homeowner_by_id(homeowner["id"])["email_suppressed"])

        headers = _svix_headers(payload)
        self.assertTrue(verify_svix_signature(payload, headers, WEBHOOK_SECRET))
        accepted = self.client.post("/api/homeworth/webhooks/resend", content=payload, headers=headers)
        self.assertEqual(accepted.status_code, 200)
        self.assertTrue(get_homeowner_by_id(homeowner["id"])["email_suppressed"])

        forged = dict(headers)
        forged["svix-signature"] = "v1,AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA="
        other = get_homeowner_by_email(by_scenario("refinance")["email"])
        forged_payload = json.dumps(
            {"type": "email.complained", "data": {"to": [other["email"]]}}
        ).encode("utf-8")
        rejected = self.client.post(
            "/api/homeworth/webhooks/resend",
            content=forged_payload,
            headers=forged,
        )
        self.assertEqual(rejected.status_code, 401)

    def test_cron_auth_idempotency_and_due_windows(self):
        denied = self.client.post("/api/homeworth/cron/run", json={"job": "intro_sequence", "dry_run": True})
        self.assertEqual(denied.status_code, 401)

        dry = self.client.post(
            "/api/homeworth/cron/run",
            headers={"X-Admin-Token": ADMIN},
            json={"job": "intro_sequence", "dry_run": True},
        )
        self.assertEqual(dry.status_code, 200)
        self.assertTrue(dry.json()["dry_run"])

        prospect = upsert_prospect({"name": "Jamie Ortiz", "email": "jamie.ortiz@example.com"})
        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            first = self.client.post(
                "/api/homeworth/cron/run",
                headers=_auth(),
                json={"job": "intro_sequence"},
            )
            self.assertEqual(first.status_code, 200)
            self.assertFalse(first.json().get("skipped"))
            sent_after_first = len(self.resend_calls)
            self.assertGreaterEqual(sent_after_first, 1)
            second = self.client.post(
                "/api/homeworth/cron/run",
                headers=_auth(),
                json={"job": "intro_sequence"},
            )
            self.assertTrue(second.json().get("skipped"))
            self.assertEqual(second.json().get("reason"), "already_ran")
            self.assertEqual(len(self.resend_calls), sent_after_first)

        unknown = self.client.post(
            "/api/homeworth/cron/run",
            headers=_auth(),
            json={"job": "not-a-job"},
        )
        self.assertEqual(unknown.status_code, 400)

        monday_morning = datetime(2026, 12, 21, 8, 20, tzinfo=ET)
        self.assertEqual(
            due_jobs(monday_morning),
            ["lo_daily", "lo_weekly"],
        )
        monday_late = datetime(2026, 12, 21, 9, 5, tzinfo=ET)
        self.assertIn("intro_sequence", due_jobs(monday_late))
        first_of_month = datetime(2026, 12, 1, 9, 30, tzinfo=ET)
        self.assertIn("monthly_digest", due_jobs(first_of_month))
        too_early = datetime(2026, 12, 1, 7, 59, tzinfo=ET)
        self.assertEqual(due_jobs(too_early), [])
        self.assertEqual(period_key_for("monthly_digest", first_of_month), "2026-12")
        self.assertEqual(period_key_for("lo_weekly", monday_morning), "2026-W52")
        self.assertEqual(period_key_for("lo_daily", monday_morning), "2026-12-21")

        admin = self.client.get(f"/admin/homeworth?token={ADMIN}")
        self.assertIn("Automation", admin.text)
        self.assertIn("Intro sequence", admin.text)

        digest = run_job("monthly_digest", dry_run=True)
        self.assertTrue(digest["ok"])
        self.assertEqual(digest["result"]["rentcast_calls"], 0)
        self.assertEqual(prospect["email"], "jamie.ortiz@example.com")

    def test_intro_sequence_sends_one_touch_per_day(self):
        prospect = upsert_prospect({"name": "Avery Shah", "email": "avery.shah@example.com"})
        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            first = send_due_intro_sequence(dry_run=False)
            self.assertEqual(first["sent"], 1)
            second = send_due_intro_sequence(dry_run=False)
            self.assertEqual(second["sent"], 0)
            reasons = {row.get("reason") for row in second["results"] if row.get("homeowner_id") == prospect["id"]}
            self.assertIn("already_sent_today", reasons)

    def test_monthly_digest_teaser_uses_cache_and_never_calls_rentcast(self):
        homeowner = get_homeowner_by_email(by_scenario("high_equity_low_rate")["email"])
        preview = send_monthly_digest(homeowner["id"], dry_run=True)
        self.assertNotIn("Illustrated equity", preview["html"])
        self.assertIn("A private update is ready", preview["html"])
        self.assertEqual(preview["rentcast_calls"], 0)

        get_monthly_valuation(
            homeowner["property_key"],
            homeowner["address"],
            DemoProvider(),
        )
        teaser = cached_email_teaser(homeowner)
        self.assertIsNotNone(teaser)
        html = send_monthly_digest(homeowner["id"], dry_run=True)["html"]
        self.assertIn("See your value", html)
        self.assertNotIn("Stylized home value trend", html)
        if teaser["kind"] == "equity":
            self.assertIn("Illustrated equity", html)
            self.assertIn("illustrated as equity", html)
        else:
            self.assertIn("Estimated home value", html)
            self.assertIn(teaser["headline"], html)
        self.assertNotIn("guaranteed", html.lower())

        low = get_homeowner_by_email(by_scenario("pmi_removal")["email"])
        get_monthly_valuation(low["property_key"], low["address"], DemoProvider())
        low_teaser = cached_email_teaser(low)
        self.assertIsNotNone(low_teaser)
        low_html = send_monthly_digest(low["id"], dry_run=True)["html"]
        if (low_teaser.get("equity_pct") or 0) < 0.35:
            self.assertEqual(low_teaser["kind"], "value")
            self.assertIn("Estimated home value", low_html)

        with patch("homeworth.providers.rentcast.httpx.get") as rentcast:
            send_monthly_digest(homeowner["id"], dry_run=True)
            rentcast.assert_not_called()
