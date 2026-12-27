"""Contextual in-body internal links across HomeWorth SEO pages."""
from __future__ import annotations

import os
import re
import tempfile
import unittest
from html.parser import HTMLParser

if not os.environ.get("DATA_DIR"):
    os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="homeworth-links-")
os.environ.pop("PROPERTY_DATA_API_KEY", None)
os.environ.pop("RENTCAST_API_KEY", None)
os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "0"
os.environ["HOMEWORTH_LO_ALERTS_DISABLED"] = "1"

from fastapi.testclient import TestClient  # noqa: E402

import server  # noqa: E402
from homeworth.geo import PAGES, SERVICE_HUBS, sitemap_paths  # noqa: E402
from homeworth.guides import GUIDES  # noqa: E402
from homeworth.markets import MARKETS  # noqa: E402
from homeworth.richtext import LinkBudget, a, plain_text  # noqa: E402

CORE_TARGETS = {
    "/brooklyn/heloc",
    "/brooklyn/dscr-loans",
    "/brooklyn/self-employed-mortgages",
    "/brooklyn/investment-property-heloc",
}
GUIDE_TARGETS = {guide["path"] for guide in GUIDES.values()}
NEIGHBORHOOD_TARGETS = {page["path"] for page in PAGES.values()}
MARKET_TARGETS = {market["path"] for market in MARKETS.values()}


class _InlineLinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links: list[tuple[str, str]] = []
        self._href = None
        self._text: list[str] = []
        self._capture = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = attrs.get("class", "")
        if tag == "a" and ("geo-inline-link" in classes or attrs.get("href", "").startswith("/")):
            if "geo-inline-link" in classes or self._in_discover(attrs):
                self._capture = True
                self._href = attrs.get("href")
                self._text = []

    def _in_discover(self, attrs) -> bool:
        return False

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


class InternalLinkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(server.app)

    def test_richtext_escapes_and_skips_self_and_repeats(self):
        budget = LinkBudget("/brooklyn/heloc")
        html = budget.render(
            [
                "See the ",
                a("Brooklyn HELOC", "/brooklyn/heloc"),
                " hub and <script>",
                a("DSCR loans", "/brooklyn/dscr-loans"),
                " plus another ",
                a("DSCR mention", "/brooklyn/dscr-loans"),
                ".",
            ]
        )
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)
        self.assertNotIn('href="/brooklyn/heloc"', html)
        self.assertEqual(html.count('href="/brooklyn/dscr-loans"'), 1)
        self.assertIn("DSCR mention", html)
        self.assertEqual(
            plain_text(["See ", a("DSCR loans", "/brooklyn/dscr-loans")]),
            "See DSCR loans",
        )

    def test_seo_pages_have_unique_in_body_links_and_no_self_links(self):
        for path in sitemap_paths():
            html = self.client.get(path).text
            links = _inline_links(html)
            if path == "/":
                self.assertGreaterEqual(len(links), 8, path)
            elif path in {"/brooklyn", "/guides", "/markets", "/start"}:
                self.assertGreaterEqual(len(links), 3, path)
            else:
                self.assertGreaterEqual(len(links), 2, path)
            hrefs = [href for href, _ in links]
            self.assertEqual(len(hrefs), len(set(hrefs)), f"duplicate in-body links on {path}: {hrefs}")
            self.assertNotIn(path, hrefs, f"{path} links to itself in body copy")
            for href, anchor in links:
                self.assertTrue(href.startswith("/"), href)
                self.assertTrue(anchor, f"empty anchor on {path} -> {href}")
                self.assertNotIn("<", anchor)

    def test_core_lending_pages_receive_contextual_in_body_links(self):
        inbound = {target: 0 for target in CORE_TARGETS | GUIDE_TARGETS}
        for path in sitemap_paths():
            html = self.client.get(path).text
            for href, _anchor in _inline_links(html):
                if href in inbound and href != path:
                    inbound[href] += 1
        for target, count in inbound.items():
            self.assertGreaterEqual(count, 2, f"{target} has only {count} in-body inbound links")

    def test_neighborhood_and_market_pages_link_up_and_across(self):
        for page in PAGES.values():
            html = self.client.get(page["path"]).text
            hrefs = {href for href, _ in _inline_links(html)}
            self.assertIn("/brooklyn", hrefs, page["path"])
            parent_paths = {SERVICE_HUBS[slug]["path"] for slug in page["service_hubs"]}
            self.assertTrue(hrefs & parent_paths, f"{page['path']} missing parent product hub link")
        for market in MARKETS.values():
            html = self.client.get(market["path"]).text
            hrefs = {href for href, _ in _inline_links(html)}
            self.assertTrue(hrefs & GUIDE_TARGETS, f"{market['path']} missing guide links")
            self.assertTrue(
                hrefs & (CORE_TARGETS | {"/brooklyn"}),
                f"{market['path']} missing core product or Brooklyn hub link",
            )

    def test_faq_schema_stays_plain_text(self):
        html = self.client.get("/brooklyn/heloc").text
        self.assertNotIn('acceptedAnswer": {"@type": "Answer", "text": "<a', html)
        self.assertIsNone(re.search(r'"text": "[^"]*<a ', html))
