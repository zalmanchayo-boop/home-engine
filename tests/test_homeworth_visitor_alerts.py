"""Real-visitor interaction emails, bot filtering, and demo-profile silence."""
from __future__ import annotations

import os
import tempfile
import unittest
from unittest.mock import patch

if not os.environ.get("DATA_DIR"):
    os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="homeworth-visitor-alerts-")
os.environ.pop("PROPERTY_DATA_API_KEY", None)
os.environ.pop("RENTCAST_API_KEY", None)
os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "0"

from fastapi.testclient import TestClient  # noqa: E402

import server  # noqa: E402
from homeworth.config import DEFAULT_LO_ALERT_EMAIL, lo_alert_email  # noqa: E402
from homeworth.seed import by_scenario  # noqa: E402
from homeworth.services.lo_alerts import maybe_send_instant_alert, send_daily_recaps  # noqa: E402
from homeworth.services.visitor_alerts import is_bot_user_agent, maybe_send_visitor_alert  # noqa: E402
from homeworth.store import get_homeowner_by_email, reset_tables  # noqa: E402
from tests.homeworth_fixtures import real_homeowner  # noqa: E402

BROWSER_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
GOOGLEBOT_UA = "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"


class FakeResponse:
    def __init__(self, payload, status_code=200):
        self._payload = payload
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"http {self.status_code}")

    def json(self):
        return self._payload


class VisitorAlertTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(server.app)

    def setUp(self):
        reset_tables()
        self._resend = os.environ.get("RESEND_API_KEY")
        self._sync = os.environ.get("HOMEWORTH_LO_ALERTS_SYNC")
        self._disabled = os.environ.get("HOMEWORTH_LO_ALERTS_DISABLED")
        self._alert_email = os.environ.get("HOMEWORTH_LO_ALERT_EMAIL")
        self._cooldown = os.environ.get("VISITOR_ALERT_COOLDOWN_MINUTES")
        os.environ["RESEND_API_KEY"] = "re_test_key"
        os.environ["HOMEWORTH_BASE_URL"] = "https://myhomeequitynow.com"
        os.environ["HOMEWORTH_LO_ALERTS_SYNC"] = "1"
        os.environ.pop("HOMEWORTH_LO_ALERTS_DISABLED", None)
        os.environ.pop("HOMEWORTH_LO_ALERT_EMAIL", None)
        os.environ["VISITOR_ALERT_COOLDOWN_MINUTES"] = "20"
        self.resend_calls = []

    def tearDown(self):
        for key, value in (
            ("RESEND_API_KEY", self._resend),
            ("HOMEWORTH_LO_ALERTS_SYNC", self._sync),
            ("HOMEWORTH_LO_ALERTS_DISABLED", self._disabled),
            ("HOMEWORTH_LO_ALERT_EMAIL", self._alert_email),
            ("VISITOR_ALERT_COOLDOWN_MINUTES", self._cooldown),
        ):
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value

    def _fake_resend(self, *args, **kwargs):
        self.resend_calls.append({"args": args, "kwargs": kwargs})
        return FakeResponse({"id": f"email_{len(self.resend_calls)}"})

    def _payload(self):
        return self.resend_calls[0]["kwargs"]["json"]

    def _interaction(self, **overrides):
        body = {
            "sessionId": "visitor-session-001",
            "path": "/",
            "action": "entered_address",
            "referrer": "https://www.google.com/",
            "interactive": True,
            "inputs": {
                "address": "48 Garfield Place, Brooklyn, NY 11215",
                "price": "650000",
                "downPct": "10",
            },
        }
        body.update(overrides)
        return body

    def test_default_alert_recipient_is_weekend_london(self):
        self.assertEqual(DEFAULT_LO_ALERT_EMAIL, "zalman@wecanlendit.com")
        self.assertEqual(lo_alert_email(), "zalman@wecanlendit.com")
        self.assertNotEqual(lo_alert_email(), "zchayo@mfmbankers.com")
        self.assertNotEqual(lo_alert_email(), "zalmanchayo@gmail.com")

    def test_pages_include_visitor_tracker_and_plain_loads_do_not_email(self):
        home = self.client.get("/", headers={"User-Agent": BROWSER_UA})
        start = self.client.get("/start", headers={"User-Agent": BROWSER_UA})
        guides = self.client.get("/guides", headers={"User-Agent": BROWSER_UA})
        demo = by_scenario("high_equity_low_rate")
        dash = self.client.get(f"/d/{demo['token']}", headers={"User-Agent": BROWSER_UA})
        script = self.client.get("/hw-static/visitor.js")
        self.assertEqual(home.status_code, 200)
        self.assertIn("/hw-static/visitor.js", home.text)
        self.assertIn("/hw-static/visitor.js", start.text)
        self.assertIn("/hw-static/visitor.js", guides.text)
        self.assertIn("/hw-static/visitor.js", dash.text)
        self.assertEqual(script.status_code, 200)
        self.assertIn("visitor-interaction", script.text)
        self.assertIn("interactive: true", script.text)
        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            self.client.get("/", headers={"User-Agent": BROWSER_UA})
            self.client.get("/start", headers={"User-Agent": GOOGLEBOT_UA})
            self.client.get(f"/d/{demo['token']}", headers={"User-Agent": BROWSER_UA})
        self.assertEqual(self.resend_calls, [])

    def test_real_interaction_sends_clean_email_to_default_inbox(self):
        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            posted = self.client.post(
                "/api/homeworth/visitor-interaction",
                headers={"User-Agent": BROWSER_UA},
                json=self._interaction(),
            )
        self.assertEqual(posted.status_code, 200)
        self.assertEqual(len(self.resend_calls), 1)
        payload = self._payload()
        self.assertEqual(payload["to"], ["zalman@wecanlendit.com"])
        self.assertTrue(payload["subject"].startswith("HomeWorth visitor interaction:"))
        self.assertIn("Entered a property address", payload["subject"])
        self.assertIn("A visitor interacted with myhomeequitynow.com", payload["html"])
        self.assertIn("48 Garfield Place, Brooklyn, NY 11215", payload["html"])
        self.assertIn("650000", payload["html"])
        self.assertIn("https://www.google.com/", payload["html"])
        self.assertIn(" ET", payload["html"])
        self.assertNotIn("Daniel Okonkwo", payload["html"])
        self.assertNotIn("Rachel Klein", payload["html"])
        self.assertNotIn("Priya Shah", payload["html"])
        self.assertNotIn("is looking at their home value", payload["subject"])

    def test_bot_and_noninteractive_requests_are_skipped(self):
        self.assertTrue(is_bot_user_agent(""))
        self.assertTrue(is_bot_user_agent(GOOGLEBOT_UA))
        self.assertTrue(is_bot_user_agent("python-requests/2.32.0"))
        self.assertTrue(is_bot_user_agent("testclient"))
        self.assertFalse(is_bot_user_agent(BROWSER_UA))
        self.assertFalse(
            is_bot_user_agent(
                "Mozilla/5.0 (Linux; Android 13; CUBOT KINGKONG) AppleWebKit/537.36 Chrome/131.0.0.0 Mobile Safari/537.36"
            )
        )

        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            bot = maybe_send_visitor_alert(self._interaction(), user_agent=GOOGLEBOT_UA)
            empty = maybe_send_visitor_alert(self._interaction(sessionId="visitor-session-002"), user_agent="")
            scripted = maybe_send_visitor_alert(
                self._interaction(sessionId="visitor-session-003"),
                user_agent="curl/8.5.0",
            )
            load = maybe_send_visitor_alert(
                self._interaction(sessionId="visitor-session-004", action="page_load", interactive=True),
                user_agent=BROWSER_UA,
            )
            raw = maybe_send_visitor_alert(
                self._interaction(sessionId="visitor-session-005", interactive=False),
                user_agent=BROWSER_UA,
            )
            posted = self.client.post(
                "/api/homeworth/visitor-interaction",
                headers={"User-Agent": GOOGLEBOT_UA},
                json=self._interaction(sessionId="visitor-session-006"),
            )
        self.assertEqual(bot.get("reason"), "bot")
        self.assertEqual(empty.get("reason"), "bot")
        self.assertEqual(scripted.get("reason"), "bot")
        self.assertEqual(load.get("reason"), "not_interactive")
        self.assertEqual(raw.get("reason"), "not_interactive")
        self.assertEqual(posted.status_code, 200)
        self.assertEqual(self.resend_calls, [])

    def test_session_cooldown_debounces_repeat_interactions(self):
        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            first = maybe_send_visitor_alert(self._interaction(), user_agent=BROWSER_UA)
            second = maybe_send_visitor_alert(
                self._interaction(action="find_real_rate"),
                user_agent=BROWSER_UA,
            )
            other = maybe_send_visitor_alert(
                self._interaction(sessionId="visitor-session-999", action="book_call", path="/start"),
                user_agent=BROWSER_UA,
            )
        self.assertTrue(first.get("ok"))
        self.assertFalse(first.get("skipped"))
        self.assertEqual(second.get("reason"), "cooldown")
        self.assertTrue(other.get("ok"))
        self.assertFalse(other.get("skipped"))
        self.assertEqual(len(self.resend_calls), 2)
        self.assertIn("Book a call", self.resend_calls[1]["kwargs"]["json"]["subject"])

    def test_demo_profiles_never_send_fake_client_alerts(self):
        rachel = get_homeowner_by_email(by_scenario("high_equity_low_rate")["email"])
        daniel = get_homeowner_by_email(by_scenario("pmi_removal")["email"])
        priya = get_homeowner_by_email(by_scenario("refinance")["email"])
        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            for token in (rachel["token"], daniel["token"], priya["token"]):
                opened = self.client.get(f"/d/{token}", headers={"User-Agent": BROWSER_UA})
                self.assertEqual(opened.status_code, 200)
            forced = maybe_send_instant_alert(daniel, "dashboard_open", force=True)
            daily = send_daily_recaps(dry_run=False)
            visitor = maybe_send_visitor_alert(
                self._interaction(
                    path=f"/d/{daniel['token']}",
                    action="dashboard_control",
                    inputs={"address": "Daniel Okonkwo"},
                ),
                user_agent=BROWSER_UA,
            )
        self.assertTrue(forced.get("skipped"))
        self.assertEqual(forced.get("reason"), "demo_profile")
        self.assertEqual(daily["sent"], 0)
        self.assertTrue(visitor.get("ok"))
        self.assertEqual(len(self.resend_calls), 1)
        payload = self._payload()
        self.assertTrue(payload["subject"].startswith("HomeWorth visitor interaction:"))
        self.assertNotIn("Daniel Okonkwo is looking at their home value", payload["subject"])
        self.assertNotIn("Daniel Okonkwo", payload["html"])
        self.assertNotIn("Daniel Okonkwo", payload["text"])
        self.assertIn("/d/demo-dashboard", payload["html"])

    def test_registered_homeowner_alerts_still_go_to_weekend_london(self):
        homeowner = real_homeowner()
        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            opened = self.client.get(f"/d/{homeowner['token']}", headers={"User-Agent": BROWSER_UA})
            visitor = maybe_send_visitor_alert(
                self._interaction(path=f"/d/{homeowner['token']}", action="dashboard_control"),
                user_agent=BROWSER_UA,
            )
        self.assertEqual(opened.status_code, 200)
        self.assertEqual(visitor.get("reason"), "registered_homeowner")
        self.assertEqual(len(self.resend_calls), 1)
        payload = self._payload()
        self.assertEqual(payload["to"], ["zalman@wecanlendit.com"])
        self.assertIn("Amina Brooks is looking at their home value", payload["subject"])


if __name__ == "__main__":
    unittest.main()
