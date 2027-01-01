"""Search Console authority consolidation for HomeWorth target pages."""
from __future__ import annotations

import html as html_lib
import os
import tempfile
import unittest
from html.parser import HTMLParser

if not os.environ.get("DATA_DIR"):
    os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="homeworth-gsc-")
os.environ.pop("PROPERTY_DATA_API_KEY", None)
os.environ.pop("RENTCAST_API_KEY", None)
os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "0"
os.environ["HOMEWORTH_LO_ALERTS_DISABLED"] = "1"

from fastapi.testclient import TestClient  # noqa: E402

import server  # noqa: E402
from homeworth.geo import PAGES, SERVICE_HUBS, sitemap_paths  # noqa: E402
from homeworth.guides import GUIDES  # noqa: E402
from homeworth.markets import MARKETS  # noqa: E402

BANNED = (
    "stress-free",
    "stress free",
    "guaranteed",
    "deals that actually get done",
    "instant approval",
    "fast approval",
)


class _InlineLinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links: list[tuple[str, str]] = []
        self._href = None
        self._text: list[str] = []
        self._capture = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and "geo-inline-link" in attrs.get("class", ""):
            self._capture = True
            self._href = attrs.get("href")
            self._text = []

    def handle_endtag(self, tag):
        if tag == "a" and self._capture:
            self.links.append((self._href or "", "".join(self._text).strip()))
            self._capture = False
            self._href = None
            self._text = []

    def handle_data(self, data):
        if self._capture:
            self._text.append(data)


def _inline_links(html: str) -> list[tuple[str, str]]:
    parser = _InlineLinkParser()
    parser.feed(html)
    return parser.links


def _anchors_to(html: str, href: str) -> list[str]:
    return [anchor for link_href, anchor in _inline_links(html) if link_href == href]


class GscConsolidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(server.app)

    def _html(self, path: str) -> str:
        response = self.client.get(path)
        self.assertEqual(response.status_code, 200, path)
        return response.text

    def test_brooklyn_heloc_owns_home_equity_lender_query(self):
        html = self._html("/brooklyn/heloc")
        title = SERVICE_HUBS["heloc"]["title"]
        h1 = SERVICE_HUBS["heloc"]["h1"]
        self.assertIn(f"<title>{html_lib.escape(title)}</title>", html)
        self.assertIn("Home Equity Lenders in Brooklyn, NY", title)
        self.assertIn("Brooklyn HELOC", title)
        self.assertIn("home equity lenders in brooklyn, ny", h1.lower())
        self.assertIn("Brooklyn home equity line of credit", h1)
        self.assertIn("Home equity lenders in Brooklyn, NY", html)
        self.assertIn("Brooklyn home equity line of credit", html)
        self.assertIn("New York City home equity line of credit", html)
        self.assertIn("<h1>", html)
        h1_at = html.find("<h1>")
        opening = html[h1_at : h1_at + 1800].lower()
        self.assertIn("home equity lenders in brooklyn, ny", opening)
        self.assertIn("brooklyn home equity line of credit", opening)

        brooklyn = self._html("/brooklyn")
        self.assertNotIn("Home Equity Lenders", brooklyn[brooklyn.find("<title>") : brooklyn.find("</title>")])
        self.assertTrue(_anchors_to(brooklyn, "/brooklyn/heloc"))
        self.assertTrue(
            any("home equity lender" in anchor.lower() or "heloc" in anchor.lower() for anchor in _anchors_to(brooklyn, "/brooklyn/heloc"))
        )

        guides = self._html("/guides")
        self.assertTrue(_anchors_to(guides, "/brooklyn/heloc"))
        self.assertTrue(
            any(
                "new york city home equity line of credit" in anchor.lower()
                or "brooklyn home equity" in anchor.lower()
                or "heloc" in anchor.lower()
                for anchor in _anchors_to(guides, "/brooklyn/heloc")
            )
        )

        for path in (
            "/brooklyn/crown-heights-heloc",
            "/brooklyn/bed-stuy-brownstone-heloc",
            "/brooklyn/east-flatbush-home-equity",
            "/brooklyn/borough-park-self-employed-mortgage",
            "/brooklyn/park-slope-dscr-loans",
            "/brooklyn/williamsburg-investment-property-heloc",
        ):
            html = self._html(path)
            anchors = _anchors_to(html, "/brooklyn/heloc")
            self.assertTrue(anchors, f"{path} missing in-body link to /brooklyn/heloc")
            self.assertTrue(
                any(
                    "brooklyn home equity" in anchor.lower() or "brooklyn heloc" in anchor.lower()
                    for anchor in anchors
                ),
                f"{path} anchors to /brooklyn/heloc are too generic: {anchors}",
            )

    def test_investment_property_heloc_guide_is_the_non_owner_occupied_target(self):
        guide = GUIDES["investment-property-heloc-vacant-or-rented"]
        html = self._html(guide["path"])
        self.assertIn("Non-Owner-Occupied", guide["title"])
        self.assertIn("Investment Property HELOC", guide["title"])
        self.assertIn("non-owner-occupied", guide["h1"].lower())
        self.assertIn("investment property heloc", guide["h1"].lower())
        self.assertIn("vacant or rented", guide["h1"].lower())
        opening = html_lib.unescape(html[html.find('class="guide-answer"') : html.find('class="guide-answer"') + 1600]).lower()
        for phrase in (
            "non-owner-occupied heloc",
            "investment property",
            "vacant",
            "new york",
            "new jersey",
            "florida",
        ):
            self.assertIn(phrase, opening)

        for path in (
            "/brooklyn/investment-property-heloc",
            "/markets/south-florida",
            "/markets/central-florida",
            "/guides",
        ):
            source = self._html(path)
            anchors = _anchors_to(source, guide["path"])
            self.assertTrue(anchors, f"{path} missing in-body link to {guide['path']}")
            self.assertTrue(
                any(
                    "heloc" in anchor.lower() or "non-owner-occupied" in anchor.lower()
                    for anchor in anchors
                ),
                f"{path} anchors to investment guide are too generic: {anchors}",
            )

    def test_queens_page_covers_high_intent_cluster_and_receives_links(self):
        market = MARKETS["queens-ny"]
        html = self._html(market["path"])
        for phrase in (
            "Flushing",
            "Astoria",
            "apartment loan",
            "cash-out HELOC",
            "1099",
            "Non-QM",
        ):
            self.assertIn(phrase, html)
        self.assertIn("Flushing", market["h1"])
        self.assertIn("Astoria", market["h1"])
        self.assertIn("/guides/heloc-vs-cash-out-refinance-brooklyn", html)
        self.assertIn("/guides/bank-statement-non-qm-mortgages-ny-nj-fl", html)

        for path in (
            "/markets",
            "/guides/heloc-vs-cash-out-refinance-brooklyn",
            "/guides/bank-statement-non-qm-mortgages-ny-nj-fl",
        ):
            source = self._html(path)
            self.assertTrue(
                _anchors_to(source, "/markets/queens-ny"),
                f"{path} missing in-body link to /markets/queens-ny",
            )

        cashout = self._html("/guides/heloc-vs-cash-out-refinance-brooklyn")
        self.assertTrue(
            any("queens" in anchor.lower() for anchor in _anchors_to(cashout, "/markets/queens-ny"))
        )
        bank = self._html("/guides/bank-statement-non-qm-mortgages-ny-nj-fl")
        self.assertTrue(
            any("queens" in anchor.lower() for anchor in _anchors_to(bank, "/markets/queens-ny"))
        )

    def test_near_top_four_queries_are_supported_on_target_pages(self):
        heloc = self._html("/brooklyn/heloc")
        self.assertIn("New York City home equity line of credit", heloc)
        guides = self._html("/guides")
        self.assertTrue(_anchors_to(guides, "/brooklyn/heloc"))
        self.assertIn("New York City home equity line of credit", guides)

        nassau = MARKETS["nassau-county-long-island-ny"]
        html = self._html(nassau["path"])
        self.assertIn("Long Island Home Equity", nassau["title"])
        self.assertIn("HELOC", nassau["title"])
        self.assertIn("Long Island home equity", nassau["h1"])
        self.assertIn("HELOC", nassau["h1"])
        opening = html[html.find("<h1>") : html.find("<h1>") + 1800]
        self.assertIn("Long Island home equity", opening)
        self.assertIn("HELOC", opening)

        markets = self._html("/markets")
        self.assertTrue(_anchors_to(markets, "/markets/nassau-county-long-island-ny"))
        self.assertTrue(
            any("long island home equity" in anchor.lower() for anchor in _anchors_to(markets, nassau["path"]))
        )
        self.assertTrue(_anchors_to(guides, nassau["path"]))
        self.assertTrue(
            any("long island home equity" in anchor.lower() for anchor in _anchors_to(guides, nassau["path"]))
        )

    def test_updated_internal_links_resolve_and_copy_stays_compliant(self):
        targets = {
            "/brooklyn/heloc",
            "/guides/investment-property-heloc-vacant-or-rented",
            "/markets/queens-ny",
            "/markets/nassau-county-long-island-ny",
        }
        for path in sitemap_paths():
            html = self._html(path)
            for href, anchor in _inline_links(html):
                resolved = self.client.get(href)
                self.assertEqual(resolved.status_code, 200, f"{path} -> {href}")
                self.assertTrue(anchor)
            if path in targets or path in {
                "/brooklyn",
                "/guides",
                "/markets",
                "/brooklyn/investment-property-heloc",
                "/markets/south-florida",
                "/markets/central-florida",
                "/guides/heloc-vs-cash-out-refinance-brooklyn",
                "/guides/bank-statement-non-qm-mortgages-ny-nj-fl",
            }:
                self.assertIn("HomeWorth", html)
                self.assertNotIn("RentCast", html)
                for phrase in BANNED:
                    self.assertNotIn(phrase, html.lower())

        home = self._html("/")
        reviews_at = home.find('data-region="reviews"')
        discover_at = home.find('data-region="discover"')
        footer_at = home.find("<footer>")
        self.assertGreater(reviews_at, 0)
        self.assertGreater(discover_at, reviews_at)
        self.assertGreater(footer_at, discover_at)
        for page in PAGES.values():
            self.assertEqual(self.client.get(page["path"]).status_code, 200, page["path"])
