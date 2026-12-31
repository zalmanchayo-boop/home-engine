"""Loan-officer assignment, instant alerts, and daily/weekly recap emails."""
from __future__ import annotations

import os
import tempfile
import unittest
from datetime import datetime
from unittest.mock import patch
from zoneinfo import ZoneInfo

if not os.environ.get("DATA_DIR"):
    os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="homeworth-lo-alerts-")
os.environ.pop("PROPERTY_DATA_API_KEY", None)
os.environ.pop("RENTCAST_API_KEY", None)
os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "0"

from fastapi.testclient import TestClient  # noqa: E402

import server  # noqa: E402
from homeworth.seed import by_scenario  # noqa: E402
from homeworth.services.digest import send_monthly_digest  # noqa: E402
from homeworth.services.intro import send_intro_touch  # noqa: E402
from homeworth.services.market_pulse import send_market_pulse  # noqa: E402
from homeworth.services.homeowners import import_homeowners_csv, upsert_homeowner  # noqa: E402
from tests.homeworth_fixtures import real_homeowner  # noqa: E402
from homeworth.services.lo_alerts import (  # noqa: E402
    maybe_send_instant_alert,
    send_daily_recaps,
    send_weekly_recaps,
)
from homeworth.store import (  # noqa: E402
    default_loan_officer,
    get_homeowner_by_email,
    get_loan_officer_by_email,
    last_instant_alert,
    recap_already_sent,
    reset_tables,
    save_loan_officer,
)

ET = ZoneInfo("America/New_York")


class FakeResponse:
    def __init__(self, payload, status_code=200):
        self._payload = payload
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"http {self.status_code}")

    def json(self):
        return self._payload


class LoanOfficerAlertTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(server.app)

    def setUp(self):
        reset_tables()
        self._resend = os.environ.get("RESEND_API_KEY")
        self._admin = os.environ.get("HOMEWORTH_ADMIN_TOKEN")
        self._sync = os.environ.get("HOMEWORTH_LO_ALERTS_SYNC")
        self._disabled = os.environ.get("HOMEWORTH_LO_ALERTS_DISABLED")
        os.environ["HOMEWORTH_ADMIN_TOKEN"] = "lo-admin-token"
        os.environ["RESEND_API_KEY"] = "re_test_key"
        os.environ["HOMEWORTH_BASE_URL"] = "https://home-engine.onrender.com"
        os.environ["HOMEWORTH_LO_ALERTS_SYNC"] = "1"
        os.environ["HOMEWORTH_LO_ALERTS_DISABLED"] = "1"
        os.environ.pop("HOMEWORTH_DEV_ADMIN", None)
        self.resend_calls = []

    def tearDown(self):
        for key, value in (
            ("RESEND_API_KEY", self._resend),
            ("HOMEWORTH_ADMIN_TOKEN", self._admin),
            ("HOMEWORTH_LO_ALERTS_SYNC", self._sync),
            ("HOMEWORTH_LO_ALERTS_DISABLED", self._disabled),
        ):
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value

    def _auth(self):
        return {"Authorization": "Bearer lo-admin-token"}

    def _fake_resend(self, *args, **kwargs):
        self.resend_calls.append({"args": args, "kwargs": kwargs})
        return FakeResponse({"id": f"email_{len(self.resend_calls)}"})

    def _today(self) -> str:
        return datetime.now(ET).date().isoformat()

    def test_existing_homeowners_migrate_to_default_loan_officer(self):
        officer = default_loan_officer()
        self.assertIsNotNone(officer)
        self.assertEqual(officer["name"], "Zalman Chayo")
        self.assertEqual(officer["email"], "zchayo@mfmbankers.com")
        self.assertEqual(officer["nmls"], "1775411")
        self.assertIn("Meadowbrook", officer["company"])
        rachel = get_homeowner_by_email(by_scenario("high_equity_low_rate")["email"])
        self.assertEqual(rachel["loan_officer_id"], officer["id"])
        dash = self.client.get(f"/d/{rachel['token']}")
        self.assertEqual(dash.status_code, 200)
        self.assertIn("Zalman Chayo", dash.text)
        email = self.client.get(f"/digest-demo/email/{rachel['token']}")
        self.assertIn("Zalman Chayo", email.text)

    def test_multi_lo_assignment_routes_dashboard_digest_and_alerts(self):
        other = save_loan_officer(
            {
                "name": "Riley Chen",
                "email": "riley.chen@example.com",
                "phone": "718-555-0100",
                "nmls": "1999001",
                "company": "Meadowbrook Financial Mortgage Bankers Corp.",
            }
        )
        created = self.client.post(
            "/api/homeworth/homeowners/upsert",
            headers=self._auth(),
            json={
                "name": "Nora Patel",
                "email": "nora.patel@example.com",
                "address": "48 Garfield Place",
                "city": "Brooklyn",
                "state": "NY",
                "zip": "11215",
                "loan_officer_email": "riley.chen@example.com",
                "phone": "917-555-0148",
            },
        )
        self.assertEqual(created.status_code, 200)
        saved = created.json()["homeowner"]
        self.assertEqual(saved["loan_officer_id"], other["id"])
        self.assertEqual(saved["phone"], "917-555-0148")

        dash = self.client.get(f"/d/{saved['token']}")
        self.assertEqual(dash.status_code, 200)
        self.assertIn("Riley Chen", dash.text)
        self.assertIn("Ask Riley about this", dash.text)
        self.assertNotIn("Zalman Chayo", dash.text)

        digest = send_monthly_digest(saved["id"], dry_run=True)
        self.assertIn("Riley Chen", digest["html"])
        self.assertIn("1999001", digest["html"])

        csv_text = (
            "name,email,address,city,state,zip,loan_officer_email\n"
            "Noah Feld,noah.feld@example.com,9 Lincoln Place,Brooklyn,NY,11217,riley.chen@example.com\n"
        )
        imported = import_homeowners_csv(csv_text)
        self.assertEqual(imported["imported"], 1)
        noah = get_homeowner_by_email("noah.feld@example.com")
        self.assertEqual(noah["loan_officer_id"], other["id"])

        os.environ.pop("HOMEWORTH_LO_ALERTS_DISABLED", None)
        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            opened = self.client.get(f"/d/{saved['token']}")
            self.assertEqual(opened.status_code, 200)
        self.assertEqual(len(self.resend_calls), 1)
        payload = self.resend_calls[0]["kwargs"]["json"]
        self.assertEqual(payload["to"], ["riley.chen@example.com"])
        self.assertIn("Nora Patel is looking at their home value", payload["subject"])
        self.assertIn("looking at the value of their home", payload["html"])
        self.assertIn("917-555-0148", payload["html"])

        admin = self.client.get("/admin/homeworth?token=lo-admin-token")
        self.assertEqual(admin.status_code, 200)
        self.assertIn("Loan Officer Alerts", admin.text)
        self.assertIn("Riley Chen", admin.text)
        self.assertIn("/admin/homeworth/lo-email-preview/instant", admin.text)

    def test_instant_alert_cooldown_and_priority_bypass(self):
        homeowner = real_homeowner()
        os.environ.pop("HOMEWORTH_LO_ALERTS_DISABLED", None)
        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            first = self.client.get(f"/d/{homeowner['token']}")
            self.assertEqual(first.status_code, 200)
            self.assertEqual(len(self.resend_calls), 1)
            second = self.client.get(f"/d/{homeowner['token']}")
            self.assertEqual(second.status_code, 200)
            tuned = self.client.post(f"/api/hw/{homeowner['token']}/value-feedback", json={"vote": "too_low"})
            self.assertEqual(tuned.status_code, 200)
            self.assertEqual(len(self.resend_calls), 1)

            asked = self.client.post(f"/api/hw/{homeowner['token']}/cta", json={"intent": "ask_question"})
            self.assertEqual(asked.status_code, 200)
            self.assertEqual(len(self.resend_calls), 2)
            self.assertIn("asked to talk with you", self.resend_calls[1]["kwargs"]["json"]["subject"])

            expert = self.client.post(
                f"/api/hw/{homeowner['token']}/event",
                json={"eventType": "expert_opinion", "detail": "Want an expert opinion"},
            )
            self.assertEqual(expert.status_code, 200)
            self.assertEqual(len(self.resend_calls), 3)
            self.assertIn("expert opinion", self.resend_calls[2]["kwargs"]["json"]["subject"])

        last = last_instant_alert(homeowner["loan_officer_id"], homeowner["id"])
        self.assertIsNotNone(last)
        self.assertEqual(last["action"], "expert_opinion_requested")

    def test_dashboard_survives_missing_or_failing_resend(self):
        homeowner = real_homeowner()
        os.environ.pop("HOMEWORTH_LO_ALERTS_DISABLED", None)
        os.environ.pop("RESEND_API_KEY", None)
        page = self.client.get(f"/d/{homeowner['token']}")
        self.assertEqual(page.status_code, 200)
        self.assertIn("The estimated value of your home is", page.text)

        os.environ["RESEND_API_KEY"] = "re_test_key"

        def boom(*args, **kwargs):
            raise RuntimeError("resend down")

        with patch("homeworth.providers.resend_email.httpx.post", side_effect=boom):
            again = self.client.get(f"/d/{homeowner['token']}")
        self.assertEqual(again.status_code, 200)

    def test_daily_recap_aggregation_skip_and_duplicate_guard(self):
        first = real_homeowner(name="Amina Brooks", email="amina.brooks.live@example.com")
        second = real_homeowner(
            name="Noah Feld",
            email="noah.feld.live@example.com",
            address="9 Lincoln Place",
            zip="11217",
        )
        empty = send_daily_recaps(dry_run=False, day=self._today())
        self.assertEqual(empty["sent"], 0)
        self.assertTrue(any(row.get("reason") == "no_activity" for row in empty["results"]))
        self.assertEqual(self.resend_calls, [])

        self.client.get(f"/d/{first['token']}")
        self.client.post(f"/api/hw/{first['token']}/value-feedback", json={"vote": "spot_on"})
        self.client.post(f"/api/hw/{first['token']}/event", json={"eventType": "carousel_swipe", "detail": "Cash-out"})
        self.client.get(f"/d/{second['token']}")

        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            dry = self.client.post(
                "/api/homeworth/lo-recaps/daily",
                headers=self._auth(),
                json={"dry_run": True, "date": self._today()},
            )
            self.assertEqual(dry.status_code, 200)
            body = dry.json()
            self.assertTrue(body["dry_run"])
            preview = next(row for row in body["results"] if row.get("html"))
            self.assertIn("HomeWorth daily recap:", preview["subject"])
            self.assertIn("Amina Brooks", preview["html"])
            self.assertIn("Noah Feld", preview["html"])
            self.assertIn("Tuned value", preview["html"])
            self.assertIn("Tapped Cash-Out", preview["html"])
            self.assertEqual(self.resend_calls, [])

            sent = send_daily_recaps(dry_run=False, day=self._today())
            self.assertEqual(sent["sent"], 1)
            self.assertEqual(len(self.resend_calls), 1)
            html = self.resend_calls[0]["kwargs"]["json"]["html"]
            self.assertIn("Amina Brooks", html)
            self.assertEqual(self.resend_calls[0]["kwargs"]["json"]["to"], ["zalman@wecanlendit.com"])
            self.assertGreaterEqual(sent["results"][0]["clients"], 2)

            again = send_daily_recaps(dry_run=False, day=self._today())
            self.assertEqual(again["sent"], 0)
            self.assertTrue(any(row.get("reason") == "already_sent" for row in again["results"]))
            self.assertEqual(len(self.resend_calls), 1)
            officer = default_loan_officer()
            self.assertTrue(recap_already_sent(officer["id"], "daily", self._today()))

        denied = self.client.post("/api/homeworth/lo-recaps/daily", json={"dry_run": True})
        self.assertEqual(denied.status_code, 401)

    def test_weekly_recap_aggregation_and_duplicate_guard(self):
        first = real_homeowner(name="Amina Brooks", email="amina.brooks.live@example.com")
        second = real_homeowner(
            name="Priya Raman",
            email="priya.raman.live@example.com",
            address="712 79th Street",
            zip="11209",
        )
        self.client.get(f"/d/{first['token']}")
        self.client.post(f"/api/hw/{first['token']}/cta", json={"intent": "ask_cashout"})
        self.client.get(f"/d/{second['token']}")
        self.client.post(f"/api/hw/{second['token']}/event", json={"eventType": "refi_tap", "detail": "Refi"})

        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            dry = self.client.post(
                "/api/homeworth/lo-recaps/weekly",
                headers=self._auth(),
                json={"dry_run": True, "week_ending": self._today()},
            )
            self.assertEqual(dry.status_code, 200)
            preview = next(row for row in dry.json()["results"] if row.get("html"))
            self.assertIn("HomeWorth weekly recap:", preview["subject"])
            self.assertIn("checked their home value this week", preview["html"])
            self.assertIn("Amina Brooks", preview["html"])
            self.assertIn("Priya Raman", preview["html"])
            self.assertEqual(self.resend_calls, [])

            sent = send_weekly_recaps(dry_run=False, week_ending=self._today())
            self.assertEqual(sent["sent"], 1)
            self.assertGreaterEqual(sent["results"][0]["clients"], 2)
            self.assertGreaterEqual(sent["results"][0]["clicks"], 4)
            self.assertEqual(len(self.resend_calls), 1)

            again = send_weekly_recaps(dry_run=False, week_ending=self._today())
            self.assertEqual(again["sent"], 0)
            self.assertTrue(any(row.get("reason") == "already_sent" for row in again["results"]))
            self.assertEqual(len(self.resend_calls), 1)

    def test_html_previews_are_protected_and_scannable(self):
        denied = self.client.get("/admin/homeworth/lo-email-preview/instant")
        self.assertEqual(denied.status_code, 401)
        for kind, needle in (
            ("instant", "looking at the value of their home"),
            ("daily", "checked in today"),
            ("weekly", "checked their home value this week"),
        ):
            page = self.client.get(f"/admin/homeworth/lo-email-preview/{kind}?token=lo-admin-token")
            self.assertEqual(page.status_code, 200)
            self.assertIn("HomeWorth", page.text)
            self.assertIn(needle, page.text)
            self.assertIn("Rachel Klein", page.text)
            self.assertNotIn("breakdown", page.text.lower())

    def test_direct_instant_helper_uses_assigned_officer(self):
        officer = save_loan_officer({"name": "Riley Chen", "email": "riley.chen@example.com", "nmls": "1999001"})
        homeowner = upsert_homeowner(
            {
                "name": "Amina Brooks",
                "email": "amina.brooks@example.com",
                "address": "12 Prospect Park West",
                "city": "Brooklyn",
                "state": "NY",
                "zip": "11215",
                "loan_officer_id": officer["id"],
            }
        )
        os.environ.pop("HOMEWORTH_LO_ALERTS_DISABLED", None)
        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            result = maybe_send_instant_alert(homeowner, "dashboard_open")
        self.assertTrue(result["ok"])
        self.assertEqual(self.resend_calls[0]["kwargs"]["json"]["to"], ["riley.chen@example.com"])
        self.assertEqual(get_loan_officer_by_email("riley.chen@example.com")["id"], officer["id"])

    def test_demo_profiles_never_send_alerts_or_recaps(self):
        rachel = get_homeowner_by_email(by_scenario("high_equity_low_rate")["email"])
        daniel = get_homeowner_by_email(by_scenario("pmi_removal")["email"])
        priya = get_homeowner_by_email(by_scenario("refinance")["email"])
        self.assertTrue(rachel["is_demo"])
        os.environ.pop("HOMEWORTH_LO_ALERTS_DISABLED", None)
        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            for token in (rachel["token"], daniel["token"], priya["token"]):
                opened = self.client.get(f"/d/{token}")
                self.assertEqual(opened.status_code, 200)
                asked = self.client.post(f"/api/hw/{token}/cta", json={"intent": "ask_question"})
                self.assertEqual(asked.status_code, 200)
            forced = maybe_send_instant_alert(rachel, "dashboard_open", force=True)
            self.assertTrue(forced.get("skipped"))
            self.assertEqual(forced.get("reason"), "demo_profile")
            daily = send_daily_recaps(dry_run=False, day=self._today())
            weekly = send_weekly_recaps(dry_run=False, week_ending=self._today())
        self.assertEqual(self.resend_calls, [])
        self.assertEqual(daily["sent"], 0)
        self.assertEqual(weekly["sent"], 0)
        self.assertTrue(any(row.get("reason") == "no_activity" for row in daily["results"]))
        self.assertTrue(any(row.get("reason") == "no_activity" for row in weekly["results"]))

        digest = send_monthly_digest(rachel["id"], dry_run=False)
        pulse = send_market_pulse(rachel["id"], dry_run=False)
        intro = send_intro_touch(rachel["id"], dry_run=False)
        self.assertEqual(digest.get("reason"), "demo_profile")
        self.assertEqual(pulse.get("reason"), "demo_profile")
        self.assertEqual(intro.get("reason"), "demo_profile")
        self.assertEqual(self.resend_calls, [])

    def test_real_client_alert_goes_to_weekend_london_not_work_email(self):
        homeowner = real_homeowner()
        os.environ.pop("HOMEWORTH_LO_ALERTS_DISABLED", None)
        os.environ.pop("HOMEWORTH_LO_ALERT_EMAIL", None)
        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            opened = self.client.get(f"/d/{homeowner['token']}")
            self.assertEqual(opened.status_code, 200)
        self.assertEqual(len(self.resend_calls), 1)
        payload = self.resend_calls[0]["kwargs"]["json"]
        self.assertEqual(payload["to"], ["zalman@wecanlendit.com"])
        self.assertNotEqual(payload["to"], ["zchayo@mfmbankers.com"])
        self.assertNotEqual(payload["to"], ["zalmanchayo@gmail.com"])
        self.assertIn("Amina Brooks is looking at their home value", payload["subject"])

        os.environ["HOMEWORTH_LO_ALERT_EMAIL"] = "alerts.override@example.com"
        self.resend_calls.clear()
        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            asked = self.client.post(f"/api/hw/{homeowner['token']}/cta", json={"intent": "ask_question"})
            self.assertEqual(asked.status_code, 200)
        self.assertEqual(self.resend_calls[0]["kwargs"]["json"]["to"], ["alerts.override@example.com"])
        os.environ.pop("HOMEWORTH_LO_ALERT_EMAIL", None)


if __name__ == "__main__":
    unittest.main()
