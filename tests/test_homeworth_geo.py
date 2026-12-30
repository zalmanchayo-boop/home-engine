"""Brooklyn hub, neighborhood landers, sitemap, and robots coverage."""
from __future__ import annotations

import html as html_lib
import json
import os
import re
import tempfile
import unittest
from html.parser import HTMLParser

if not os.environ.get("DATA_DIR"):
    os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="homeworth-geo-")
os.environ.pop("PROPERTY_DATA_API_KEY", None)
os.environ.pop("RENTCAST_API_KEY", None)
os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "0"
os.environ["HOMEWORTH_LO_ALERTS_DISABLED"] = "1"

from fastapi.testclient import TestClient  # noqa: E402

import server  # noqa: E402
from homeworth.geo import HUB, PAGES, SAME_AS, SERVICE_HUBS, SITE, sitemap_paths  # noqa: E402
from homeworth.richtext import plain_text  # noqa: E402

BANNED = (
    "stress-free",
    "stress free",
    "guaranteed",
    "deals that actually get done",
    "instant approval",
    "fast approval",
)
NEIGHBORHOOD_PATHS = [page["path"] for page in PAGES.values()]
SERVICE_PATHS = [hub["path"] for hub in SERVICE_HUBS.values()]
ALL_HTML_PATHS = ["/brooklyn", *SERVICE_PATHS, *NEIGHBORHOOD_PATHS]
VERIFIED_SAME_AS = [
    "https://www.experience.com/reviews/zalman-12642501",
    "https://maps.app.goo.gl/QL457Dz3kj1V7xvJA?g_st=ic",
    "https://maps.app.goo.gl/QL457Dz3kj1V7xvJA",
    "https://www.linkedin.com/in/zalman-chayo-a85519167",
    "https://x.com/Zalmanchayo",
    "https://www.facebook.com/zalmy.chayo",
    "https://www.instagram.com/zalmansmortgage/",
    "https://mfmbankers.com/loanofficers/zalman-chayo/",
    "https://www.nmlsconsumeraccess.org/EntityDetails.aspx/INDIVIDUAL/1775411",
    "https://www.google.com/maps?cid=17329620819162843282",
    "https://maps.apple.com/place?place-id=IAAC020BDEC05C0EE",
    "https://app.qwoted.com/sources/zalman-chayo",
    "https://www.biggerpockets.com/users/zalmanc1",
    "https://nextdoor.com/pages/zalmans-mortgage-home-loans-new-york-city-ny/",
]
X_SAME_AS = "https://x.com/Zalmanchayo"


def _assert_verified_same_as(test: unittest.TestCase, lender: dict) -> None:
    test.assertEqual(lender["sameAs"], VERIFIED_SAME_AS)
    test.assertEqual(lender["sameAs"], SAME_AS)
    for url in VERIFIED_SAME_AS:
        test.assertIn(url, lender["sameAs"])


def _html_without_verified_x_profile(html: str) -> str:
    return html.replace(X_SAME_AS, "")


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


def _visible_faq_pairs(html: str) -> list[tuple[str, str]]:
    pairs = []
    for match in re.finditer(
        r'<details class="geo-faq">\s*<summary>(.*?)</summary>\s*<p>(.*?)</p>\s*</details>',
        html,
        flags=re.S,
    ):
        question = html_lib.unescape(re.sub(r"<[^>]+>", "", match.group(1)))
        answer = html_lib.unescape(re.sub(r"<[^>]+>", "", match.group(2)))
        pairs.append((question, answer))
    return pairs


class BrooklynGeoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(server.app)

    def test_verified_same_as_urls_render_in_json_ld(self):
        paths = [
            "/brooklyn",
            next(iter(SERVICE_HUBS.values()))["path"],
            next(iter(PAGES.values()))["path"],
        ]
        for path in paths:
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200, path)
            schemas = _json_ld(response.text)
            lender = next(
                item
                for item in schemas
                if isinstance(item.get("@type"), list) and "MortgageLender" in item["@type"]
            )
            self.assertIn("FinancialService", lender["@type"])
            _assert_verified_same_as(self, lender)

    def test_hub_and_neighborhood_pages_are_server_rendered(self):
        hub = self.client.get("/brooklyn")
        self.assertEqual(hub.status_code, 200)
        self.assertIn(HUB["h1"], hub.text)
        self.assertIn('rel="canonical" href="https://myhomeequitynow.com/brooklyn"', hub.text)
        for page in PAGES.values():
            self.assertIn(page["path"], hub.text)
            self.assertIn(html_lib.escape(page["nav_label"]), hub.text)
        for service in SERVICE_HUBS.values():
            self.assertIn(service["path"], hub.text)
            self.assertIn(html_lib.escape(service["nav_label"]), hub.text)
        self.assertIn("Brooklyn loan-type hubs", hub.text)
        self.assertIn("Brooklyn neighborhood guides", hub.text)
        self.assertIn("Home equity lenders in Brooklyn, NY", hub.text)
        self.assertIn("Brooklyn apartment loans", hub.text)
        heloc = self.client.get("/brooklyn/heloc")
        self.assertEqual(heloc.status_code, 200)
        self.assertIn("<h2>Home equity lenders in Brooklyn, NY</h2>", heloc.text)
        self.assertIn("What do home equity lenders in Brooklyn, NY usually review first?", heloc.text)
        self.assertIn("/start?source=geo-brooklyn", hub.text)
        self.assertIn("tel:+19174999599", hub.text)
        self.assertIn("760 Montgomery St, Brooklyn, NY 11213", hub.text)
        hub_schemas = _json_ld(hub.text)
        hub_lender = next(
            item
            for item in hub_schemas
            if isinstance(item.get("@type"), list) and "MortgageLender" in item["@type"]
        )
        self.assertEqual(hub_lender["address"]["streetAddress"], "760 Montgomery St")
        self.assertEqual(hub_lender["address"]["addressLocality"], "Brooklyn")
        self.assertEqual(hub_lender["address"]["addressRegion"], "NY")
        self.assertEqual(hub_lender["address"]["postalCode"], "11213")
        self.assertEqual(hub_lender["address"]["addressCountry"], "US")
        _assert_verified_same_as(self, hub_lender)

        titles = {HUB["title"]}
        descriptions = {HUB["description"]}
        h1s = {HUB["h1"]}
        faq_questions: set[str] = set()

        for page in PAGES.values():
            response = self.client.get(page["path"])
            self.assertEqual(response.status_code, 200, page["path"])
            html = response.text
            self.assertIn(f"<title>{html_lib.escape(page['title'])}</title>", html)
            self.assertIn(
                f'<meta name="description" content="{html_lib.escape(page["description"])}"',
                html,
            )
            self.assertIn(f'<link rel="canonical" href="{SITE}{page["path"]}"', html)
            self.assertIn('property="og:title"', html)
            self.assertIn('property="og:url"', html)
            self.assertIn(html_lib.escape(page["h1"]), html)
            self.assertIn(html_lib.escape(page["how_heading"]), html)
            self.assertIn('class="geo-glance"', html)
            self.assertIn("Neighborhood &amp; ZIPs", html)
            self.assertIn(html_lib.escape(page["glance"]["place"]), html)
            self.assertIn(html_lib.escape(page["glance"]["angle"]), html)
            self.assertIn(html_lib.escape(page["glance"]["property"]), html)
            self.assertIn("Start with your home's value", html)
            self.assertEqual(html.count('<details class="geo-faq">'), len(page["faqs"]))
            self.assertNotIn('<details class="geo-faq" open', html)
            self.assertIn("Zalman Chayo | Mortgage Loan Originator | NMLS #1775411", html)
            self.assertIn("Meadowbrook Financial Mortgage Bankers Corp. | NMLS #177308", html)
            self.assertIn("Equal Housing Lender", html)
            self.assertIn("760 Montgomery St, Brooklyn, NY 11213", html)
            self.assertIn("Financing options and terms depend on borrower and property eligibility.", html)
            self.assertIn(f"/start?source={page['start_source']}", html)
            self.assertIn("tel:+19174999599", html)
            self.assertIn('href="/brooklyn"', html)
            for zip_code in {z for area in page["area_served"] for z in area["zips"]}:
                self.assertIn(zip_code, html)
            for related in page["related"]:
                self.assertIn(PAGES[related]["path"], html)
            self.assertGreaterEqual(len(page["faqs"]), 4)
            self.assertLessEqual(len(page["faqs"]), 5)
            for faq in page["faqs"]:
                self.assertIn(html_lib.escape(faq["q"]), html)
                self.assertIn(plain_text(faq["a"]), html_lib.unescape(re.sub(r"<[^>]+>", "", html)))
                self.assertNotIn(faq["q"], faq_questions)
                faq_questions.add(faq["q"])
            for phrase in BANNED:
                self.assertNotIn(phrase, html.lower())
            self.assertNotIn("Zalmanchayo", _html_without_verified_x_profile(html))
            titles.add(page["title"])
            descriptions.add(page["description"])
            h1s.add(page["h1"])

            schemas = _json_ld(html)
            types = []
            for schema in schemas:
                schema_type = schema.get("@type")
                if isinstance(schema_type, list):
                    types.extend(schema_type)
                else:
                    types.append(schema_type)
            self.assertIn("FinancialService", types)
            self.assertIn("MortgageLender", types)
            self.assertIn("FAQPage", types)
            self.assertIn("BreadcrumbList", types)
            faq_schema = next(item for item in schemas if item.get("@type") == "FAQPage")
            schema_pairs = [
                (entity["name"], entity["acceptedAnswer"]["text"])
                for entity in faq_schema["mainEntity"]
            ]
            self.assertEqual(schema_pairs, [(faq["q"], plain_text(faq["a"])) for faq in page["faqs"]])
            visible = _visible_faq_pairs(html)
            self.assertEqual(len(visible), len(page["faqs"]))
            lender = next(
                item
                for item in schemas
                if isinstance(item.get("@type"), list) and "MortgageLender" in item["@type"]
            )
            self.assertEqual(lender["telephone"], "+19174999599")
            self.assertEqual(lender["address"]["streetAddress"], "760 Montgomery St")
            self.assertEqual(lender["address"]["addressLocality"], "Brooklyn")
            self.assertEqual(lender["address"]["addressRegion"], "NY")
            self.assertEqual(lender["address"]["postalCode"], "11213")
            self.assertEqual(lender["address"]["addressCountry"], "US")
            _assert_verified_same_as(self, lender)
            crumbs = next(item for item in schemas if item.get("@type") == "BreadcrumbList")
            names = [entry["name"] for entry in crumbs["itemListElement"]]
            self.assertEqual(names[0], "Home")
            self.assertEqual(names[1], "Brooklyn")
            self.assertEqual(names[2], page["nav_label"])
            self.assertIn("Illustrative Local Scenarios", html)
            self.assertIn("illustrative examples, not quotes, approvals, or promised terms", html)
            self.assertGreaterEqual(len(page["illustrative_scenarios"]), 2)
            self.assertLessEqual(len(page["illustrative_scenarios"]), 3)
            for example in page["illustrative_scenarios"]:
                self.assertIn(html_lib.escape(example["title"]), html)
                self.assertIn("Illustrative example", plain_text(example["body"]))
            for hub_slug in page["service_hubs"]:
                self.assertIn(SERVICE_HUBS[hub_slug]["path"], html)

        self.assertEqual(len(titles), 7)
        self.assertEqual(len(descriptions), 7)
        self.assertEqual(len(h1s), 7)

    def test_pages_are_not_neighborhood_name_swaps(self):
        signatures = {
            "crown-heights-heloc": [
                "$750,000",
                "Montgomery Street",
                "Prospect Lefferts Gardens townhouse",
            ],
            "borough-park-self-employed-mortgage": [
                "write-offs",
                "Bank-statement and Non-QM versus a standard W-2 mortgage",
                "11219, 11204, or 11230",
            ],
            "park-slope-dscr-loans": [
                "garden unit",
                "debt-service coverage ratio",
                "11215 or 11217 brownstone",
            ],
            "williamsburg-investment-property-heloc": [
                "11249",
                "vacant investment",
                "11249 or 11211",
            ],
            "bed-stuy-brownstone-heloc": [
                "Stuyvesant Heights",
                "11216, 11221, or 11233",
                "fixed-rate home equity loan",
            ],
            "east-flatbush-home-equity": [
                "automated underwriting",
                "11203, 11226, or 11210",
                "closed-end second mortgage",
            ],
        }
        html_by_slug = {}
        for slug, page in PAGES.items():
            html = self.client.get(page["path"]).text
            html_by_slug[slug] = re.sub(
                r"<h2>Related Brooklyn guides</h2>.*?</section>",
                "",
                html,
                flags=re.S,
            )
        for slug, phrases in signatures.items():
            html = html_by_slug[slug]
            for phrase in phrases:
                self.assertIn(phrase, html, f"{slug} missing {phrase}")
            for other_slug, other_html in html_by_slug.items():
                if other_slug == slug:
                    continue
                for phrase in phrases:
                    self.assertNotIn(
                        phrase,
                        other_html,
                        f"{other_slug} reused signature phrase {phrase!r} from {slug}",
                    )

        intros = [plain_text(PAGES[slug]["intro"][0]) for slug in PAGES]
        self.assertEqual(len(set(intros)), 6)
        how_heads = [PAGES[slug]["how_heading"] for slug in PAGES]
        self.assertEqual(len(set(how_heads)), 6)

    def test_unknown_neighborhood_is_404(self):
        missing = self.client.get("/brooklyn/not-a-neighborhood")
        self.assertEqual(missing.status_code, 404)

    def test_service_hub_pages_are_server_rendered(self):
        titles = {HUB["title"], *[page["title"] for page in PAGES.values()]}
        descriptions = {HUB["description"], *[page["description"] for page in PAGES.values()]}
        h1s = {HUB["h1"], *[page["h1"] for page in PAGES.values()]}
        faq_questions: set[str] = set()
        for page in PAGES.values():
            faq_questions.update(faq["q"] for faq in page["faqs"])

        expected_cross_links = {
            "heloc": [
                "/brooklyn/crown-heights-heloc",
                "/brooklyn/bed-stuy-brownstone-heloc",
                "/brooklyn/williamsburg-investment-property-heloc",
                "/brooklyn/east-flatbush-home-equity",
            ],
            "dscr-loans": [
                "/brooklyn/park-slope-dscr-loans",
                "/brooklyn/williamsburg-investment-property-heloc",
                "/brooklyn/bed-stuy-brownstone-heloc",
                "/brooklyn/crown-heights-heloc",
            ],
            "self-employed-mortgages": [
                "/brooklyn/borough-park-self-employed-mortgage",
                "/brooklyn/crown-heights-heloc",
                "/brooklyn/east-flatbush-home-equity",
            ],
            "investment-property-heloc": [
                "/brooklyn/williamsburg-investment-property-heloc",
                "/brooklyn/park-slope-dscr-loans",
                "/brooklyn/bed-stuy-brownstone-heloc",
                "/brooklyn/crown-heights-heloc",
            ],
        }

        for hub in SERVICE_HUBS.values():
            response = self.client.get(hub["path"])
            self.assertEqual(response.status_code, 200, hub["path"])
            html = response.text
            self.assertIn("<!doctype html>", html.lower())
            self.assertIn(f"<title>{html_lib.escape(hub['title'])}</title>", html)
            self.assertIn(
                f'<meta name="description" content="{html_lib.escape(hub["description"])}"',
                html,
            )
            self.assertIn(f'<link rel="canonical" href="{SITE}{hub["path"]}"', html)
            self.assertIn(html_lib.escape(hub["h1"]), html)
            self.assertIn('class="geo-glance"', html)
            self.assertIn("Service area", html)
            self.assertIn("Start with your home's value", html)
            self.assertIn(f"/start?source={hub['start_source']}", html)
            self.assertEqual(html.count('<details class="geo-faq">'), len(hub["faqs"]))
            self.assertNotIn('<details class="geo-faq" open', html)
            self.assertIn("Zalman Chayo | Mortgage Loan Originator | NMLS #1775411", html)
            self.assertIn("Meadowbrook Financial Mortgage Bankers Corp. | NMLS #177308", html)
            self.assertIn("Equal Housing Lender", html)
            self.assertIn("760 Montgomery St, Brooklyn, NY 11213", html)
            self.assertIn('href="/brooklyn"', html)
            for path in expected_cross_links[hub["slug"]]:
                self.assertIn(path, html)
            for neighborhood in PAGES.values():
                self.assertIn(neighborhood["path"], html)
            self.assertGreaterEqual(len(hub["faqs"]), 4)
            self.assertLessEqual(len(hub["faqs"]), 6)
            for faq in hub["faqs"]:
                self.assertIn(html_lib.escape(faq["q"]), html)
                self.assertIn(plain_text(faq["a"]), html_lib.unescape(re.sub(r"<[^>]+>", "", html)))
                self.assertNotIn(faq["q"], faq_questions)
                faq_questions.add(faq["q"])
            for phrase in BANNED:
                self.assertNotIn(phrase, html.lower())
            titles.add(hub["title"])
            descriptions.add(hub["description"])
            h1s.add(hub["h1"])

            schemas = _json_ld(html)
            types = []
            for schema in schemas:
                schema_type = schema.get("@type")
                if isinstance(schema_type, list):
                    types.extend(schema_type)
                else:
                    types.append(schema_type)
            self.assertIn("FinancialService", types)
            self.assertIn("MortgageLender", types)
            self.assertIn("FAQPage", types)
            self.assertIn("BreadcrumbList", types)
            faq_schema = next(item for item in schemas if item.get("@type") == "FAQPage")
            schema_pairs = [
                (entity["name"], entity["acceptedAnswer"]["text"])
                for entity in faq_schema["mainEntity"]
            ]
            self.assertEqual(schema_pairs, [(faq["q"], plain_text(faq["a"])) for faq in hub["faqs"]])
            visible = _visible_faq_pairs(html)
            self.assertEqual(len(visible), len(hub["faqs"]))
            lender = next(
                item
                for item in schemas
                if isinstance(item.get("@type"), list) and "MortgageLender" in item["@type"]
            )
            self.assertEqual(lender["address"]["streetAddress"], "760 Montgomery St")
            self.assertEqual(lender["address"]["addressLocality"], "Brooklyn")
            self.assertEqual(lender["address"]["addressRegion"], "NY")
            self.assertEqual(lender["address"]["postalCode"], "11213")
            self.assertEqual(lender["address"]["addressCountry"], "US")
            _assert_verified_same_as(self, lender)
            crumbs = next(item for item in schemas if item.get("@type") == "BreadcrumbList")
            names = [entry["name"] for entry in crumbs["itemListElement"]]
            self.assertEqual(names, ["Home", "Brooklyn", hub["nav_label"]])

        self.assertEqual(len(titles), 11)
        self.assertEqual(len(descriptions), 11)
        self.assertEqual(len(h1s), 11)

    def test_llms_txt_summarizes_homeworth_and_links_geo_pages(self):
        response = self.client.get("/llms.txt")
        self.assertEqual(response.status_code, 200)
        content_type = response.headers["content-type"]
        self.assertIn("text/plain", content_type)
        self.assertIn("charset=utf-8", content_type.lower())
        text = response.text
        self.assertIn("HomeWorth", text)
        self.assertIn("myhomeequitynow.com", text)
        self.assertIn("Zalman Chayo", text)
        self.assertIn("Schneur Zalman Chayo", text)
        self.assertIn("NMLS #1775411", text)
        self.assertIn("Meadowbrook Financial Mortgage Bankers Corp.", text)
        self.assertIn("NMLS #177308", text)
        self.assertIn("Equal Housing Lender", text)
        self.assertIn("110 Stewart Ave, Hicksville, NY 11801", text)
        self.assertIn("(917) 499-9599", text)
        self.assertIn("HELOC", text)
        self.assertIn("DSCR", text)
        self.assertIn("bank-statement", text.lower())
        self.assertIn("cash-out", text.lower())
        self.assertIn("11213", text)
        self.assertIn("five boroughs", text)
        self.assertIn("New Jersey", text)
        self.assertIn("Connecticut", text)
        self.assertIn("Florida", text)
        self.assertIn(f"]({SITE}/start)", text)
        self.assertIn(f"]({SITE}/brooklyn)", text)
        for path in [*SERVICE_PATHS, *NEIGHBORHOOD_PATHS]:
            self.assertIn(f"]({SITE}{path})", text)
        for phrase in BANNED:
            self.assertNotIn(phrase, text.lower())
        self.assertNotIn("RentCast", text)

    def test_sitemap_and_robots(self):
        sitemap = self.client.get("/sitemap.xml")
        self.assertEqual(sitemap.status_code, 200)
        self.assertIn("application/xml", sitemap.headers["content-type"])
        for path in sitemap_paths():
            loc = f"{SITE}{path if path != '/' else '/'}"
            self.assertIn(f"<loc>{loc}</loc>", sitemap.text)
        robots = self.client.get("/robots.txt")
        self.assertEqual(robots.status_code, 200)
        self.assertIn("Sitemap: https://myhomeequitynow.com/sitemap.xml", robots.text)
        self.assertIn("Allow: /", robots.text)
        self.assertIn("Disallow: /admin", robots.text)
        self.assertIn("User-agent: GPTBot", robots.text)
        self.assertIn("https://myhomeequitynow.com/llms.txt", robots.text)

    def test_start_ignores_geo_source_query_and_footer_links_hub(self):
        start = self.client.get("/start?source=geo-crown-heights")
        self.assertEqual(start.status_code, 200)
        self.assertIn("See your home's value", start.text)
        self.assertIn('href="/brooklyn"', start.text)
        home = self.client.get("/")
        self.assertEqual(home.status_code, 200)
        self.assertIn('href="/brooklyn"', home.text)
        hub = self.client.get("/digest-demo")
        self.assertIn('href="/brooklyn"', hub.text)

    def test_geo_pages_do_not_call_valuation_provider(self):
        before = getattr(server.provider, "value_calls", None)
        for path in [*ALL_HTML_PATHS, "/llms.txt", "/sitemap.xml", "/robots.txt"]:
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200)
        after = getattr(server.provider, "value_calls", None)
        if before is not None and after is not None:
            self.assertEqual(after, before)
