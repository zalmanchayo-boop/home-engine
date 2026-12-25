"""Server-rendered Guides and Markets pages. Static HTML; no valuation calls."""
from __future__ import annotations

from .brand import BRAND
from .geo import (
    HUB,
    PAGES,
    PHONE_TEL,
    SERVICE_HUBS,
    SITE,
    same_as_urls,
)
from .geo_pages import (
    _breadcrumb_schema,
    _cta_band,
    _faq_html,
    _faq_schema,
    _hero_ctas,
    _seo_document,
)
from .guides import GUIDES, GUIDES_HUB, guide_by_slug
from .markets import MARKETS, MARKETS_HUB, market_by_slug
from .pages import _equal_housing, _mark, esc
from .reviews import LENDER_ID, aggregate_rating, proof_strip_html

COMPLIANCE_STREET = "110 Stewart Ave"
COMPLIANCE_CITY = "Hicksville"
COMPLIANCE_REGION = "NY"
COMPLIANCE_POSTAL = "11801"
COMPLIANCE_PHONE_DISPLAY = "(917) 499-9599"


def _person_schema() -> dict:
    advisor = BRAND["advisor"]
    lender = BRAND["lender"]
    return {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": advisor["name"],
        "jobTitle": advisor["role"],
        "identifier": f"NMLS #{advisor['nmls']}",
        "telephone": PHONE_TEL,
        "url": f"{SITE}/",
        "worksFor": {
            "@type": "MortgageLender",
            "name": lender["legal_name"],
            "identifier": f"NMLS #{lender['nmls']}",
        },
        "sameAs": same_as_urls(),
    }


def _organization_schema() -> dict:
    lender = BRAND["lender"]
    return {
        "@context": "https://schema.org",
        "@type": ["Organization", "MortgageLender"],
        "name": lender["legal_name"],
        "identifier": f"NMLS #{lender['nmls']}",
        "url": f"{SITE}/",
        "telephone": PHONE_TEL,
        "address": {
            "@type": "PostalAddress",
            "streetAddress": COMPLIANCE_STREET,
            "addressLocality": COMPLIANCE_CITY,
            "addressRegion": COMPLIANCE_REGION,
            "postalCode": COMPLIANCE_POSTAL,
            "addressCountry": "US",
        },
        "areaServed": ["New York", "New Jersey", "Florida"],
    }


def _lender_schema(
    *,
    url: str,
    area_served: list,
    service_type: str,
    include_rating: bool = False,
) -> dict:
    advisor = BRAND["advisor"]
    lender = BRAND["lender"]
    schema = {
        "@context": "https://schema.org",
        "@type": ["FinancialService", "MortgageLender"],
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
        "sameAs": same_as_urls(),
    }
    if include_rating:
        schema["@id"] = LENDER_ID
        schema["@type"] = ["LocalBusiness", "FinancialService", "MortgageLender"]
        schema["aggregateRating"] = aggregate_rating()
    return schema


def _article_schema(guide: dict, canonical: str) -> dict:
    advisor = BRAND["advisor"]
    lender = BRAND["lender"]
    return {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": guide["h1"],
        "description": guide["description"],
        "mainEntityOfPage": canonical,
        "url": canonical,
        "datePublished": "2026-12-25",
        "dateModified": "2026-12-25",
        "author": {
            "@type": "Person",
            "name": advisor["name"],
            "jobTitle": advisor["role"],
            "identifier": f"NMLS #{advisor['nmls']}",
        },
        "publisher": {
            "@type": "Organization",
            "name": BRAND["product_name"],
            "legalName": lender["legal_name"],
        },
        "about": guide["service_type"],
    }


def _site_header(*, eyebrow: str, start_href: str = "/start") -> str:
    return f"""<header class="top geo-top" data-region="brand">
  <a class="brand" href="/start">
    {_mark()}
    <span><b>{esc(BRAND["product_name"])}</b><small>{esc(BRAND["tagline"])}</small></span>
  </a>
  <nav>
    <span class="pill on-dark">{esc(eyebrow)}</span>
    <a href="/guides">Guides</a>
    <a href="/markets">Markets</a>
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
  <p>{esc(COMPLIANCE_STREET)}, {esc(COMPLIANCE_CITY)}, {esc(COMPLIANCE_REGION)} {esc(COMPLIANCE_POSTAL)}</p>
  <p><a class="nowrap" href="tel:{esc(PHONE_TEL)}">{esc(COMPLIANCE_PHONE_DISPLAY)}</a></p>
  <p class="geo-footer-nav">
    <a class="geo-footer-link" href="/guides">Guides</a>
    · <a class="geo-footer-link" href="/markets">Markets</a>
    · <a class="geo-footer-link" href="/brooklyn">Brooklyn neighborhoods</a>
  </p>
  <span data-region-end="compliance"></span>
</section>"""


def _advisor_card() -> str:
    advisor = BRAND["advisor"]
    lender = BRAND["lender"]
    return f"""<section class="module advisor" data-region="advisor">
  <p class="eyebrow">Loan officer</p>
  <h2>{esc(advisor["name"])}</h2>
  <p>{esc(advisor["role"])} · NMLS #{esc(advisor["nmls"])}</p>
  <p>{esc(lender["legal_name"])} · NMLS #{esc(lender["nmls"])}</p>
  <p class="ehl">{_equal_housing()} {esc(lender["equal_housing"])}</p>
  <p>{esc(COMPLIANCE_STREET)}, {esc(COMPLIANCE_CITY)}, {esc(COMPLIANCE_REGION)} {esc(COMPLIANCE_POSTAL)}</p>
  <p><a class="nowrap" href="tel:{esc(PHONE_TEL)}">{esc(COMPLIANCE_PHONE_DISPLAY)}</a></p>
</section>"""


def _glance_html(page: dict, *, place_label: str) -> str:
    glance = page["glance"]
    items = (
        (place_label, glance["place"]),
        ("Primary loan angle", glance["angle"]),
        ("Property types", glance["property"]),
    )
    cells = "".join(
        f'<div><span class="eyebrow">{esc(label)}</span><b>{esc(value)}</b></div>'
        for label, value in items
    )
    return f'<section class="geo-glance" aria-label="At a glance">{cells}</section>'


def _table_html(table: dict | None) -> str:
    if not table:
        return ""
    headers = "".join(f"<th>{esc(item)}</th>" for item in table["headers"])
    rows = []
    for row in table["rows"]:
        cells = "".join(f"<td>{esc(cell)}</td>" for cell in row)
        rows.append(f"<tr>{cells}</tr>")
    return f"""<section class="geo-section">
    <h2>{esc(table["caption"])}</h2>
    <div class="guide-table-wrap">
      <table class="grid guide-table">
        <thead><tr>{headers}</tr></thead>
        <tbody>{"".join(rows)}</tbody>
      </table>
    </div>
  </section>"""


def _qa_html(sections: list[dict]) -> str:
    blocks = []
    for section in sections:
        paragraphs = "".join(f"<p>{esc(paragraph)}</p>" for paragraph in section["body"])
        blocks.append(
            f"""<section class="geo-section guide-qa">
    <h2>{esc(section["h2"])}</h2>
    {paragraphs}
  </section>"""
        )
    return "\n".join(blocks)


def _link_cards(paths: list[str], catalog: dict[str, dict]) -> str:
    cards = []
    for path in paths:
        item = catalog.get(path)
        if item is None:
            continue
        cards.append(
            f'<a class="geo-related-card" href="{esc(item["path"])}"><b>{esc(item["nav_label"])}</b><span>{esc(item["hub_blurb"])}</span></a>'
        )
    return '<div class="geo-related">' + "".join(cards) + "</div>"


def _path_catalog() -> dict[str, dict]:
    catalog = {
        GUIDES_HUB["path"]: {
            "path": GUIDES_HUB["path"],
            "nav_label": "Guides",
            "hub_blurb": GUIDES_HUB["intro"],
        },
        MARKETS_HUB["path"]: {
            "path": MARKETS_HUB["path"],
            "nav_label": "Markets",
            "hub_blurb": MARKETS_HUB["intro"],
        },
        HUB["path"]: {
            "path": HUB["path"],
            "nav_label": "Brooklyn hub",
            "hub_blurb": HUB["intro"],
        },
    }
    for guide in GUIDES.values():
        catalog[guide["path"]] = guide
    for market in MARKETS.values():
        catalog[market["path"]] = market
    for page in PAGES.values():
        catalog[page["path"]] = page
    for hub in SERVICE_HUBS.values():
        catalog[hub["path"]] = hub
    return catalog


def _hub_cards(pages: list[dict], *, button_label) -> str:
    cards = []
    for page in pages:
        cards.append(
            f"""<article class="card geo-hub-card">
  <span class="pill">{esc(page["eyebrow"])}</span>
  <h2>{esc(page["nav_label"])}</h2>
  <p>{esc(page["hub_blurb"])}</p>
  <p class="fine">{esc(page["kicker"])}</p>
  <div class="actions">
    <a class="btn" href="{esc(page["path"])}">{esc(button_label(page))}</a>
  </div>
</article>"""
        )
    return "".join(cards)


def page_guides_hub() -> str:
    crumbs = [("Home", f"{SITE}/"), ("Guides", f"{SITE}/guides")]
    body = f"""{_site_header(eyebrow="Guides", start_href="/start?source=guides")}
<main class="wrap geo-wrap">
  <nav class="geo-crumbs" aria-label="Breadcrumb">
    <a href="/">Home</a> <span>/</span> <span>Guides</span>
  </nav>
  <p class="eyebrow">{esc(GUIDES_HUB["eyebrow"])}</p>
  <h1>{esc(GUIDES_HUB["h1"])}</h1>
  <p class="lede geo-lede">{esc(GUIDES_HUB["intro"])}</p>
  {proof_strip_html()}
  <div class="geo-cta-actions">
    <a class="btn" href="/start?source=guides">Start with your home's value</a>
    <a class="btn secondary" href="tel:{esc(PHONE_TEL)}">Call {esc(COMPLIANCE_PHONE_DISPLAY)}</a>
  </div>
  <section class="geo-section">
    <h2>Answer-first mortgage and equity guides</h2>
    <div class="geo-hub-grid">
      {_hub_cards(list(GUIDES.values()), button_label=lambda page: f"Read the {page['nav_label']} guide")}
    </div>
  </section>
  {_cta_band(start_href="/start?source=guides", heading="See an estimate for your home", copy="HomeWorth starts with the address and the current loan. These guides stay here when you want the product question first.")}
  {_compliance_block()}
</main>"""
    json_ld = [
        _lender_schema(
            url=f"{SITE}/guides",
            area_served=[
                {"@type": "State", "name": "New York"},
                {"@type": "State", "name": "New Jersey"},
                {"@type": "State", "name": "Florida"},
            ],
            service_type="Home equity and mortgage guides",
            include_rating=True,
        ),
        _person_schema(),
        _organization_schema(),
        _breadcrumb_schema(crumbs),
    ]
    return _seo_document(
        title=GUIDES_HUB["title"],
        description=GUIDES_HUB["description"],
        canonical=f"{SITE}/guides",
        body=body,
        json_ld=json_ld,
    )


def page_guide(slug: str) -> str | None:
    guide = guide_by_slug(slug)
    if guide is None:
        return None
    start_href = f"/start?source={guide['start_source']}"
    crumbs = [
        ("Home", f"{SITE}/"),
        ("Guides", f"{SITE}/guides"),
        (guide["nav_label"], f"{SITE}{guide['path']}"),
    ]
    catalog = _path_catalog()
    related_paths = [
        *[GUIDES[item]["path"] for item in guide["related_guides"]],
        *guide["related_markets"],
        "/guides",
        "/markets",
    ]
    body = f"""{_site_header(eyebrow=guide["nav_label"], start_href=start_href)}
<main class="wrap geo-wrap">
  <nav class="geo-crumbs" aria-label="Breadcrumb">
    <a href="/">Home</a> <span>/</span> <a href="/guides">Guides</a> <span>/</span> <span>{esc(guide["nav_label"])}</span>
  </nav>
  <section class="geo-hero">
    <p class="eyebrow">{esc(guide["eyebrow"])}</p>
    <h1>{esc(guide["h1"])}</h1>
    <p class="guide-answer">{esc(guide["answer"])}</p>
    <p class="goldchip">{esc(guide["kicker"])}</p>
    {_glance_html(guide, place_label="Guide focus")}
    {_hero_ctas(start_href)}
  </section>
  {_qa_html(guide["sections"])}
  {_table_html(guide.get("table"))}
  {_cta_band(start_href=start_href, heading="Talk through this guide with your address", copy=guide["cta_copy"])}
  <section class="geo-section">
    <h2>Questions this guide answers</h2>
    <div class="geo-faq-list">{_faq_html(guide["faqs"])}</div>
  </section>
  <section>
    <h2>Related guides and markets</h2>
    {_link_cards(related_paths, catalog)}
  </section>
  {_advisor_card()}
  {_cta_band(start_href=start_href, heading=f"Continue from the {guide['nav_label']} guide", copy=guide["cta_copy"])}
  {_compliance_block()}
</main>"""
    canonical = f"{SITE}{guide['path']}"
    json_ld = [
        _article_schema(guide, canonical),
        _faq_schema(guide["faqs"]),
        _lender_schema(
            url=canonical,
            area_served=guide["area_served"],
            service_type=guide["service_type"],
        ),
        _person_schema(),
        _organization_schema(),
        _breadcrumb_schema(crumbs),
    ]
    return _seo_document(
        title=guide["title"],
        description=guide["description"],
        canonical=canonical,
        body=body,
        json_ld=json_ld,
    )


def page_markets_hub() -> str:
    crumbs = [("Home", f"{SITE}/"), ("Markets", f"{SITE}/markets")]
    neighborhood_cards = _hub_cards(
        list(PAGES.values()),
        button_label=lambda page: f"Read the {page['nav_label']} guide",
    )
    service_cards = _hub_cards(
        list(SERVICE_HUBS.values()),
        button_label=lambda page: f"Read the {page['nav_label']} hub",
    )
    regional_cards = _hub_cards(
        list(MARKETS.values()),
        button_label=lambda page: f"Read the {page['nav_label']} market",
    )
    body = f"""{_site_header(eyebrow="Markets", start_href="/start?source=markets")}
<main class="wrap geo-wrap">
  <nav class="geo-crumbs" aria-label="Breadcrumb">
    <a href="/">Home</a> <span>/</span> <span>Markets</span>
  </nav>
  <p class="eyebrow">{esc(MARKETS_HUB["eyebrow"])}</p>
  <h1>{esc(MARKETS_HUB["h1"])}</h1>
  <p class="lede geo-lede">{esc(MARKETS_HUB["intro"])}</p>
  {proof_strip_html()}
  <div class="geo-cta-actions">
    <a class="btn" href="/start?source=markets">Start with your home's value</a>
    <a class="btn secondary" href="tel:{esc(PHONE_TEL)}">Call {esc(COMPLIANCE_PHONE_DISPLAY)}</a>
  </div>
  <section class="geo-section">
    <h2>Regional markets</h2>
    <p class="geo-section-lead">Queens, Nassau County and Long Island, Northern New Jersey, South Florida, and Central Florida.</p>
    <div class="geo-hub-grid">{regional_cards}</div>
  </section>
  <section class="geo-section">
    <h2>Brooklyn neighborhood pages</h2>
    <p class="geo-section-lead">Crown Heights and Prospect Lefferts Gardens, Borough Park and Midwood, Park Slope, Williamsburg and Greenpoint, Bedford-Stuyvesant, and East Flatbush and Flatbush.</p>
    <div class="geo-hub-grid">{neighborhood_cards}</div>
  </section>
  <section class="geo-section">
    <h2>Brooklyn loan-type pages</h2>
    <p class="geo-section-lead">The four Brooklyn product hubs that sit with the neighborhood set.</p>
    <div class="geo-hub-grid">{service_cards}</div>
  </section>
  {_cta_band(start_href="/start?source=markets", heading="See an estimate for your home", copy="HomeWorth starts with the address. Market pages stay here when you want the local housing and financing context first.")}
  {_compliance_block()}
</main>"""
    json_ld = [
        _lender_schema(
            url=f"{SITE}/markets",
            area_served=[
                {"@type": "City", "name": "Brooklyn"},
                {"@type": "City", "name": "Queens"},
                {"@type": "AdministrativeArea", "name": "Nassau County, New York"},
                {"@type": "State", "name": "New Jersey"},
                {"@type": "State", "name": "Florida"},
            ],
            service_type="Regional home equity and mortgage market guides",
            include_rating=True,
        ),
        _person_schema(),
        _organization_schema(),
        _breadcrumb_schema(crumbs),
    ]
    return _seo_document(
        title=MARKETS_HUB["title"],
        description=MARKETS_HUB["description"],
        canonical=f"{SITE}/markets",
        body=body,
        json_ld=json_ld,
    )


def page_market(slug: str) -> str | None:
    page = market_by_slug(slug)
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
        ("Markets", f"{SITE}/markets"),
        (page["nav_label"], f"{SITE}{page['path']}"),
    ]
    catalog = _path_catalog()
    related_paths = [*page["related_guides"], *page["related_markets"], "/markets", "/guides"]
    body = f"""{_site_header(eyebrow=page["nav_label"], start_href=start_href)}
<main class="wrap geo-wrap">
  <nav class="geo-crumbs" aria-label="Breadcrumb">
    <a href="/">Home</a> <span>/</span> <a href="/markets">Markets</a> <span>/</span> <span>{esc(page["nav_label"])}</span>
  </nav>
  <section class="geo-hero">
    <p class="eyebrow">{esc(page["eyebrow"])}</p>
    <h1>{esc(page["h1"])}</h1>
    <p class="goldchip">{esc(page["kicker"])}</p>
    <p class="geo-lead">{lead}</p>
    {_glance_html(page, place_label="Market & places")}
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
  <section class="geo-section">
    <h2>Questions {esc(page["nav_label"])} owners ask</h2>
    <div class="geo-faq-list">{_faq_html(page["faqs"])}</div>
  </section>
  <section>
    <h2>Related guides and markets</h2>
    {_link_cards(related_paths, catalog)}
  </section>
  {_advisor_card()}
  {_cta_band(start_href=start_href, heading=f"Continue from the {page['nav_label']} page", copy=page["cta_copy"])}
  {_compliance_block()}
</main>"""
    canonical = f"{SITE}{page['path']}"
    json_ld = [
        _lender_schema(
            url=canonical,
            area_served=page["area_served"],
            service_type=page["service_type"],
        ),
        _faq_schema(page["faqs"]),
        _person_schema(),
        _organization_schema(),
        _breadcrumb_schema(crumbs),
    ]
    return _seo_document(
        title=page["title"],
        description=page["description"],
        canonical=canonical,
        body=body,
        json_ld=json_ld,
    )
