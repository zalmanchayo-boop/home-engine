"""Dashboard upgrades: persisted tunes, PMI card, check-ins, messages, and referrals."""
from __future__ import annotations

import os
import tempfile
import unittest
from unittest.mock import patch

if not os.environ.get("DATA_DIR"):
    os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="homeworth-upgrades-")
os.environ.pop("PROPERTY_DATA_API_KEY", None)
os.environ.pop("RENTCAST_API_KEY", None)
os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "0"

from fastapi.testclient import TestClient  # noqa: E402

import server  # noqa: E402
from homeworth.seed import by_scenario, full_address  # noqa: E402
from homeworth.services.dashboard import build_pmi_card, normalize_upgrades  # noqa: E402
from homeworth.services.homeowners import upsert_homeowner  # noqa: E402
from homeworth.store import (  # noqa: E402
    get_homeowner_by_email,
    get_pmi_pref,
    get_referral,
    get_value_tune,
    init_db,
    latest_checkin,
    latest_homeowner_message,
    reset_tables,
)

BANNED = ("stress-free", "stress free", "guaranteed", "deals that actually get done")


class FakeResponse:
    def __init__(self, payload, status_code=200):
        self._payload = payload
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"http {self.status_code}")

    def json(self):
        return self._payload


class DashboardUpgradeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(server.app)

    def setUp(self):
        reset_tables()
        self._resend = os.environ.get("RESEND_API_KEY")
        self._admin = os.environ.get("HOMEWORTH_ADMIN_TOKEN")
        self._sync = os.environ.get("HOMEWORTH_LO_ALERTS_SYNC")
        self._disabled = os.environ.get("HOMEWORTH_LO_ALERTS_DISABLED")
        self._base = os.environ.get("HOMEWORTH_BASE_URL")
        os.environ["HOMEWORTH_ADMIN_TOKEN"] = "upgrade-admin-token"
        os.environ["RESEND_API_KEY"] = "re_test_key"
        os.environ["HOMEWORTH_BASE_URL"] = "https://home-engine.onrender.com"
        os.environ["HOMEWORTH_LO_ALERTS_SYNC"] = "1"
        os.environ["HOMEWORTH_LO_ALERTS_DISABLED"] = "1"
        os.environ.pop("HOMEWORTH_DEV_ADMIN", None)
        self.resend_calls = []
        self.calls = server.provider.value_calls

    def tearDown(self):
        for key, value in (
            ("RESEND_API_KEY", self._resend),
            ("HOMEWORTH_ADMIN_TOKEN", self._admin),
            ("HOMEWORTH_LO_ALERTS_SYNC", self._sync),
            ("HOMEWORTH_LO_ALERTS_DISABLED", self._disabled),
            ("HOMEWORTH_BASE_URL", self._base),
        ):
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value

    def _auth(self):
        return {"Authorization": "Bearer upgrade-admin-token"}

    def _fake_resend(self, *args, **kwargs):
        self.resend_calls.append({"args": args, "kwargs": kwargs})
        return FakeResponse({"id": f"email_{len(self.resend_calls)}"})

    def test_schema_init_is_idempotent(self):
        init_db(server.DB_PATH)
        init_db(server.DB_PATH)
        token = by_scenario("high_equity_low_rate")["token"]
        page = self.client.get(f"/d/{token}")
        self.assertEqual(page.status_code, 200)

    def test_tuned_value_persists_into_equity_ltv_and_purchasing(self):
        homeowner = by_scenario("high_equity_low_rate")
        token = homeowner["token"]
        opened = self.client.get(f"/d/{token}")
        self.assertEqual(opened.status_code, 200)
        self.assertIn("Tune value", opened.text)
        self.assertIn("Kitchen", opened.text)
        self.assertIn("Floors/Paint", opened.text)
        self.assertEqual(server.provider.value_calls, self.calls + 1)

        tuned = self.client.post(
            f"/api/hw/{token}/value-feedback",
            json={"vote": "custom", "tunedValue": 2_200_000, "upgrades": ["kitchen", "Bath"]},
        )
        self.assertEqual(tuned.status_code, 200)
        body = tuned.json()
        self.assertEqual(body["figures"]["value"], 2_200_000)
        self.assertAlmostEqual(body["figures"]["equity"], 2_200_000 - body["figures"]["balance"], places=1)
        self.assertTrue(body["tune"]["active"])
        self.assertEqual(body["tune"]["upgrades"], ["kitchen", "bath"])
        saved = get_value_tune(token)
        self.assertIsNotNone(saved)
        self.assertEqual(saved["vote"], "custom")
        self.assertEqual(saved["tuned_value"], 2_200_000)
        self.assertEqual(saved["upgrades"], ["kitchen", "bath"])

        reloaded = self.client.get(f"/d/{token}")
        self.assertEqual(reloaded.status_code, 200)
        self.assertIn("$2,200,000", reloaded.text)
        self.assertIn("Using your tuned value", reloaded.text)
        self.assertIn("Reset to estimate", reloaded.text)
        report = self.client.get(f"/api/hw/report/{token}").json()
        self.assertEqual(report["figures"]["value"], 2_200_000)
        self.assertAlmostEqual(report["figures"]["equity"], body["figures"]["equity"], places=1)
        self.assertAlmostEqual(report["figures"]["ltv"], body["figures"]["ltv"], places=4)
        self.assertEqual(report["figures"]["buy_home"], body["figures"]["buy_home"])
        self.assertEqual(server.provider.value_calls, self.calls + 1)

        scenario = self.client.post(f"/api/hw/{token}/scenario", json={"extraMonthly": 100})
        self.assertEqual(scenario.status_code, 200)
        self.assertEqual(scenario.json()["figures"]["value"], 2_200_000)

        reset = self.client.post(f"/api/hw/{token}/value-feedback", json={"reset": True})
        self.assertEqual(reset.status_code, 200)
        self.assertEqual(reset.json()["figures"]["value"], 2_150_000)
        self.assertFalse(reset.json()["tune"]["active"])
        self.assertIsNone(get_value_tune(token))
        after = self.client.get(f"/d/{token}")
        self.assertIn("$2,150,000", after.text)
        self.assertNotIn("Using your tuned value", after.text)
        self.assertEqual(server.provider.value_calls, self.calls + 1)
        for phrase in BANNED:
            self.assertNotIn(phrase, after.text.lower())

    def test_upgrade_normalizer_accepts_labels(self):
        self.assertEqual(normalize_upgrades(["Kitchen", "floors/paint", "nope"]), ["kitchen", "floors_paint"])

    def test_pmi_card_for_recent_buyer_and_hide_toggle(self):
        daniel = by_scenario("pmi_removal")
        rachel = by_scenario("high_equity_low_rate")
        daniel_page = self.client.get(f"/d/{daniel['token']}")
        self.assertEqual(daniel_page.status_code, 200)
        self.assertIn("Mortgage insurance", daniel_page.text)
        self.assertIn("Do you pay PMI?", daniel_page.text)
        self.assertIn("Ask Zalman about dropping PMI", daniel_page.text)
        self.assertIn("illustration", daniel_page.text.lower())
        report = self.client.get(f"/api/hw/report/{daniel['token']}").json()
        self.assertTrue(report["pmiCard"]["visible"])
        self.assertEqual(report["pmiCard"]["mode"], "ready")
        self.assertGreater(report["pmiCard"]["savings"], 300)

        rachel_page = self.client.get(f"/d/{rachel['token']}")
        self.assertIn('id="pmi-card" hidden', rachel_page.text)
        rachel_report = self.client.get(f"/api/hw/report/{rachel['token']}").json()
        self.assertFalse(rachel_report["pmiCard"]["visible"])

        hidden = self.client.post(f"/api/hw/{daniel['token']}/pmi", json={"paysPmi": False})
        self.assertEqual(hidden.status_code, 200)
        self.assertFalse(hidden.json()["pmiCard"]["visible"])
        self.assertIs(get_pmi_pref(daniel["token"]), False)
        again = self.client.get(f"/d/{daniel['token']}")
        self.assertIn('id="pmi-card" hidden', again.text)

        shown = self.client.post(f"/api/hw/{rachel['token']}/pmi", json={"paysPmi": "yes"})
        self.assertEqual(shown.status_code, 200)
        self.assertTrue(shown.json()["pmiCard"]["visible"])
        self.assertIs(get_pmi_pref(rachel["token"]), True)
        bad = self.client.post(f"/api/hw/{daniel['token']}/pmi", json={"paysPmi": "maybe"})
        self.assertEqual(bad.status_code, 400)

    def test_pmi_card_logic_when_ltv_is_above_eighty(self):
        report = {
            "loan": {"balance": 420_000, "ltv": 0.88},
            "valuation": {"value": 477_272},
            "refi": {"pmi": {"original_monthly": 180, "current_monthly": 145}},
        }
        card = build_pmi_card(report, None)
        self.assertTrue(card["visible"])
        self.assertEqual(card["mode"], "approaching")
        self.assertIn("80%", card["copy"])
        self.assertGreater(card["gap"], 0)
        hidden = build_pmi_card(report, False)
        self.assertFalse(hidden["visible"])

    def test_checkin_saves_and_alerts_only_actionable_intents(self):
        rachel = get_homeowner_by_email(by_scenario("high_equity_low_rate")["email"])
        token = rachel["token"]
        page = self.client.get(f"/d/{token}")
        self.assertIn("What's on your mind?", page.text)
        self.assertIn("Just checking in", page.text)
        self.assertIn("Tap equity / HELOC", page.text)

        quiet = self.client.post(f"/api/hw/{token}/checkin", json={"intent": "checking_in"})
        self.assertEqual(quiet.status_code, 200)
        self.assertEqual(quiet.json()["message"], "Thanks for checking in.")
        self.assertEqual(latest_checkin(token)["intent"], "checking_in")

        os.environ.pop("HOMEWORTH_LO_ALERTS_DISABLED", None)
        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            quiet_alert = self.client.post(f"/api/hw/{token}/checkin", json={"intent": "checking_in"})
            self.assertEqual(quiet_alert.status_code, 200)
            self.assertEqual(self.resend_calls, [])
            acted = self.client.post(f"/api/hw/{token}/checkin", json={"intent": "lower_payment"})
            self.assertEqual(acted.status_code, 200)
            self.assertIn("Zalman", acted.json()["message"])
            self.assertEqual(len(self.resend_calls), 1)
            payload = self.resend_calls[0]["kwargs"]["json"]
            self.assertIn("checked in", payload["subject"].lower())
            self.assertIn("Lower my payment", payload["html"])

        self.assertEqual(latest_checkin(token)["intent"], "lower_payment")
        unknown = self.client.post(f"/api/hw/{token}/checkin", json={"intent": "sell_now"})
        self.assertEqual(unknown.status_code, 400)

        admin = self.client.get("/admin/homeworth?token=upgrade-admin-token")
        self.assertEqual(admin.status_code, 200)
        self.assertIn("Latest check-in:", admin.text)
        self.assertIn("Lower my payment", admin.text)

    def test_in_page_message_persists_and_alerts_with_note(self):
        rachel = get_homeowner_by_email(by_scenario("high_equity_low_rate")["email"])
        token = rachel["token"]
        page = self.client.get(f"/d/{token}")
        self.assertIn('id="message-modal"', page.text)
        self.assertIn("email Zalman", page.text)
        self.assertIn("tel:+19174999599", page.text)
        self.assertIn('data-open-message="General"', page.text)

        empty = self.client.post(f"/api/hw/{token}/message", json={"topic": "PMI", "note": "  "})
        self.assertEqual(empty.status_code, 400)

        os.environ.pop("HOMEWORTH_LO_ALERTS_DISABLED", None)
        note = "Can we look at dropping PMI this spring?"
        with patch("homeworth.providers.resend_email.httpx.post", side_effect=self._fake_resend):
            sent = self.client.post(
                f"/api/hw/{token}/message",
                json={"topic": "PMI", "note": note, "intent": "drop_pmi"},
            )
        self.assertEqual(sent.status_code, 200)
        self.assertIn("will follow up", sent.json()["message"])
        saved = latest_homeowner_message(token)
        self.assertEqual(saved["topic"], "PMI")
        self.assertEqual(saved["note"], note)
        self.assertEqual(len(self.resend_calls), 1)
        payload = self.resend_calls[0]["kwargs"]["json"]
        self.assertIn(note, payload["html"])
        self.assertIn(note, payload["text"])
        self.assertIn("Rachel Klein", payload["html"])
        self.assertIn(full_address(rachel), payload["html"])
        self.assertIn("PMI", payload["html"])
        self.assertIn(f"https://home-engine.onrender.com/d/{token}", payload["html"])
        self.assertIn(f"https://home-engine.onrender.com/d/{token}", payload["text"])

        events = self.client.get("/api/hw/demo-status").json()["events"]
        self.assertTrue(any(event["eventType"] == "homeowner_message" for event in events))
        admin = self.client.get("/admin/homeworth?token=upgrade-admin-token")
        self.assertIn("Latest note:", admin.text)
        self.assertIn("dropping PMI", admin.text)

    def test_share_link_and_referral_capture(self):
        rachel = by_scenario("high_equity_low_rate")
        token = rachel["token"]
        page = self.client.get(f"/d/{token}")
        self.assertIn("Share HomeWorth", page.text)
        self.assertIn("Know someone curious about their home value?", page.text)
        shared = self.client.post(f"/api/hw/{token}/share")
        self.assertEqual(shared.status_code, 200)
        self.assertEqual(shared.json()["url"], f"https://home-engine.onrender.com/start?ref={token}")

        start = self.client.get(f"/start?ref={token}")
        self.assertEqual(start.status_code, 200)
        self.assertIn(token, start.text)
        ignored = self.client.get("/start?ref=not-a-homeowner")
        self.assertEqual(ignored.status_code, 200)
        self.assertNotIn("not-a-homeowner", ignored.text)

        created = self.client.post(
            "/api/hw/start/complete",
            json={
                "name": "Jamie Rivera",
                "email": "jamie.rivera@example.com",
                "full_address": "88 Prospect Place, Brooklyn, NY 11217",
                "mortgage_balance": 510000,
                "rate": 6.1,
                "ref": token,
            },
        )
        self.assertEqual(created.status_code, 200)
        new_token = created.json()["token"]
        referral = get_referral(new_token)
        self.assertIsNotNone(referral)
        self.assertEqual(referral["referred_by_token"], token)

        self_ref = self.client.post(
            "/api/hw/start/complete",
            json={
                "name": "Jamie Rivera",
                "email": "jamie.rivera@example.com",
                "full_address": "88 Prospect Place, Brooklyn, NY 11217",
                "mortgage_balance": 510000,
                "rate": 6.1,
                "ref": new_token,
            },
        )
        self.assertEqual(self_ref.status_code, 200)
        self.assertEqual(get_referral(new_token)["referred_by_token"], token)

        admin = self.client.get("/admin/homeworth?token=upgrade-admin-token")
        self.assertIn("Referred by:", admin.text)
        self.assertIn("Rachel Klein", admin.text)
        self.assertEqual(server.provider.value_calls, self.calls + 2)

    def test_share_and_upgrade_endpoints_do_not_call_rentcast(self):
        token = by_scenario("refinance")["token"]
        self.client.get(f"/d/{token}")
        before = server.provider.value_calls
        self.client.post(f"/api/hw/{token}/checkin", json={"intent": "buy_another"})
        self.client.post(f"/api/hw/{token}/pmi", json={"paysPmi": True})
        self.client.post(f"/api/hw/{token}/message", json={"topic": "Refi", "note": "Is a shorter term worth a look?"})
        self.client.post(f"/api/hw/{token}/share")
        self.assertEqual(server.provider.value_calls, before)


if __name__ == "__main__":
    unittest.main()
