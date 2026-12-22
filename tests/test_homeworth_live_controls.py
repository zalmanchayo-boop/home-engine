"""Live homeowner controls: ZIP pulse, phone fallback, rates cache, no demo leaks."""
from __future__ import annotations

import os
import tempfile
import time
import unittest
if not os.environ.get("DATA_DIR"):
    os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="homeworth-live-")
os.environ.pop("PROPERTY_DATA_API_KEY", None)
os.environ.pop("RENTCAST_API_KEY", None)
os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "0"
os.environ["HOMEWORTH_LO_ALERTS_DISABLED"] = "1"

from fastapi.testclient import TestClient  # noqa: E402

import server  # noqa: E402
from homeworth.seed import by_scenario  # noqa: E402
from homeworth.services.loan_officers import officer_for_homeowner  # noqa: E402
from homeworth.services.market import stats_from_comps, zip_pulse  # noqa: E402
from homeworth.services.rates import current_mortgage_rates, reset_rate_memory  # noqa: E402
from homeworth.store import (  # noqa: E402
    _connect,
    default_loan_officer,
    get_loan_officer,
    reset_tables,
    save_rate_cache,
)
from providers.base import PropertyValuation  # noqa: E402


FRED_30 = """observation_date,MORTGAGE30US
2026-12-10,7.23
2026-12-17,7.15
"""
FRED_15 = """observation_date,MORTGAGE15US
2026-12-10,6.51
2026-12-17,6.55
"""
PMMS = """date,pmms30,pmms30p,pmms15,pmms15p,pmms51,pmms51p,pmms51m,pmms51spread
12/17/2026,7.15,,6.55,,,,
"""


class FakeResponse:
    def __init__(self, text: str, status_code: int = 200):
        self.text = text
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"http {self.status_code}")

    def json(self):
        return {}


def fake_fred(url, timeout=8, follow_redirects=True):
    if "MORTGAGE15US" in url:
        return FakeResponse(FRED_15)
    if "MORTGAGE30US" in url:
        return FakeResponse(FRED_30)
    if "PMMS_history" in url:
        return FakeResponse(PMMS)
    raise RuntimeError(f"unexpected url {url}")


class LiveControlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(server.app)

    def setUp(self):
        reset_tables()
        reset_rate_memory()
        save_rate_cache(
            "pmms_weekly",
            {
                "rate_30": 7.15,
                "rate_15": 6.55,
                "rate_arm": 6.65,
                "as_of": "2026-12-17",
                "arm_source": "spread",
                "source": "Freddie Mac PMMS weekly average, week of Dec 17, 2026",
                "fetched_at": time.time(),
            },
        )

    def test_homeowner_pages_do_not_link_to_demo_hub_or_show_demo_pulse(self):
        token = by_scenario("high_equity_low_rate")["token"]
        dash = self.client.get(f"/d/{token}")
        self.assertEqual(dash.status_code, 200)
        self.assertIn('href="#top"', dash.text)
        self.assertNotIn("/digest-demo", dash.text)
        self.assertNotIn("sample illustration", dash.text.lower())
        self.assertNotIn("not a live market feed", dash.text.lower())
        self.assertNotIn("for the demo", dash.text.lower())
        self.assertIn("11215", dash.text)
        self.assertIn("Median price", dash.text)
        self.assertIn("Price per sq ft", dash.text)
        self.assertIn("Estimates only. Not an appraisal or a commitment to lend.", dash.text)
        self.assertIn("Benchmark rates as of", dash.text)
        self.assertIn("6.55%", dash.text)
        self.assertIn('href="tel:+19174999599"', dash.text)
        self.assertIn("mailto:zchayo@mfmbankers.com", dash.text)
        self.assertNotIn('href="tel:"', dash.text)
        self.assertNotIn('href="#"', dash.text)

        start = self.client.get("/start")
        self.assertEqual(start.status_code, 200)
        self.assertNotIn("/digest-demo", start.text)
        invite = self.client.get(f"/start/{token}", follow_redirects=False)
        self.assertIn(invite.status_code, {200, 303})
        if invite.status_code == 200:
            self.assertNotIn("/digest-demo", invite.text)

        missing = self.client.get("/d/not-a-homeowner")
        self.assertEqual(missing.status_code, 404)
        self.assertNotIn("/digest-demo", missing.text)
        self.assertIn("/start", missing.text)

        hub = self.client.get("/digest-demo")
        self.assertEqual(hub.status_code, 200)
        self.assertIn("/digest-demo", hub.text)

    def test_blank_loan_officer_phone_falls_back_to_zalman(self):
        officer = default_loan_officer()
        con = _connect()
        try:
            con.execute("UPDATE loan_officers SET phone = NULL WHERE id = ?", (officer["id"],))
            con.commit()
        finally:
            con.close()
        blank = get_loan_officer(officer["id"])
        self.assertEqual(blank["phone"], "")
        profile = officer_for_homeowner({"loan_officer_id": officer["id"]})
        self.assertEqual(profile["phone_display"], "917-499-9599")
        self.assertEqual(profile["phone_tel"], "+19174999599")
        token = by_scenario("pmi_removal")["token"]
        dash = self.client.get(f"/d/{token}")
        self.assertIn('href="tel:+19174999599"', dash.text)
        self.assertNotIn('href="tel:"', dash.text)

    def test_rate_feed_is_cached_and_falls_back(self):
        reset_tables()
        reset_rate_memory()
        calls = {"n": 0}

        def counting_get(url, timeout=8, follow_redirects=True):
            calls["n"] += 1
            return fake_fred(url, timeout=timeout, follow_redirects=follow_redirects)

        first = current_mortgage_rates(http_get=counting_get, force=True)
        self.assertEqual(first["rate_30"], 7.15)
        self.assertEqual(first["rate_15"], 6.55)
        self.assertEqual(first["as_of"], "2026-12-17")
        self.assertGreaterEqual(calls["n"], 2)
        after_first = calls["n"]
        second = current_mortgage_rates(http_get=counting_get)
        self.assertEqual(second["rate_30"], 7.15)
        self.assertEqual(calls["n"], after_first)

        reset_rate_memory()

        def boom(url, timeout=8, follow_redirects=True):
            raise RuntimeError("offline")

        stale = current_mortgage_rates({"national_rate": "6.30"}, http_get=boom, force=True)
        self.assertEqual(stale["rate_30"], 7.15)
        self.assertTrue(stale["stale"])

        reset_tables()
        reset_rate_memory()
        fallback = current_mortgage_rates(
            {"national_rate": "6.30", "national_source": "On file", "national_asof": "2026-12-01"},
            http_get=boom,
            force=True,
        )
        self.assertEqual(fallback["rate_30"], 6.30)
        self.assertTrue(fallback["fallback"])

    def test_zip_pulse_uses_cached_comps_without_demo_copy(self):
        comps = [
            {"sold_price": 1_765_000, "sqft": 1514, "listed_date": "2026-11-01", "sold_date": "2026-12-21"},
            {"sold_price": 1_410_000, "sqft": 1800, "listed_date": "2026-10-01", "sold_date": "2026-11-24"},
            {"sold_price": 1_100_000, "sqft": 2947, "listed_date": "2026-08-01", "sold_date": "2026-09-30"},
        ]
        stats = stats_from_comps(comps)
        self.assertEqual(stats["comp_count"], 3)
        self.assertEqual(stats["median_price"], 1_410_000)
        self.assertGreater(stats["median_ppsf"], 0)
        valuation = PropertyValuation(
            property_key="hw-garfield-pl",
            address="48 Garfield Place",
            value=2_150_000,
            value_low=2_000_000,
            value_high=2_300_000,
            source="test",
        )
        pulse = zip_pulse({"zip": "11215"}, valuation, comps)
        self.assertIn("11215", pulse["headline"])
        self.assertIn("median", pulse["headline"].lower())
        self.assertNotIn("demo", pulse["summary"].lower())
        self.assertNotIn("sample illustration", pulse["summary"].lower())
        self.assertTrue(any(item["label"] == "Days on market" for item in pulse["details"]))

        token = by_scenario("high_equity_low_rate")["token"]
        dash = self.client.get(f"/d/{token}")
        self.assertIn("median", dash.text.lower())
        self.assertNotIn("holding steady", dash.text)

    def test_email_preview_keeps_live_listing_and_phone_links(self):
        token = by_scenario("refinance")["token"]
        email = self.client.get(f"/digest-demo/email/{token}")
        self.assertEqual(email.status_code, 200)
        self.assertIn("View listing", email.text)
        self.assertIn("https://www.redfin.com/", email.text)
        self.assertIn('href="tel:+19174999599"', email.text)
        self.assertNotIn('href="#"', email.text)
        self.assertIn(f"/d/{token}?src=email", email.text)

    def test_cta_tells_homeowner_the_advisor_will_follow_up(self):
        token = by_scenario("refinance")["token"]
        self.client.get(f"/d/{token}")
        cta = self.client.post(f"/api/hw/{token}/cta", json={"intent": "ask_question"})
        self.assertEqual(cta.status_code, 200)
        self.assertIn("Zalman will follow up", cta.json()["message"])
        self.assertNotIn("Nothing was emailed", cta.json()["message"])
