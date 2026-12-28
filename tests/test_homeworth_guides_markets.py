"""Guides, regional markets, sitemap, and llms.txt coverage."""
from __future__ import annotations

import html as html_lib
import json
import os
import re
import tempfile
import unittest
from html.parser import HTMLParser

if not os.environ.get("DATA_DIR"):
    os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="homeworth-guides-")
os.environ.pop("PROPERTY_DATA_API_KEY", None)
os.environ.pop("RENTCAST_API_KEY", None)
os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "0"
os.environ["HOMEWORTH_LO_ALERTS_DISABLED"] = "1"

from fastapi.testclient import TestClient  # noqa: E402

import server  # noqa: E402
from homeworth.geo import PAGES, SERVICE_HUBS, SITE, sitemap_paths  # noqa: E402
from homeworth.guides import GUIDES, GUIDES_HUB  # noqa: E402
from homeworth.markets import MARKETS, MARKETS_HUB  # noqa: E402
from homeworth.richtext import plain_text  # noqa: E402

BANNED = (
    "stress-free",
    "stress free",
    "guaranteed",
    "deals that actually get done",
    "keep deals alive",
    "instant approval",
    "fast approval",
)
GUIDE_PATHS = [GUIDES_HUB["path"], *[guide["path"] for guide in GUIDES.values()]]
MARKET_PATHS = [MARKETS_HUB["path"], *[market["path"] for market in MARKETS.values()]]
NEW_HTML_PATHS = [*GUIDE_PATHS, *MARKET_PATHS]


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


def _schema_types(schemas: list[dict]) -> list[str]:
    types: list[str] = []
    for schema in schemas:
        schema_type = schema.get("@type")
        if isinstance(schema_type, list):
            types.extend(schema_type)
        else:
            types.append(schema_type)
    return types


class GuidesAndMarketsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(server.app)

    def _assert_compliance(self, html: str) -> None:
        self.assertIn("Zalman Chayo | Mortgage Loan Originator | NMLS #1775411", html)
        self.assertIn("Meadowbrook Financial Mortgage Bankers Corp. | NMLS #177308", html)
        self.assertIn("Equal Housing Lender", html)
        self.assertIn("110 Stewart Ave, Hicksville, NY 11801", html)
        self.assertIn("(917) 499-9599", html)
        self.assertIn("tel:+19174999599", html)
        self.assertIn("Financing options and terms depend on borrower and property eligibility.", html)
        self.assertIn("HomeWorth", html)
        self.assertNotIn("RentCast", html)
        for phrase in BANNED:
            self.assertNotIn(phrase, html.lower())

    def test_guides_hub_and_guide_pages_are_answer_first(self):
        hub = self.client.get("/guides")
        self.assertEqual(hub.status_code, 200)
        self.assertIn(html_lib.escape(GUIDES_HUB["h1"]), hub.text)
        self.assertIn('rel="canonical" href="https://myhomeequitynow.com/guides"', hub.text)
        for guide in GUIDES.values():
            self.assertIn(guide["path"], hub.text)
        self._assert_compliance(hub.text)
        hub_types = _schema_types(_json_ld(hub.text))
        self.assertIn("Person", hub_types)
        self.assertIn("Organization", hub_types)
        self.assertIn("WebSite", hub_types)
        self.assertIn("Person", hub_types)
        self.assertIn("BreadcrumbList", hub_types)

        for guide in GUIDES.values():
            response = self.client.get(guide["path"])
            self.assertEqual(response.status_code, 200, guide["path"])
            html = response.text
            self.assertIn(f"<title>{html_lib.escape(guide['title'])}</title>", html)
            self.assertIn(f'<link rel="canonical" href="{SITE}{guide["path"]}"', html)
            self.assertIn(html_lib.escape(guide["h1"]), html)
            h1_at = html.find(f"<h1>{html_lib.escape(guide['h1'])}</h1>")
            answer_at = html.find('class="guide-answer"')
            self.assertGreater(h1_at, -1)
            self.assertGreater(answer_at, h1_at)
            self.assertIn(plain_text(guide["answer"]), html_lib.unescape(re.sub(r"<[^>]+>", "", html)))
            self.assertIn("/start?source=", html)
            self.assertIn('href="/start', html)
            self.assertGreaterEqual(html.count("<h2>"), 5)
            if guide.get("table"):
                self.assertIn('class="grid guide-table"', html)
                self.assertIn(html_lib.escape(guide["table"]["caption"]), html)
            for section in guide["sections"]:
                self.assertIn(f"<h2>{html_lib.escape(section['h2'])}</h2>", html)
            for faq in guide["faqs"]:
                self.assertIn(html_lib.escape(faq["q"]), html)
                self.assertIn(plain_text(faq["a"]), html_lib.unescape(re.sub(r"<[^>]+>", "", html)))
            for related in guide["related_markets"]:
                self.assertIn(related, html)
            self._assert_compliance(html)

            schemas = _json_ld(html)
            types = _schema_types(schemas)
            self.assertIn("Article", types)
            self.assertIn("FAQPage", types)
            self.assertIn("Person", types)
            self.assertIn("Organization", types)
            self.assertIn("FinancialService", types)
            self.assertIn("MortgageLender", types)
            self.assertIn("BreadcrumbList", types)
            article = next(item for item in schemas if item.get("@type") == "Article")
            self.assertEqual(article["headline"], guide["h1"])
            faq_schema = next(item for item in schemas if item.get("@type") == "FAQPage")
            schema_pairs = [
                (entity["name"], entity["acceptedAnswer"]["text"])
                for entity in faq_schema["mainEntity"]
            ]
            self.assertEqual(schema_pairs, [(faq["q"], plain_text(faq["a"])) for faq in guide["faqs"]])
            lender = next(
                item
                for item in schemas
                if isinstance(item.get("@type"), list) and "MortgageLender" in item["@type"]
                and "FinancialService" in item["@type"]
            )
            self.assertEqual(lender["address"]["streetAddress"], "110 Stewart Ave")
            self.assertEqual(lender["address"]["postalCode"], "11801")

        missing = self.client.get("/guides/not-a-guide")
        self.assertEqual(missing.status_code, 404)

    def test_markets_hub_and_regional_pages(self):
        hub = self.client.get("/markets")
        self.assertEqual(hub.status_code, 200)
        self.assertIn(html_lib.escape(MARKETS_HUB["h1"]), hub.text)
        for market in MARKETS.values():
            self.assertIn(market["path"], hub.text)
        for page in PAGES.values():
            self.assertIn(page["path"], hub.text)
        for service in SERVICE_HUBS.values():
            self.assertIn(service["path"], hub.text)
        self._assert_compliance(hub.text)

        for market in MARKETS.values():
            response = self.client.get(market["path"])
            self.assertEqual(response.status_code, 200, market["path"])
            html = response.text
            self.assertIn(f"<title>{html_lib.escape(market['title'])}</title>", html)
            self.assertIn(html_lib.escape(market["h1"]), html)
            self.assertIn('class="geo-glance"', html)
            self.assertIn("/start?source=", html)
            self.assertIn("Zalman Chayo", html)
            self.assertEqual(html.count('<details class="geo-faq">'), len(market["faqs"]))
            for faq in market["faqs"]:
                self.assertIn(html_lib.escape(faq["q"]), html)
                self.assertIn(plain_text(faq["a"]), html_lib.unescape(re.sub(r"<[^>]+>", "", html)))
            for related in market["related_guides"]:
                self.assertIn(related, html)
            self._assert_compliance(html)
            schemas = _json_ld(html)
            types = _schema_types(schemas)
            self.assertIn("FAQPage", types)
            self.assertIn("Person", types)
            self.assertIn("Organization", types)
            self.assertIn("BreadcrumbList", types)
            faq_schema = next(item for item in schemas if item.get("@type") == "FAQPage")
            schema_pairs = [
                (entity["name"], entity["acceptedAnswer"]["text"])
                for entity in faq_schema["mainEntity"]
            ]
            self.assertEqual(schema_pairs, [(faq["q"], plain_text(faq["a"])) for faq in market["faqs"]])

        missing = self.client.get("/markets/not-a-market")
        self.assertEqual(missing.status_code, 404)

    def test_brooklyn_pages_remain_available(self):
        for path in ["/brooklyn", *[hub["path"] for hub in SERVICE_HUBS.values()], *[page["path"] for page in PAGES.values()]]:
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200, path)
            self.assertIn('href="/guides"', response.text)
            self.assertIn('href="/markets"', response.text)

    def test_sitemap_llms_and_footer_discovery(self):
        sitemap = self.client.get("/sitemap.xml")
        self.assertEqual(sitemap.status_code, 200)
        for path in [*GUIDE_PATHS, *MARKET_PATHS]:
            self.assertIn(f"<loc>{SITE}{path}</loc>", sitemap.text)
        for path in sitemap_paths():
            loc = f"{SITE}{path if path != '/' else '/'}"
            self.assertIn(f"<loc>{loc}</loc>", sitemap.text)

        llms = self.client.get("/llms.txt")
        self.assertEqual(llms.status_code, 200)
        self.assertIn("## Guides", llms.text)
        self.assertIn("## Markets", llms.text)
        for path in [*GUIDE_PATHS, *MARKET_PATHS]:
            self.assertIn(f"]({SITE}{path})", llms.text)
        for phrase in BANNED:
            self.assertNotIn(phrase, llms.text.lower())

        start = self.client.get("/start")
        self.assertIn('href="/guides"', start.text)
        self.assertIn('href="/markets"', start.text)
        home = self.client.get("/")
        self.assertIn('href="/guides"', home.text)
        self.assertIn('href="/markets"', home.text)

    def test_new_pages_do_not_call_valuation_provider(self):
        before = getattr(server.provider, "value_calls", None)
        for path in [*NEW_HTML_PATHS, "/llms.txt", "/sitemap.xml"]:
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200, path)
            self.assertNotIn("RentCast", response.text)
        after = getattr(server.provider, "value_calls", None)
        if before is not None and after is not None:
            self.assertEqual(after, before)

    def test_guide_copy_covers_required_product_facts(self):
        heloc = self.client.get("/guides/self-employed-heloc-brooklyn-ny").text
        for phrase in ("$750,000", "automated", "virtual appraisal", "interest-only", "W-2"):
            self.assertIn(phrase, heloc)
        dscr = self.client.get("/guides/dscr-rental-property-loans-ny-nj-fl").text
        self.assertIn("debt-service coverage ratio", dscr.lower())
        self.assertIn("1–4 unit", dscr)
        bank = self.client.get("/guides/bank-statement-non-qm-mortgages-ny-nj-fl").text
        self.assertIn("12 or 24 months", bank)
        self.assertIn("expense factor", bank.lower())
        compare = self.client.get("/guides/heloc-vs-cash-out-refinance-brooklyn").text
        self.assertIn("Cash-out refinance", compare)
        self.assertIn("Revolving draws", compare)
        invest = self.client.get("/guides/investment-property-heloc-vacant-or-rented").text
        self.assertIn("vacant", invest.lower())
        self.assertIn("rented", invest.lower())
        self.assertTrue(re.search(r"self-employed HELOC", heloc, flags=re.IGNORECASE))

    def test_gsc_long_tail_queries_are_answered_on_existing_pages(self):
        nassau = self.client.get("/markets/nassau-county-long-island-ny")
        self.assertEqual(nassau.status_code, 200)
        nassau_html = nassau.text
        self.assertIn("How can I afford a $1 million house in Nassau County?", nassau_html)
        for phrase in (
            "loan-to-value",
            "jumbo",
            "conforming",
            "$1,224,750",
            "property taxes",
            "bridge",
            "bank-statement",
            "Non-QM",
        ):
            self.assertIn(phrase, nassau_html)

        queens = self.client.get("/markets/queens-ny")
        self.assertEqual(queens.status_code, 200)
        queens_html = queens.text
        for phrase in (
            "Flushing",
            "Astoria, Queens mortgage",
            "home loan in Flushing",
            "co-op",
            "self-employed",
            "investor",
        ):
            self.assertIn(phrase, queens_html)
        self.assertIn("What home loan, refinance, or HELOC options apply in Flushing, Queens?", queens_html)
        self.assertIn("How does an Astoria, Queens mortgage, refinance, or HELOC review work?", queens_html)

        markets = self.client.get("/markets")
        self.assertEqual(markets.status_code, 200)
        markets_html = markets.text
        self.assertIn("Flushing", markets_html)
        self.assertIn("Astoria, Queens mortgage", markets_html)
        self.assertIn("What home loan options can be reviewed in Flushing, Queens?", markets_html)
        self.assertIn("Does this markets hub cover Astoria, Queens mortgages?", markets_html)
        self.assertIn('<details class="geo-faq">', markets_html)

        invest = self.client.get("/guides/investment-property-heloc-vacant-or-rented")
        self.assertEqual(invest.status_code, 200)
        invest_html = invest.text
        for phrase in (
            "non-owner-occupied HELOC",
            "investment property in Florida",
            "investor HELOC in Florida",
            "$750,000",
            "virtual or automated appraisal",
            "1–4 unit",
            "vacant",
            "rented",
        ):
            self.assertIn(phrase, invest_html)
        self.assertIn("Zalman Chayo is licensed in New York, New Jersey, and Florida", invest_html)
        self.assertIn("Meadowbrook Financial Mortgage Bankers Corp.", invest_html)

        for path in (
            "/markets/nassau-county-long-island-ny",
            "/markets/queens-ny",
            "/markets",
            "/guides/investment-property-heloc-vacant-or-rented",
        ):
            html = self.client.get(path).text
            self.assertIn("HomeWorth", html)
            self.assertIn("Instrument+Serif", html)
            self.assertIn("Geist", html)
            self.assertNotIn("RentCast", html)
            self.assertNotIn("[&#x27;", html)
            for phrase in BANNED:
                self.assertNotIn(phrase, html.lower())
        css = self.client.get("/hw-static/homeworth.css")
        self.assertEqual(css.status_code, 200)
        self.assertIn("#055AC0", css.text)
        self.assertIn("#d8b579", css.text)
        self.assertIn("#2d3a50", css.text)
