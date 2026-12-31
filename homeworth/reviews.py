"""Verified aggregate review proof for HomeWorth public pages.

Counts come from Experience.com's published review metrics for Zalman Chayo:
5.0 average, 66 verified reviews (63 Google + 3 Zillow). Individual review
quotes are not copied onto HomeWorth pages.
"""
from __future__ import annotations

from .brand import BRAND
from .geo import SITE
from .pages import esc
from .schema import describedby_link, entity_graph_html

# Live Experience.com aggregate as of 2026-12-25.
RATING_VALUE = "5.0"
REVIEW_COUNT = "66"
BEST_RATING = "5"
WORST_RATING = "1"
GOOGLE_REVIEW_COUNT = 63
ZILLOW_REVIEW_COUNT = 3

EXPERIENCE_REVIEWS_URL = "https://www.experience.com/reviews/zalman-12642501"
GOOGLE_REVIEWS_URL = "https://maps.app.goo.gl/QL457Dz3kj1V7xvJA?g_st=ic"


def aggregate_rating() -> dict:
    return {
        "@type": "AggregateRating",
        "ratingValue": RATING_VALUE,
        "reviewCount": REVIEW_COUNT,
        "bestRating": BEST_RATING,
        "worstRating": WORST_RATING,
    }


def lender_entity(*, url: str, include_rating: bool = False) -> dict:
    from .schema import lender_schema

    return lender_schema(
        url=url,
        include_rating=include_rating,
        include_local_business=True,
        aggregate_rating=aggregate_rating() if include_rating else None,
        service_type="Homeowner equity dashboard and mortgage guidance",
    )


def homepage_json_ld() -> str:
    return entity_graph_html(
        url=f"{SITE}/",
        include_rating=True,
        include_local_business=True,
        aggregate_rating=aggregate_rating(),
        service_type="Homeowner equity dashboard and mortgage guidance",
    )


def proof_strip_html(*, compact_home: bool = False) -> str:
    advisor = BRAND["advisor"]
    lender = BRAND["lender"]
    extra_class = " hw-review-proof-home" if compact_home else ""
    return f"""<aside class="hw-review-proof{extra_class}" data-region="reviews" aria-label="Verified client reviews">
  <p class="hw-review-kicker">{esc(BRAND["product_name"])}</p>
  <p class="hw-review-rating"><b>{esc(RATING_VALUE)} <span class="hw-review-star">★</span> from {esc(REVIEW_COUNT)} verified client reviews</b></p>
  <p class="hw-review-sources">{GOOGLE_REVIEW_COUNT} Google + {ZILLOW_REVIEW_COUNT} Zillow, aggregated on Experience.com</p>
  <p class="hw-review-links">
    <a href="{esc(GOOGLE_REVIEWS_URL)}" target="_blank" rel="noopener noreferrer">Read verified reviews on Google</a>
    <a href="{esc(EXPERIENCE_REVIEWS_URL)}" target="_blank" rel="noopener noreferrer">Read verified reviews on Experience.com</a>
  </p>
  <p class="hw-review-advisor">{esc(advisor["name"])}, NMLS #{esc(advisor["nmls"])} | {esc(lender["legal_name"])} NMLS #{esc(lender["nmls"])} | {esc(lender["equal_housing"])}</p>
</aside>"""


HOMEPAGE_PROOF_CSS = """
.hw-review-proof{background:#111417;color:#efe3cc;border:1px solid #1f252b;border-radius:18px;padding:14px 16px 12px;margin:18px 0 8px;font-family:"Inter Tight",Inter,system-ui,sans-serif}
.hw-review-kicker{margin:0 0 6px;font-size:11px;letter-spacing:.14em;text-transform:uppercase;font-weight:700;color:#8b98a5}
.hw-review-rating{margin:0 0 4px;font-family:"Instrument Serif",Georgia,serif;font-size:22px;line-height:1.15;color:#efe3cc}
.hw-review-rating b{font-weight:400}
.hw-review-star{color:#d8b579}
.hw-review-sources{margin:0 0 8px;font-size:13px;color:#8b98a5}
.hw-review-links{display:flex;flex-wrap:wrap;gap:8px 14px;margin:0 0 8px}
.hw-review-links a{color:#d4b483;font-weight:700;font-size:14px;text-decoration:none}
.hw-review-links a:hover{text-decoration:underline}
.hw-review-advisor{margin:0;font-size:12px;line-height:1.45;color:#8b98a5}
.hw-home-discover{background:#111417;color:#efe3cc;border:1px solid #1f252b;border-radius:18px;padding:14px 16px;margin:12px 0 8px;font-family:"Inter Tight",Inter,system-ui,sans-serif}
.hw-home-discover p{margin:0;font-size:14px;line-height:1.5;color:#c9c2b4}
.hw-home-discover a{color:#d4b483;font-weight:600;text-decoration:underline;text-underline-offset:2px}
"""


def homepage_html(raw_html: str) -> str:
    fonts = BRAND["fonts"]["stylesheet"]
    head_inject = (
        f'<link rel="stylesheet" href="{esc(fonts)}">'
        f"{describedby_link()}"
        f"<style>{HOMEPAGE_PROOF_CSS}</style>"
        f"{homepage_json_ld()}"
    )
    html = raw_html.replace("</head>", f"{head_inject}</head>", 1)
    html = html.replace(
        "<footer>",
        f"{proof_strip_html(compact_home=True)}\n{homepage_discover_html()}\n<footer>",
        1,
    )
    if "/hw-static/visitor.js" not in html:
        html = html.replace("</body>", '<script src="/hw-static/visitor.js" defer></script>\n</body>', 1)
    return html


def homepage_discover_html() -> str:
    return """<aside class="hw-home-discover" data-region="discover">
  <p>If you already know the loan question, start with a <a class="geo-inline-link" href="/brooklyn/heloc">Brooklyn HELOC</a>,
  <a class="geo-inline-link" href="/brooklyn/dscr-loans">Brooklyn DSCR loans</a>,
  <a class="geo-inline-link" href="/brooklyn/self-employed-mortgages">self-employed mortgages</a>,
  or an <a class="geo-inline-link" href="/brooklyn/investment-property-heloc">investment-property HELOC</a>.
  Neighborhood notes sit on the <a class="geo-inline-link" href="/brooklyn">Brooklyn</a> hub.
  Longer explainers, including a <a class="geo-inline-link" href="/guides/self-employed-heloc-brooklyn-ny">self-employed HELOC in Brooklyn</a>
  and <a class="geo-inline-link" href="/guides/heloc-vs-cash-out-refinance-brooklyn">HELOC vs. cash-out refinance</a>,
  are in the <a class="geo-inline-link" href="/guides">guides</a>.
  Regional pages are collected under <a class="geo-inline-link" href="/markets">markets</a>.</p>
</aside>"""
