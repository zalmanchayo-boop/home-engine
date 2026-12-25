"""Verified aggregate review proof for HomeWorth public pages.

Counts come from Experience.com's published review metrics for Zalman Chayo:
5.0 average, 66 verified reviews (63 Google + 3 Zillow). Individual review
quotes are not copied onto HomeWorth pages.
"""
from __future__ import annotations

import json

from .brand import BRAND
from .geo import PHONE_TEL, SITE, same_as_urls
from .pages import esc

# Live Experience.com aggregate as of 2026-12-25.
RATING_VALUE = "5.0"
REVIEW_COUNT = "66"
BEST_RATING = "5"
WORST_RATING = "1"
GOOGLE_REVIEW_COUNT = 63
ZILLOW_REVIEW_COUNT = 3

EXPERIENCE_REVIEWS_URL = "https://www.experience.com/reviews/zalman-12642501"
GOOGLE_REVIEWS_URL = "https://maps.app.goo.gl/QL457Dz3kj1V7xvJA?g_st=ic"
LENDER_ID = f"{SITE}/#lender"

COMPLIANCE_STREET = "110 Stewart Ave"
COMPLIANCE_CITY = "Hicksville"
COMPLIANCE_REGION = "NY"
COMPLIANCE_POSTAL = "11801"


def aggregate_rating() -> dict:
    return {
        "@type": "AggregateRating",
        "ratingValue": RATING_VALUE,
        "reviewCount": REVIEW_COUNT,
        "bestRating": BEST_RATING,
        "worstRating": WORST_RATING,
    }


def lender_entity(*, url: str, include_rating: bool = False) -> dict:
    advisor = BRAND["advisor"]
    lender = BRAND["lender"]
    entity = {
        "@context": "https://schema.org",
        "@type": ["LocalBusiness", "FinancialService", "MortgageLender"],
        "@id": LENDER_ID,
        "name": f"{advisor['name']} · {BRAND['product_name']}",
        "url": url,
        "telephone": PHONE_TEL,
        "image": f"{SITE}/",
        "priceRange": "Varies by eligibility",
        "address": {
            "@type": "PostalAddress",
            "streetAddress": COMPLIANCE_STREET,
            "addressLocality": COMPLIANCE_CITY,
            "addressRegion": COMPLIANCE_REGION,
            "postalCode": COMPLIANCE_POSTAL,
            "addressCountry": "US",
        },
        "founder": {
            "@type": "Person",
            "name": advisor["name"],
            "jobTitle": advisor["role"],
            "identifier": f"NMLS #{advisor['nmls']}",
        },
        "parentOrganization": {
            "@type": "MortgageLender",
            "name": lender["legal_name"],
            "identifier": f"NMLS #{lender['nmls']}",
        },
        "sameAs": same_as_urls(),
    }
    if include_rating:
        entity["aggregateRating"] = aggregate_rating()
    return entity


def homepage_json_ld() -> str:
    payload = lender_entity(url=f"{SITE}/", include_rating=True)
    dumped = json.dumps(payload, ensure_ascii=True, separators=(",", ":"))
    return f'<script type="application/ld+json">{dumped}</script>'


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
.hw-review-proof{background:#f9f7f1;color:#2d3a50;border:1px solid #e2ddd2;border-radius:18px;padding:14px 16px 12px;margin:14px 0 8px;font-family:"Geist",system-ui,-apple-system,sans-serif}
.hw-review-kicker{margin:0 0 6px;font-size:11px;letter-spacing:.14em;text-transform:uppercase;font-weight:700;color:#465660}
.hw-review-rating{margin:0 0 4px;font-family:"Instrument Serif",Georgia,serif;font-size:22px;line-height:1.15;color:#2d3a50}
.hw-review-rating b{font-weight:400}
.hw-review-star{color:#d8b579}
.hw-review-sources{margin:0 0 8px;font-size:13px;color:#465660}
.hw-review-links{display:flex;flex-wrap:wrap;gap:8px 14px;margin:0 0 8px}
.hw-review-links a{color:#055AC0;font-weight:700;font-size:14px;text-decoration:none}
.hw-review-links a:hover{text-decoration:underline}
.hw-review-advisor{margin:0;font-size:12px;line-height:1.45;color:#465660}
"""


def homepage_html(raw_html: str) -> str:
    fonts = BRAND["fonts"]["stylesheet"]
    head_inject = (
        f'<link rel="stylesheet" href="{esc(fonts)}">'
        f"<style>{HOMEPAGE_PROOF_CSS}</style>"
        f"{homepage_json_ld()}"
    )
    html = raw_html.replace("</head>", f"{head_inject}</head>", 1)
    html = html.replace("</header>", f"</header>\n{proof_strip_html(compact_home=True)}", 1)
    return html
