"""Phase 1 coverage: monthly cache, amortization / PMI / equity, pages, and engagement."""
from __future__ import annotations

import os
import tempfile
import unittest
from datetime import date

os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="homeworth-test-")
os.environ.pop("PROPERTY_DATA_API_KEY", None)
os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "0"

from fastapi.testclient import TestClient  # noqa: E402

import server  # noqa: E402
import v1  # noqa: E402
from homeworth.amort import loan_pi, payments_made, project_payoff, walk_balance  # noqa: E402
from homeworth.report import Assumptions, build_report  # noqa: E402
from homeworth.seed import HOMEOWNERS, by_scenario, full_address  # noqa: E402
from homeworth.store import cache_snapshot, get_monthly_valuation, reset_tables  # noqa: E402
from pmi import pmi_rate  # noqa: E402
from providers.base import PropertyValuation  # noqa: E402
from providers.demo import DemoProvider  # noqa: E402

BANNED = ("stress-free", "stress free", "guaranteed", "deals that actually get done")
AS_OF = date(2026, 12, 21)
SETTINGS = {
    "national_rate": "6.30",
    "national_source": "Freddie Mac PMMS (test)",
    "heloc_rate": "7.99",
    "national_asof": "2026-12-17",
}


def _outside_identity(html: str) -> str:
    import re

    cleaned = re.sub(r'data-region="advisor".*?data-region-end="advisor"', "", html, flags=re.S)
    cleaned = re.sub(r'data-region="compliance".*?data-region-end="compliance"', "", cleaned, flags=re.S)
    return cleaned


class AmortizationTests(unittest.TestCase):
    def test_payment_comes_from_buy_calc(self):
        pi = loan_pi(200_000, 6.5, 30)
        self.assertAlmostEqual(pi, v1.pmt(200_000, 6.5, 30), places=3)
        priced = v1.buy_calc(
            {"price": 400_000, "down": 200_000, "rate": 6.5, "term": 30, "taxAnnual": 0, "insuranceAnnual": 0, "hoaMonthly": 0}
        )
        self.assertAlmostEqual(pi, priced["pi"], places=4)

    def test_first_month_and_full_payoff(self):
        payment = loan_pi(100_000, 6, 30)
        first = walk_balance(100_000, 6, payment, 1)
        self.assertAlmostEqual(first["interest_paid"], 500, delta=0.05)
        self.assertGreater(first["principal_paid"], 90)
        self.assertLess(first["balance"], 100_000)
        self.assertAlmostEqual(first["principal_paid"] + first["balance"], 100_000, delta=0.02)
        done = walk_balance(100_000, 6, payment, 361)
        self.assertLess(done["balance"], 1.0)

    def test_extra_principal_shortens_payoff(self):
        payment = loan_pi(300_000, 6.5, 30)
        baseline = project_payoff(300_000, 6.5, payment, 0)
        extra = project_payoff(300_000, 6.5, payment, 200)
        self.assertLess(extra["months"], baseline["months"])
        self.assertLess(extra["interest_paid"], baseline["interest_paid"])
        self.assertGreater(baseline["interest_paid"] - extra["interest_paid"], 1000)

    def test_payments_made_counts_completed_installments(self):
        self.assertEqual(payments_made(date(2016, 4, 1), date(2026, 12, 21), 360), 128)
        self.assertEqual(payments_made(date(2024, 7, 1), date(2026, 12, 21), 360), 29)
        self.assertEqual(payments_made(date(2026, 12, 1), date(2026, 11, 1), 360), 0)

    def test_pmi_grid_drops_at_eighty_percent(self):
        self.assertEqual(pmi_rate(0.80), 0.0)
        self.assertEqual(pmi_rate(0.788), 0.0)
        self.assertEqual(pmi_rate(0.90, "720-739"), 0.46)
        self.assertGreater(pmi_rate(0.95), pmi_rate(0.90))


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.provider = DemoProvider()

    def _report(self, scenario: str, assumptions: Assumptions | None = None, as_of: date = AS_OF):
        homeowner = by_scenario(scenario)
        valuation = self.provider.estimate_value(property_key=homeowner["property_key"])
        self.assertIsNotNone(valuation)
        self.assertEqual(valuation.address, full_address(homeowner))
        return build_report(
            homeowner,
            valuation,
            cache_hit=False,
            settings=SETTINGS,
            assumptions=assumptions,
            as_of=as_of,
        )

    def test_equity_is_value_minus_amortized_balance(self):
        for scenario in ("high_equity_low_rate", "pmi_removal", "refinance"):
            report = self._report(scenario)
            figures = report["figures"]
            self.assertAlmostEqual(figures["equity"], figures["value"] - figures["balance"], places=2)
            self.assertGreater(figures["balance"], 0)
            self.assertGreater(figures["equity"], 0)
            self.assertTrue(report["binds"]["value"].startswith("$"))

    def test_low_rate_owner_keeps_equity_for_a_heloc(self):
        report = self._report("high_equity_low_rate")
        figures = report["figures"]
        self.assertLess(figures["ltv"], 0.40)
        self.assertGreater(figures["heloc_available_80"], 500_000)
        self.assertLess(figures["monthly_savings_30"], 0)
        self.assertEqual(figures["pmi_monthly"], 0)
        self.assertEqual(report["homeowner"]["note_rate"], 3.25)
        tiers = report["heloc"]["tiers"]
        self.assertEqual([tier["cltv"] for tier in tiers], [0.80, 0.85, 0.90])

    def test_recent_buyer_is_at_or_under_pmi_threshold(self):
        report = self._report("pmi_removal")
        figures = report["figures"]
        self.assertLessEqual(figures["ltv"], 0.80)
        self.assertTrue(figures["pmi_removable"])
        self.assertEqual(figures["pmi_monthly"], 0)
        self.assertGreater(figures["original_pmi_monthly"], 300)
        self.assertIn("80%", report["refi"]["pmi"]["note"])

    def test_higher_rate_refi_lowers_principal_and_interest(self):
        report = self._report("refinance")
        self.assertGreater(report["figures"]["monthly_savings_30"], 400)
        self.assertEqual(report["homeowner"]["note_rate"], 7.375)
        self.assertIn("less in principal and interest", report["refi"]["note"])

    def test_value_vote_scales_the_cached_figure(self):
        report = self._report("high_equity_low_rate", Assumptions(value_vote="too_low"))
        self.assertAlmostEqual(report["figures"]["value"], 2_150_000 * 1.05, delta=1)
        self.assertAlmostEqual(report["figures"]["equity"], report["figures"]["value"] - report["figures"]["balance"], places=2)
        spot = self._report("high_equity_low_rate", Assumptions(value_vote="spot_on"))
        self.assertEqual(spot["figures"]["value"], 2_150_000)

    def test_extra_payment_changes_interest_saved(self):
        baseline = self._report("high_equity_low_rate")
        extra = self._report("high_equity_low_rate", Assumptions(extra_monthly=400))
        self.assertEqual(baseline["figures"]["interest_saved"], 0)
        self.assertGreater(extra["figures"]["interest_saved"], 10_000)
        self.assertGreater(extra["figures"]["months_saved"], 12)

    def test_tradeup_reuses_buy_calc_housing(self):
        report = self._report("refinance", Assumptions(down_pct=20, compare_rate=6.3))
        self.assertGreater(report["figures"]["net_proceeds"], 0)
        self.assertGreater(report["figures"]["tradeup_price"], report["figures"]["net_proceeds"])
        self.assertGreater(report["figures"]["tradeup_housing"], 0)


class CacheTests(unittest.TestCase):
    def test_same_month_hits_and_next_month_pulls_again(self):
        reset_tables()

        class Fake:
            def __init__(self):
                self.calls = 0

            def estimate_value(self, *, property_key, address=None):
                self.calls += 1
                return PropertyValuation(
                    property_key=property_key,
                    address=address or "",
                    value=500_000 + self.calls,
                    value_low=480_000,
                    value_high=520_000,
                    source="fake",
                    confidence="test",
                )

        fake = Fake()
        first = get_monthly_valuation("unit-prop", "1 Sample St", fake, when=date(2026, 12, 2))
        second = get_monthly_valuation("unit-prop", "1 Sample St", fake, when=date(2026, 12, 28))
        third = get_monthly_valuation("unit-prop", "1 Sample St", fake, when=date(2027, 1, 4))
        self.assertFalse(first.cache_hit)
        self.assertTrue(second.cache_hit)
        self.assertFalse(third.cache_hit)
        self.assertEqual(fake.calls, 2)
        self.assertEqual(first.value, second.value)
        self.assertNotEqual(first.value, third.value)
        snap = cache_snapshot(["unit-prop"], when=date(2027, 1, 4))
        self.assertTrue(snap["unit-prop"]["cached"])
        self.assertEqual(snap["unit-prop"]["pull_count"], 2)
        self.assertEqual(fake.calls, 2)

    def test_missing_property_is_not_cached(self):
        reset_tables()

        class Empty:
            def __init__(self):
                self.calls = 0

            def estimate_value(self, *, property_key, address=None):
                self.calls += 1
                return None

        empty = Empty()
        self.assertIsNone(get_monthly_valuation("missing", "404 Road", empty, when=date(2026, 12, 1)))
        self.assertIsNone(get_monthly_valuation("missing", "404 Road", empty, when=date(2026, 12, 2)))
        self.assertEqual(empty.calls, 2)


class PageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(server.app)

    def setUp(self):
        reset_tables()
        self.calls = server.provider.value_calls

    def test_existing_engine_routes_still_respond(self):
        home = self.client.get("/")
        self.assertEqual(home.status_code, 200)
        self.assertIn("What can you afford?", home.text)
        health = self.client.get("/api/health")
        self.assertTrue(health.json()["ok"])
        self.assertEqual(health.json()["provider"], "DemoProvider")
        calc = self.client.post(
            "/api/calc",
            json={"price": 500000, "down": 50000, "rate": 6.5, "term": 30, "income": 12000, "taxAnnual": 6000, "insuranceAnnual": 1500},
        )
        self.assertEqual(calc.status_code, 200)
        self.assertGreater(calc.json()["principalAndInterest"], 0)
        self.assertTrue(calc.json()["pmiRequired"])
        suggest = self.client.get("/api/suggest", params={"q": "park", "logPartial": "false"})
        self.assertEqual(suggest.status_code, 200)
        self.assertGreater(len(suggest.json()), 0)

    def test_hub_lists_homeowners_without_pulling_values(self):
        page = self.client.get("/digest-demo")
        self.assertEqual(page.status_code, 200)
        self.assertIn("HomeWorth", page.text)
        for homeowner in HOMEOWNERS:
            self.assertIn(f"{homeowner['first_name']} {homeowner['last_name']}", page.text)
            self.assertIn(f"/digest-demo/email/{homeowner['token']}", page.text)
            self.assertIn(f"/d/{homeowner['token']}", page.text)
        self.assertIn("Not yet pulled", page.text)
        self.assertIn("0 pulls", page.text)
        self.assertIn("No engagement yet", page.text)
        self.assertEqual(server.provider.value_calls, self.calls)
        self.assertNotIn("Meadowbrook", _outside_identity(page.text))

    def test_email_preview_does_not_call_provider_or_reveal_value(self):
        token = by_scenario("high_equity_low_rate")["token"]
        page = self.client.get(f"/digest-demo/email/{token}")
        self.assertEqual(page.status_code, 200)
        self.assertIn("See your value", page.text)
        self.assertIn("Your new home value estimate is ready", page.text)
        self.assertIn("Nearby comps", page.text)
        self.assertIn("266 10th St #3", page.text)
        self.assertIn("/hw-static/comps/11215-266-10th.jpg", page.text)
        self.assertIn("Sold Dec 2026", page.text)
        self.assertIn(f"/d/{token}?src=email", page.text)
        self.assertIn("HomeWorth", page.text)
        self.assertNotIn("$2,150,000", page.text)
        self.assertNotIn("2150000", page.text)
        self.assertNotIn("$1,095,000", page.text)
        self.assertNotIn("$940,000", page.text)
        self.assertEqual(server.provider.value_calls, self.calls)
        outside = _outside_identity(page.text)
        self.assertNotIn("Zalman", outside)
        self.assertNotIn("Meadowbrook", outside)
        self.assertNotIn("1775411", outside)
        self.assertIn("Zalman Chayo", page.text)
        self.assertIn("NMLS #1775411", page.text)
        self.assertIn("NMLS #177308", page.text)
        self.assertIn("Equal Housing Lender", page.text)
        for phrase in BANNED:
            self.assertNotIn(phrase, page.text.lower())

    def test_dashboard_caches_repeat_loads_and_logs_engagement(self):
        homeowner = by_scenario("pmi_removal")
        token = homeowner["token"]
        email = self.client.get(f"/digest-demo/email/{token}")
        self.assertEqual(email.status_code, 200)
        self.assertEqual(server.provider.value_calls, self.calls)

        first = self.client.get(f"/d/{token}?src=email")
        self.assertEqual(first.status_code, 200)
        self.assertIn('data-cache-hit="0"', first.text)
        self.assertIn("The estimated value of your home is", first.text)
        self.assertIn("That means the net worth of the home to you is", first.text)
        self.assertIn("Tune value", first.text)
        self.assertIn("View Calculation", first.text)
        self.assertIn("Tap + hold on graph", first.text)
        self.assertIn("Purchase a new home", first.text)
        self.assertIn("Buy an investment property", first.text)
        self.assertIn("$1,095,000", first.text)
        self.assertEqual(server.provider.value_calls, self.calls + 1)
        outside = _outside_identity(first.text)
        self.assertNotIn("Meadowbrook", outside)
        self.assertNotIn("1775411", outside)
        self.assertNotIn("177308", outside)
        self.assertIn("Zalman Chayo", first.text)
        self.assertIn("NMLS #1775411", first.text)
        self.assertIn("Ask Zalman about this", first.text)
        self.assertIn("What option is best?", first.text)
        self.assertIn('type="checkbox" switch', first.text)
        self.assertIn("Want an expert opinion?", first.text)
        self.assertIn("Use $", first.text)
        for phrase in BANNED:
            self.assertNotIn(phrase, first.text.lower())

        second = self.client.get(f"/d/{token}")
        self.assertIn('data-cache-hit="1"', second.text)
        self.assertEqual(server.provider.value_calls, self.calls + 1)
        snap = cache_snapshot([homeowner["property_key"]])
        self.assertTrue(snap[homeowner["property_key"]]["cached"])
        self.assertEqual(snap[homeowner["property_key"]]["pull_count"], 1)

        status = self.client.get("/api/hw/demo-status")
        self.assertEqual(status.status_code, 200)
        body = status.json()
        row = next(item for item in body["homeowners"] if item["token"] == token)
        self.assertTrue(row["cached"])
        self.assertEqual(row["pullCount"], 1)
        types = [event["eventType"] for event in body["events"]]
        self.assertIn("email_preview_click", types)
        self.assertIn("dashboard_open", types)
        self.assertEqual(server.provider.value_calls, self.calls + 1)

        other = by_scenario("refinance")["token"]
        untouched = next(item for item in body["homeowners"] if item["token"] == other)
        self.assertFalse(untouched["cached"])
        self.assertEqual(untouched["pullCount"], 0)

    def test_scenario_and_cta_are_logged_without_another_pull(self):
        token = by_scenario("refinance")["token"]
        opened = self.client.get(f"/d/{token}")
        self.assertEqual(opened.status_code, 200)
        self.assertEqual(server.provider.value_calls, self.calls + 1)

        scenario = self.client.post(
            f"/api/hw/{token}/scenario",
            json={"extraMonthly": 250, "cltv": 0.85, "draw": 40000, "compareRate": 6.25, "downPct": 15},
        )
        self.assertEqual(scenario.status_code, 200)
        payload = scenario.json()
        self.assertGreater(payload["figures"]["interest_saved"], 0)
        self.assertAlmostEqual(payload["state"]["cltv"], 0.85, places=4)
        self.assertEqual(server.provider.value_calls, self.calls + 1)

        cta = self.client.post(f"/api/hw/{token}/cta", json={"intent": "ask_question"})
        self.assertEqual(cta.status_code, 200)
        self.assertIn("will follow up", cta.json()["message"])
        bad = self.client.post(f"/api/hw/{token}/cta", json={"intent": "buy_now"})
        self.assertEqual(bad.status_code, 400)

        events = self.client.get("/api/hw/demo-status").json()["events"]
        kinds = {event["eventType"] for event in events}
        self.assertIn("scenario_change", kinds)
        self.assertIn("cta_click", kinds)
        question = next(event for event in events if event["intent"] == "ask_question")
        self.assertEqual(question["detail"], "Question")
        self.assertEqual(server.provider.value_calls, self.calls + 1)

    def test_unknown_token_is_a_not_found_page(self):
        missing = self.client.get("/d/not-a-homeowner")
        self.assertEqual(missing.status_code, 404)
        self.assertIn("This report link is not available", missing.text)
        self.assertNotIn("/digest-demo", missing.text)
        self.assertEqual(self.client.get("/api/hw/report/not-a-homeowner").status_code, 404)

    def test_value_tune_updates_equity_without_another_pull(self):
        token = by_scenario("high_equity_low_rate")["token"]
        opened = self.client.get(f"/d/{token}")
        self.assertEqual(opened.status_code, 200)
        self.assertEqual(server.provider.value_calls, self.calls + 1)
        tuned = self.client.post(f"/api/hw/{token}/value-feedback", json={"vote": "too_low"})
        self.assertEqual(tuned.status_code, 200)
        self.assertGreater(tuned.json()["figures"]["value"], 2_150_000)
        self.assertAlmostEqual(
            tuned.json()["figures"]["equity"],
            tuned.json()["figures"]["value"] - tuned.json()["figures"]["balance"],
            places=1,
        )
        self.assertEqual(server.provider.value_calls, self.calls + 1)
        events = self.client.get("/api/hw/demo-status").json()["events"]
        self.assertTrue(any(event["eventType"] == "value_feedback" and event["intent"] == "too_low" for event in events))
        script = self.client.get("/hw-static/dashboard.js")
        self.assertEqual(script.status_code, 200)
        self.assertIn("function triggerHaptic()", script.text)
        self.assertIn("navigator.vibrate(8)", script.text)
        self.assertIn("prefers-reduced-motion", script.text)
        self.assertIn("hapticDetent", script.text)

        custom = self.client.post(
            f"/api/hw/{token}/value-feedback",
            json={"vote": "custom", "tunedValue": 2_200_000},
        )
        self.assertEqual(custom.status_code, 200)
        self.assertEqual(custom.json()["figures"]["value"], 2_200_000)
        self.assertEqual(server.provider.value_calls, self.calls + 1)
        self.assertTrue(custom.json()["history"])
        self.assertEqual(custom.json()["history"][-1]["value"], 2_200_000)

    def test_dashboard_interactions_log_without_another_pull(self):
        token = by_scenario("high_equity_low_rate")["token"]
        opened = self.client.get(f"/d/{token}")
        self.assertEqual(opened.status_code, 200)
        self.assertIn("If you bought another home, how much could you afford?", opened.text)
        self.assertIn("Keep 3.25% + HELOC", opened.text)
        self.assertIn("Create an emergency reserve", opened.text)
        self.assertIn("Nearby comps", opened.text)
        self.assertIn("266 10th St #3", opened.text)
        self.assertIn("/hw-static/comps/11215-266-10th.jpg", opened.text)
        self.assertEqual(server.provider.value_calls, self.calls + 1)

        for event_type, detail in (
            ("tune_open", "Tune value"),
            ("expert_opinion", "Want an expert opinion"),
            ("tile_tap", "Purchase a new home"),
            ("carousel_swipe", "Home renovation"),
            ("calc_open", "View Calculation"),
        ):
            logged = self.client.post(
                f"/api/hw/{token}/event",
                json={"eventType": event_type, "detail": detail},
            )
            self.assertEqual(logged.status_code, 200)
            self.assertTrue(logged.json()["ok"])

        bad = self.client.post(f"/api/hw/{token}/event", json={"eventType": "not_a_real_event"})
        self.assertEqual(bad.status_code, 400)
        cta = self.client.post(f"/api/hw/{token}/cta", json={"intent": "call_advisor"})
        self.assertEqual(cta.status_code, 200)
        self.assertEqual(server.provider.value_calls, self.calls + 1)

        events = self.client.get("/api/hw/demo-status").json()["events"]
        kinds = {event["eventType"] for event in events}
        self.assertIn("tune_open", kinds)
        self.assertIn("expert_opinion", kinds)
        self.assertIn("tile_tap", kinds)
        self.assertIn("carousel_swipe", kinds)
        self.assertIn("cta_click", kinds)

    def test_sold_comp_photos_are_local_and_served(self):
        from homeworth.seed import COMP_PHOTO_DIR, HOMEOWNERS, nearby_sales

        for homeowner in HOMEOWNERS:
            sales = nearby_sales(homeowner["zip"], homeowner)
            self.assertGreaterEqual(len(sales), 3)
            for sale in sales:
                for key in (
                    "address",
                    "sold_price",
                    "sold_date",
                    "beds",
                    "baths",
                    "sqft",
                    "distance_miles",
                    "photo_url",
                    "listing_url",
                    "source",
                ):
                    self.assertIn(key, sale)
                self.assertTrue(sale["photo_src"].startswith("/hw-static/comps/"))
                photo = COMP_PHOTO_DIR / sale["photo_file"]
                self.assertTrue(photo.is_file(), sale["photo_file"])
                self.assertGreater(photo.stat().st_size, 20_000)
                served = self.client.get(sale["photo_src"])
                self.assertEqual(served.status_code, 200)
                self.assertEqual(served.headers["content-type"], "image/jpeg")
                self.assertGreater(len(served.content), 20_000)
                self.assertTrue(sale["listing_url"].startswith("https://www.redfin.com/"))
                self.assertEqual(sale["source"], "Redfin")
                self.assertIsNotNone(sale["distance_miles"])


if __name__ == "__main__":
    unittest.main()
