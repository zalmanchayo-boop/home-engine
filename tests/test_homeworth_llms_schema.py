"""llms.txt, AI crawler robots rules, and connected JSON-LD entity graph."""
from __future__ import annotations

import html as html_lib
import json
import os
import tempfile
import unittest
from html.parser import HTMLParser

if not os.environ.get("DATA_DIR"):
    os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="homeworth-llms-")
os.environ.pop("PROPERTY_DATA_API_KEY", None)
os.environ.pop("RENTCAST_API_KEY", None)
os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "0"
os.environ["HOMEWORTH_LO_ALERTS_DISABLED"] = "1"

from fastapi.testclient import TestClient  # noqa: E402

import server  # noqa: E402
from homeworth.geo import PAGES, SAME_AS, SERVICE_HUBS, SITE  # noqa: E402
from homeworth.guides import GUIDES  # noqa: E402
from homeworth.markets import MARKETS  # noqa: E402
from homeworth.schema import LENDER_ID, ORG_ID, PERSON_ID, WEBSITE_ID  # noqa: E402

BANNED = (
    "stress-free",
    "stress free",
    "guaranteed",
    "deals that actually get done",
    "instant approval",
    "fast approval",
)
PUBLIC_ENTITY_PATHS = [
    "/",
    "/start",
    "/guides",
    "/markets",
    "/brooklyn",
    next(iter(GUIDES.values()))["path"],
    next(iter(MARKETS.values()))["path"],
    next(iter(SERVICE_HUBS.values()))["path"],
    next(iter(PAGES.values()))["path"],
]
FAQ_PATHS = [
    "/markets",
    *[guide["path"] for guide in GUIDES.values()],
    *[market["path"] for market in MARKETS.values()],
    *[hub["path"] for hub in SERVICE_HUBS.values()],
    *[page["path"] for page in PAGES.values()],
]
HUBS_WITHOUT_FAQ = ["/", "/start", "/guides", "/brooklyn"]
NEW_SAME_AS = [
    "https://maps.app.goo.gl/QL457Dz3kj1V7xvJA",
    "https://app.qwoted.com/sources/zalman-chayo",
    "https://www.biggerpockets.com/users/zalmanc1",
    "https://nextdoor.com/pages/zalmans-mortgage-home-loans-new-york-city-ny/",
    "https://www.experience.com/reviews/zalman-12642501",
    "https://mfmbankers.com/loanofficers/zalman-chayo/",
    "https://x.com/Zalmanchayo",
    "https://www.instagram.com/zalmansmortgage/",
]
PRESERVED_SAME_AS = [
    "https://www.linkedin.com/in/zalman-chayo-a85519167",
    "https://www.facebook.com/zalmy.chayo",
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


def _json_ld_blocks(html: str) -> list[str]:
    parser = _JsonLdParser()
    parser.feed(html)
    return parser.blocks


def _json_ld(html: str) -> list[dict]:
    return [json.loads(block) for block in _json_ld_blocks(html)]


def _by_id(schemas: list[dict], entity_id: str) -> dict:
    for item in schemas:
        if item.get("@id") == entity_id:
            return item
    raise AssertionError(f"missing entity {entity_id}")


def _types(schema: dict) -> list[str]:
    schema_type = schema.get("@type")
    if isinstance(schema_type, list):
        return schema_type
    return [schema_type] if schema_type else []


class LlmsAndEntitySchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(server.app)

    def test_llms_txt_identifies_homeworth_and_advisor(self):
        response = self.client.get("/llms.txt")
        self.assertEqual(response.status_code, 200)
        content_type = response.headers["content-type"]
        self.assertIn("text/plain", content_type)
        self.assertIn("charset=utf-8", content_type.lower())
        text = response.text
        self.assertTrue(text.startswith("# HomeWorth"))
        self.assertIn("homeowner equity dashboard", text.lower())
        self.assertIn("mortgage/home-equity guidance tool", text)
        self.assertIn("Zalman Chayo (Schneur Zalman Chayo)", text)
        self.assertIn("Licensed Mortgage Loan Originator", text)
        self.assertIn("NMLS #1775411", text)
        self.assertIn("Active in NY, NJ, and FL", text)
        self.assertIn("Meadowbrook Financial Mortgage Bankers Corp.", text)
        self.assertIn("NMLS #177308", text)
        self.assertIn("110 Stewart Ave, Hicksville, NY 11801", text)
        self.assertIn("(917) 499-9599", text)
        self.assertIn("Equal Housing Lender", text)
        self.assertIn("$750,000", text)
        self.assertIn("automated", text.lower())
        self.assertIn("virtual appraisal", text.lower())
        self.assertIn("self-employed", text.lower())
        self.assertIn("investment-property", text.lower())
        self.assertIn("DSCR", text)
        self.assertIn("Bank statement", text)
        self.assertIn("Non-QM", text)
        self.assertIn("Cash-out refinancing", text)
        self.assertIn("Brooklyn, NYC, NY, NJ, and FL", text)
        for path in ("/start", "/guides", "/markets"):
            self.assertIn(f"]({SITE}{path})", text)
        for guide in GUIDES.values():
            self.assertIn(f"]({SITE}{guide['path']})", text)
        for market in MARKETS.values():
            self.assertIn(f"]({SITE}{market['path']})", text)
        for url in [*NEW_SAME_AS, *PRESERVED_SAME_AS]:
            self.assertIn(url, text)
        for phrase in BANNED:
            self.assertNotIn(phrase, text.lower())
        self.assertNotIn("RentCast", text)
        self.assertNotIn("/admin", text)

    def test_robots_allows_ai_crawlers_and_hides_private_routes(self):
        robots = self.client.get("/robots.txt")
        self.assertEqual(robots.status_code, 200)
        text = robots.text
        self.assertIn("User-agent: *", text)
        self.assertIn("Allow: /", text)
        self.assertIn("Sitemap: https://myhomeequitynow.com/sitemap.xml", text)
        self.assertIn(f"{SITE}/llms.txt", text)
        for agent in ("GPTBot", "ChatGPT-User", "Google-Extended", "ClaudeBot", "PerplexityBot"):
            self.assertIn(f"User-agent: {agent}", text)
        for rule in ("Disallow: /admin", "Disallow: /api/", "Disallow: /d/", "Disallow: /claim/"):
            self.assertIn(rule, text)
        self.assertNotIn("Disallow: /start", text)
        self.assertNotIn("Disallow: /guides", text)
        self.assertNotIn("Disallow: /llms.txt", text)

    def test_public_pages_share_one_entity_graph(self):
        for path in PUBLIC_ENTITY_PATHS:
            html = self.client.get(path).text
            blocks = _json_ld_blocks(html)
            self.assertTrue(blocks, path)
            schemas = [json.loads(block) for block in blocks]
            website = _by_id(schemas, WEBSITE_ID)
            person = _by_id(schemas, PERSON_ID)
            org = _by_id(schemas, ORG_ID)
            lender = _by_id(schemas, LENDER_ID)
            self.assertEqual(website["@type"], "WebSite")
            self.assertEqual(website["name"], "HomeWorth")
            self.assertEqual(website["publisher"]["@id"], LENDER_ID)
            self.assertEqual(person["@type"], "Person")
            self.assertEqual(person["name"], "Zalman Chayo")
            self.assertEqual(person["alternateName"], "Schneur Zalman Chayo")
            self.assertEqual(person["identifier"], "NMLS #1775411")
            self.assertEqual(person["worksFor"]["@id"], ORG_ID)
            self.assertEqual(org["name"], "Meadowbrook Financial Mortgage Bankers Corp.")
            self.assertIn("Organization", _types(org))
            self.assertIn("LocalBusiness", _types(lender))
            self.assertIn("FinancialService", _types(lender))
            self.assertEqual(lender["alternateName"], "HomeWorth")
            self.assertEqual(lender["founder"]["@id"], PERSON_ID)
            self.assertEqual(lender["parentOrganization"]["@id"], ORG_ID)
            self.assertEqual(lender["isPartOf"]["@id"], WEBSITE_ID)
            self.assertEqual(person["sameAs"], SAME_AS)
            self.assertEqual(lender["sameAs"], SAME_AS)
            for url in [*NEW_SAME_AS, *PRESERVED_SAME_AS]:
                self.assertIn(url, person["sameAs"])
            self.assertIn('rel="describedby"', html)
            self.assertIn(f"{SITE}/llms.txt", html)
            self.assertNotIn("RentCast", html)

    def test_faq_schema_matches_visible_faqs_only(self):
        for path in FAQ_PATHS:
            html = self.client.get(path).text
            schemas = _json_ld(html)
            faq_schema = next(item for item in schemas if item.get("@type") == "FAQPage")
            visible = html.count('<details class="geo-faq">')
            self.assertGreater(visible, 0, path)
            self.assertEqual(len(faq_schema["mainEntity"]), visible, path)
            visible_html = html_lib.unescape(html)
            for entity in faq_schema["mainEntity"]:
                self.assertIn(entity["name"], visible_html)
                self.assertIn(entity["acceptedAnswer"]["text"], visible_html)
        for path in HUBS_WITHOUT_FAQ:
            html = self.client.get(path).text
            schemas = _json_ld(html)
            self.assertFalse(any(item.get("@type") == "FAQPage" for item in schemas), path)
            self.assertNotIn('<details class="geo-faq">', html)

    def test_schema_pages_do_not_call_valuation_provider(self):
        before = getattr(server.provider, "value_calls", None)
        for path in [*PUBLIC_ENTITY_PATHS, "/llms.txt", "/robots.txt", "/sitemap.xml"]:
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200, path)
        after = getattr(server.provider, "value_calls", None)
        if before is not None and after is not None:
            self.assertEqual(after, before)
