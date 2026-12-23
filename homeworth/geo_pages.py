"""Server-rendered Brooklyn hub and neighborhood landing pages."""
from __future__ import annotations

import json

from .brand import BRAND
from .geo import (
    HUB,
    OFFICE_CITY,
    OFFICE_POSTAL,
    OFFICE_REGION,
    OFFICE_STREET,
    PAGES,
    PHONE_DISPLAY,
    PHONE_TEL,
    SITE,
    page_by_slug,
    sitemap_paths,
)
from .pages import _equal_housing, _mark, esc


def _json_ld(payload: dict | list) -> str:
    dumped = json.dumps(payload, ensure_ascii=True, separators=(",", ":"))
    return f'<script type="application/ld+json">{dumped}</script>'


def _area_served(areas: list[dict]) -> list[dict]:
    served = []
    for area in areas:
        served.append(
            {
                "@type": "Place",
                "name": f"{area['name']}, Brooklyn, NY",
                "address": {
                    "@type": "PostalAddress",
                    "addressLocality": area["name"],
                    "addressRegion": "NY",
                    "postalCode": area["zips"][0],
                    "addressCountry": "US",
                },
            }
        )
        for zip_code in area["zips"]:
            served.append(
                {
                    "@type": "PostalAddress",
                    "addressLocality": "Brooklyn",
                    "addressRegion": "NY",
                    "postalCode": zip_code,
                    "addressCountry": "US",
                }
            )
    return served


def _lender_schema(*, url: str, area_served: list, service_type: str) -> dict:
    advisor = BRAND["advisor"]
    lender = BRAND["lender"]
    return {
        "@context": "https://schema.org",
        "@type": ["FinancialService", "MortgageLender"],
        "name": f"{advisor['name']} · {BRAND['product_name']}",
        "url": url,
        "telephone": PHONE_TEL,
        "image": f"{SITE}/",
        "priceRange": "Varies by eligibility",
        "address": {
            "@type": "PostalAddress",
            "streetAddress": OFFICE_STREET,
            "addressLocality": OFFICE_CITY,
            "addressRegion": OFFICE_REGION,
            "postalCode": OFFICE_POSTAL,
            "addressCountry": "US",
        },
        "areaServed": area_served,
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
        "knowsAbout": service_type,
        "slogan": "Financing options and terms depend on borrower and property eligibility.",
    }


def _faq_schema(faqs: list[dict]) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": item["q"],
                "acceptedAnswer": {"@type": "Answer", "text": item["a"]},
            }
            for item in faqs
        ],
    }


def _breadcrumb_schema(crumbs: list[tuple[str, str]]) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": index,
                "name": name,
                "item": href,
            }
            for index, (name, href) in enumerate(crumbs, start=1)
        ],
    }


def _seo_document(
    *,
    title: str,
    description: str,
    canonical: str,
    body: str,
    json_ld: list[dict],
) -> str:
    fonts = BRAND["fonts"]
    extra = "\n".join(_json_ld(item) for item in json_ld)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{esc(description)}">
<title>{esc(title)}</title>
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(BRAND["product_name"])}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{esc(canonical)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{esc(fonts["stylesheet"])}">
<link rel="stylesheet" href="/hw-static/homeworth.css">
{extra}
</head>
<body>
{body}
</body>
</html>"""


def _geo_header(*, eyebrow: str, start_href: str = "/start") -> str:
    return f"""<header class="top geo-top" data-region="brand">
  <a class="brand" href="/brooklyn">
    {_mark()}
    <span><b>{esc(BRAND["product_name"])}</b><small>{esc(BRAND["tagline"])}</small></span>
  </a>
  <nav>
    <span class="pill on-dark">{esc(eyebrow)}</span>
    <a href="/brooklyn">Brooklyn</a>
    <a href="{esc(start_href)}">See your home's value</a>
  </nav>
  <span data-region-end="brand"></span>
</header>"""


def _compliance_block() -> str:
    advisor = BRAND["advisor"]
    lender = BRAND["lender"]
    return f"""<section class="module geo-compliance" data-region="compliance">
  <p>{esc(advisor["name"])} | {esc(advisor["role"])} | NMLS #{esc(advisor["nmls"])}</p>
  <p>{esc(lender["legal_name"])} | NMLS #{esc(lender["nmls"])}</p>
  <p class="ehl">{_equal_housing()} {esc(lender["equal_housing"])}</p>
  <p>Financing options and terms depend on borrower and property eligibility.</p>
  <p>{esc(BRAND["compliance"]["body"])}</p>
  <p>{esc(OFFICE_STREET)}, {esc(OFFICE_CITY)}, {esc(OFFICE_REGION)} {esc(OFFICE_POSTAL)}</p>
  <p><a class="nowrap" href="tel:{esc(PHONE_TEL)}">{esc(PHONE_DISPLAY)}</a></p>
  <span data-region-end="compliance"></span>
</section>"""


def _cta_band(*, start_href: str, heading: str, copy: str) -> str:
    return f"""<section class="module geo-cta">
  <p class="eyebrow">Next step</p>
  <h2>{esc(heading)}</h2>
  <p>{esc(copy)}</p>
  <div class="geo-cta-actions">
    <a class="btn" href="{esc(start_href)}">Start with your home's value</a>
    <a class="btn secondary" href="tel:{esc(PHONE_TEL)}">Call {esc(PHONE_DISPLAY)}</a>
  </div>
</section>"""


def _faq_html(faqs: list[dict]) -> str:
    items = []
    for item in faqs:
        items.append(
            f"""<details class="geo-faq">
  <summary>{esc(item["q"])}</summary>
  <p>{esc(item["a"])}</p>
</details>"""
        )
    return "\n".join(items)


def _glance_html(page: dict) -> str:
    glance = page["glance"]
    items = (
        ("Neighborhood & ZIPs", glance["place"]),
        ("Primary loan angle", glance["angle"]),
        ("Property types", glance["property"]),
    )
    cells = "".join(
        f'<div><span class="eyebrow">{esc(label)}</span><b>{esc(value)}</b></div>'
        for label, value in items
    )
    return f'<section class="geo-glance" aria-label="At a glance">{cells}</section>'


def _hero_ctas(start_href: str) -> str:
    return f"""<div class="geo-cta-actions geo-hero-ctas">
    <a class="btn" href="{esc(start_href)}">Start with your home's value</a>
    <a class="btn secondary" href="tel:{esc(PHONE_TEL)}">Call {esc(PHONE_DISPLAY)}</a>
  </div>"""


def _related_html(slugs: list[str]) -> str:
    links = []
    for slug in slugs:
        page = PAGES[slug]
        links.append(
            f'<a class="geo-related-card" href="{esc(page["path"])}"><b>{esc(page["nav_label"])}</b><span>{esc(page["hub_blurb"])}</span></a>'
        )
    links.append(
        '<a class="geo-related-card" href="/brooklyn"><b>All Brooklyn neighborhoods</b><span>Return to the Brooklyn hub for every local guide.</span></a>'
    )
    return '<div class="geo-related">' + "".join(links) + "</div>"


def page_brooklyn_hub() -> str:
    cards = []
    for page in PAGES.values():
        cards.append(
            f"""<article class="card geo-hub-card">
  <span class="pill">{esc(page["eyebrow"])}</span>
  <h2>{esc(page["nav_label"])}</h2>
  <p>{esc(page["hub_blurb"])}</p>
  <p class="fine">{esc(page["kicker"])}</p>
  <div class="actions">
    <a class="btn" href="{esc(page["path"])}">Read the {esc(page["nav_label"])} guide</a>
  </div>
</article>"""
        )
    crumbs = [("Home", f"{SITE}/"), ("Brooklyn", f"{SITE}/brooklyn")]
    body = f"""{_geo_header(eyebrow="Brooklyn", start_href="/start?source=geo-brooklyn")}
<main class="wrap geo-wrap">
  <nav class="geo-crumbs" aria-label="Breadcrumb">
    <a href="/">Home</a> <span>/</span> <span>Brooklyn</span>
  </nav>
  <p class="eyebrow">{esc(HUB["eyebrow"])}</p>
  <h1>{esc(HUB["h1"])}</h1>
  <p class="lede geo-lede">{esc(HUB["intro"])}</p>
  <p>{esc(HUB["office_note"])}</p>
  <div class="geo-cta-actions">
    <a class="btn" href="/start?source=geo-brooklyn">Start with your home's value</a>
    <a class="btn secondary" href="tel:{esc(PHONE_TEL)}">Call {esc(PHONE_DISPLAY)}</a>
  </div>
  <section class="geo-hub-grid">
    {''.join(cards)}
  </section>
  {_cta_band(start_href="/start?source=geo-brooklyn", heading="See an estimate for your Brooklyn home", copy="HomeWorth starts with the address and the current loan. Neighborhood guides stay here when you want the local product angle first.")}
  {_compliance_block()}
</main>"""
    json_ld = [
        _lender_schema(
            url=f"{SITE}/brooklyn",
            area_served=[
                {
                    "@type": "City",
                    "name": "Brooklyn",
                    "containedInPlace": {"@type": "AdministrativeArea", "name": "New York"},
                }
            ],
            service_type="Mortgage and home equity guidance for Brooklyn neighborhoods",
        ),
        _breadcrumb_schema(crumbs),
    ]
    return _seo_document(
        title=HUB["title"],
        description=HUB["description"],
        canonical=f"{SITE}/brooklyn",
        body=body,
        json_ld=json_ld,
    )


def page_geo_neighborhood(slug: str) -> str | None:
    page = page_by_slug(slug)
    if page is None:
        return None
    lead = esc(page["hero_lead"])
    more_intro = "".join(f"<p>{esc(paragraph)}</p>" for paragraph in page["intro"])
    scenarios = "".join(
        f"""<article class="geo-scan-card">
  <h3>{esc(item["title"])}</h3>
  <p>{esc(item["body"])}</p>
</article>"""
        for item in page["scenarios"]
    )
    steps = "".join(
        f"""<li class="geo-scan-card">
  <span class="geo-step-num">{index}</span>
  <b>{esc(item["title"])}</b>
  <p>{esc(item["body"])}</p>
</li>"""
        for index, item in enumerate(page["how_steps"], start=1)
    )
    start_href = f"/start?source={page['start_source']}"
    crumbs = [
        ("Home", f"{SITE}/"),
        ("Brooklyn", f"{SITE}/brooklyn"),
        (page["nav_label"], f"{SITE}{page['path']}"),
    ]
    body = f"""{_geo_header(eyebrow=page["nav_label"], start_href=start_href)}
<main class="wrap geo-wrap">
  <nav class="geo-crumbs" aria-label="Breadcrumb">
    <a href="/">Home</a> <span>/</span> <a href="/brooklyn">Brooklyn</a> <span>/</span> <span>{esc(page["nav_label"])}</span>
  </nav>
  <section class="geo-hero">
    <p class="eyebrow">{esc(page["eyebrow"])}</p>
    <h1>{esc(page["h1"])}</h1>
    <p class="goldchip">{esc(page["kicker"])}</p>
    <p class="geo-lead">{lead}</p>
    {_glance_html(page)}
    {_hero_ctas(start_href)}
  </section>
  <div class="geo-intro">{more_intro}</div>
  {_cta_band(start_href=start_href, heading=f"Talk through this {page['nav_label']} scenario", copy=page["cta_copy"])}
  <section class="geo-section">
    <h2>{esc(page["scenarios_heading"])}</h2>
    <div class="geo-scan-grid">{scenarios}</div>
  </section>
  <section class="geo-section">
    <h2>{esc(page["how_heading"])}</h2>
    <p class="geo-section-lead">{esc(page["how_intro"])}</p>
    <ol class="geo-steps">{steps}</ol>
  </section>
  <section class="module geo-compare">
    <h2>{esc(page["compare_heading"])}</h2>
    <p>{esc(page["compare_body"])}</p>
  </section>
  <section class="geo-section">
    <h2>Questions {esc(page["nav_label"])} owners ask</h2>
    <div class="geo-faq-list">{_faq_html(page["faqs"])}</div>
  </section>
  <section>
    <h2>Related Brooklyn guides</h2>
    {_related_html(page["related"])}
  </section>
  {_cta_band(start_href=start_href, heading=f"Continue from the {page['nav_label']} guide", copy=page["cta_copy"])}
  {_compliance_block()}
</main>"""
    canonical = f"{SITE}{page['path']}"
    json_ld = [
        _lender_schema(
            url=canonical,
            area_served=_area_served(page["area_served"]),
            service_type=page["service_type"],
        ),
        _faq_schema(page["faqs"]),
        _breadcrumb_schema(crumbs),
    ]
    return _seo_document(
        title=page["title"],
        description=page["description"],
        canonical=canonical,
        body=body,
        json_ld=json_ld,
    )


def sitemap_xml() -> str:
    urls = []
    for path in sitemap_paths():
        loc = f"{SITE}{path if path != '/' else '/'}"
        urls.append(f"  <url><loc>{esc(loc)}</loc></url>")
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )


def robots_txt() -> str:
    return (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /admin\n"
        "Disallow: /api/\n"
        f"Sitemap: {SITE}/sitemap.xml\n"
    )
