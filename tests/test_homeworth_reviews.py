"""Verified AggregateRating JSON-LD and review proof strip coverage."""
from __future__ import annotations

import json
import os
import tempfile
import unittest
from html.parser import HTMLParser

if not os.environ.get("DATA_DIR"):
    os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="homeworth-reviews-")
os.environ.pop("PROPERTY_DATA_API_KEY", None)
os.environ.pop("RENTCAST_API_KEY", None)
os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "0"
os.environ["HOMEWORTH_LO_ALERTS_DISABLED"] = "1"

from fastapi.testclient import TestClient  # noqa: E402

import server  # noqa: E402
from homeworth.geo import SAME_AS  # noqa: E402
from homeworth.reviews import (  # noqa: E402
    EXPERIENCE_REVIEWS_URL,
    GOOGLE_REVIEW_COUNT,
    GOOGLE_REVIEWS_URL,
    RATING_VALUE,
    REVIEW_COUNT,
    ZILLOW_REVIEW_COUNT,
)

PROOF_PATHS = ["/", "/guides", "/markets"]
DESKTOP_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0.0.0 Safari/537.36"
MOBILE_UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148"
BANNED = (
    "stress-free",
    "stress free",
    "guaranteed",
    "instant approval",
    "fast approval",
)
REQUIRED_SAME_AS = [
    "https://www.experience.com/reviews/zalman-12642501",
    "https://maps.app.goo.gl/QL457Dz3kj1V7xvJA?g_st=ic",
    "https://maps.app.goo.gl/QL457Dz3kj1V7xvJA",
    "https://www.linkedin.com/in/zalman-chayo-a85519167",
    "https://x.com/Zalmanchayo",
    "https://www.facebook.com/zalmy.chayo",
    "https://www.instagram.com/zalmansmortgage/",
    "https://mfmbankers.com/loanofficers/zalman-chayo/",
    "https://app.qwoted.com/sources/zalman-chayo",
    "https://www.biggerpockets.com/users/zalmanc1",
    "https://nextdoor.com/pages/zalmans-mortgage-home-loans-new-york-city-ny/",
]


class _JsonLdParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self._capture = False
        self.blocks: list[str] = []
        self._buf: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag == "script" and dict(attrs).get("type") == "application/ld+json":
            self._capture = True
            self._buf = []

    def handle_endtag(self, tag):
        if tag == "script" and self._capture:
            self.blocks.append("".join(self._buf))
            self._capture = False

    def handle_data(self, data):
        if self._capture:
            self._buf.append(data)


def _json_ld(html: str) -> list[dict]:
    parser = _JsonLdParser()
    parser.feed(html)
    return [json.loads(block) for block in parser.blocks]


def _lender(schemas: list[dict]) -> dict:
    for item in schemas:
        types = item.get("@type")
        if isinstance(types, list) and "MortgageLender" in types and "FinancialService" in types:
            return item
        if types in {"MortgageLender", "FinancialService", "LocalBusiness"}:
            return item
        if isinstance(types, list) and "FinancialService" in types:
            return item
    raise AssertionError("missing lender schema")


class VerifiedReviewsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(server.app)

    def _assert_proof_strip(self, html: str) -> None:
        self.assertIn('data-region="reviews"', html)
        self.assertIn("HomeWorth", html)
        self.assertIn(RATING_VALUE, html)
        self.assertIn("★", html)
        self.assertIn(f"from {REVIEW_COUNT} verified client reviews", html)
        self.assertIn(
            f"{GOOGLE_REVIEW_COUNT} Google + {ZILLOW_REVIEW_COUNT} Zillow, aggregated on Experience.com",
            html,
        )
        self.assertIn(GOOGLE_REVIEWS_URL, html)
        self.assertIn(EXPERIENCE_REVIEWS_URL, html)
        self.assertIn("Read verified reviews on Google", html)
        self.assertIn("Read verified reviews on Experience.com", html)
        self.assertIn(
            "Zalman Chayo, NMLS #1775411 | Meadowbrook Financial Mortgage Bankers Corp. NMLS #177308 | Equal Housing Lender",
            html,
        )
        self.assertNotIn("RentCast", html)
        for phrase in BANNED:
            self.assertNotIn(phrase, html.lower())

    def _assert_rating_schema(self, html: str) -> None:
        schemas = _json_ld(html)
        self.assertTrue(schemas)
        lender = _lender(schemas)
        types = lender["@type"] if isinstance(lender["@type"], list) else [lender["@type"]]
        self.assertIn("LocalBusiness", types)
        self.assertIn("FinancialService", types)
        self.assertIn("MortgageLender", types)
        rating = lender["aggregateRating"]
        self.assertEqual(rating["@type"], "AggregateRating")
        self.assertEqual(rating["ratingValue"], RATING_VALUE)
        self.assertEqual(rating["reviewCount"], REVIEW_COUNT)
        self.assertEqual(rating["bestRating"], "5")
        self.assertEqual(rating["worstRating"], "1")
        self.assertEqual(lender["sameAs"], SAME_AS)
        for url in REQUIRED_SAME_AS:
            self.assertIn(url, lender["sameAs"])
        rating_blocks = [
            item
            for item in schemas
            if item.get("@type") == "AggregateRating" or "aggregateRating" in item
        ]
        self.assertEqual(len(rating_blocks), 1)

    def test_proof_strip_and_schema_on_home_guides_and_markets(self):
        for path in PROOF_PATHS:
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200, path)
            self._assert_proof_strip(response.text)
            self._assert_rating_schema(response.text)

    def test_pages_return_200_on_desktop_and_mobile(self):
        for path in PROOF_PATHS:
            desktop = self.client.get(path, headers={"User-Agent": DESKTOP_UA})
            mobile = self.client.get(path, headers={"User-Agent": MOBILE_UA})
            self.assertEqual(desktop.status_code, 200, path)
            self.assertEqual(mobile.status_code, 200, path)
            self.assertIn('data-region="reviews"', desktop.text)
            self.assertIn('data-region="reviews"', mobile.text)

    def test_child_seo_pages_do_not_repeat_aggregate_rating(self):
        for path in (
            "/guides/self-employed-heloc-brooklyn-ny",
            "/markets/queens-ny",
            "/brooklyn",
        ):
            html = self.client.get(path).text
            self.assertNotIn('data-region="reviews"', html)
            self.assertNotIn('"aggregateRating"', html)

    def test_review_pages_do_not_call_valuation_provider(self):
        before = getattr(server.provider, "value_calls", None)
        for path in PROOF_PATHS:
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200, path)
        after = getattr(server.provider, "value_calls", None)
        if before is not None and after is not None:
            self.assertEqual(after, before)

    def test_homepage_keeps_calculator_and_adds_homeworth_proof(self):
        home = self.client.get("/")
        self.assertEqual(home.status_code, 200)
        html = home.text
        self.assertIn("What can you afford?", html)
        self.assertIn("hw-review-proof-home", html)
        self.assertIn("#111417", html)
        self.assertIn("#d8b579", html)
        self.assertIn("#d4b483", html)
        self.assertIn("#1f252b", html)
        self.assertNotIn("background:#f9f7f1", html)
        self.assertNotIn("#055AC0", html)

        header_at = html.find("Mortgage Loan Originator · Meadowbrook Financial")
        tabs_at = html.find("Buy a home")
        heloc_at = html.find("id=heloc")
        reviews_at = html.find('data-region="reviews"')
        discover_at = html.find('data-region="discover"')
        footer_at = html.find("<footer>")
        self.assertGreater(header_at, 0)
        self.assertGreater(tabs_at, header_at)
        self.assertGreater(heloc_at, tabs_at)
        self.assertGreater(reviews_at, heloc_at)
        self.assertGreater(discover_at, reviews_at)
        self.assertGreater(footer_at, discover_at)

        self.assertIn('href="/brooklyn/heloc"', html)
        self.assertIn('href="/brooklyn/dscr-loans"', html)
        self.assertIn('href="/brooklyn/self-employed-mortgages"', html)
        self.assertIn('href="/brooklyn/investment-property-heloc"', html)
        self.assertIn('href="/brooklyn"', html)
        self.assertIn('href="/guides"', html)
        self.assertIn('href="/markets"', html)
        self.assertIn('href="/guides/self-employed-heloc-brooklyn-ny"', html)
        self.assertIn('href="/guides/heloc-vs-cash-out-refinance-brooklyn"', html)
        self.assertIn("If you already know the loan question, start with a", html)
        self._assert_proof_strip(html)
        self._assert_rating_schema(html)
