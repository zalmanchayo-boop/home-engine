"""Server-rendered Brooklyn hub and neighborhood landing pages."""
from __future__ import annotations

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
    SERVICE_HUBS,
    SITE,
    page_by_slug,
    service_by_slug,
    sitemap_paths,
)
from .pages import _equal_housing, _mark, esc
from .richtext import LinkBudget, plain_text
from .schema import (
    describedby_link,
    entity_graph,
    json_ld_script,
)


def _json_ld(payload: dict | list) -> str:
    return json_ld_script(payload)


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


def _brooklyn_address() -> dict:
    return {
        "@type": "PostalAddress",
        "streetAddress": OFFICE_STREET,
        "addressLocality": OFFICE_CITY,
        "addressRegion": OFFICE_REGION,
        "postalCode": OFFICE_POSTAL,
        "addressCountry": "US",
    }


def _page_entity_graph(*, url: str, area_served: list, service_type: str) -> list[dict]:
    return entity_graph(
        url=url,
        area_served=area_served,
        service_type=service_type,
        include_local_business=True,
        address=_brooklyn_address(),
    )


def _faq_schema(faqs: list[dict]) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": item["q"],
                "acceptedAnswer": {"@type": "Answer", "text": plain_text(item["a"])},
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
{describedby_link()}
{extra}
</head>
<body>
{body}
<script src="/hw-static/visitor.js" defer></script>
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
  <p>{esc(OFFICE_STREET)}, {esc(OFFICE_CITY)}, {esc(OFFICE_REGION)} {esc(OFFICE_POSTAL)}</p>
  <p><a class="nowrap" href="tel:{esc(PHONE_TEL)}">{esc(PHONE_DISPLAY)}</a></p>
  <p class="geo-footer-nav">
    <a class="geo-footer-link" href="/guides">Guides</a>
    · <a class="geo-footer-link" href="/markets">Markets</a>
    · <a class="geo-footer-link" href="/brooklyn">Brooklyn neighborhoods</a>
  </p>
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


def _faq_html(faqs: list[dict], budget: LinkBudget | None = None) -> str:
    items = []
    for item in faqs:
        answer = budget.render(item["a"]) if budget is not None else esc(plain_text(item["a"]))
        items.append(
            f"""<details class="geo-faq">
  <summary>{esc(item["q"])}</summary>
  <p>{answer}</p>
</details>"""
        )
    return "\n".join(items)


def _glance_html(page: dict, *, place_label: str = "Neighborhood & ZIPs") -> str:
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


def _hero_ctas(start_href: str) -> str:
    return f"""<div class="geo-cta-actions geo-hero-ctas">
    <a class="btn" href="{esc(start_href)}">Start with your home's value</a>
    <a class="btn secondary" href="tel:{esc(PHONE_TEL)}">Call {esc(PHONE_DISPLAY)}</a>
  </div>"""


def _related_html(slugs: list[str], *, service_slugs: list[str] | None = None) -> str:
    links = []
    for slug in service_slugs or []:
        hub = SERVICE_HUBS[slug]
        links.append(
            f'<a class="geo-related-card" href="{esc(hub["path"])}"><b>{esc(hub["nav_label"])}</b><span>{esc(hub["hub_blurb"])}</span></a>'
        )
    for slug in slugs:
        page = PAGES[slug]
        links.append(
            f'<a class="geo-related-card" href="{esc(page["path"])}"><b>{esc(page["nav_label"])}</b><span>{esc(page["hub_blurb"])}</span></a>'
        )
    links.append(
        '<a class="geo-related-card" href="/brooklyn"><b>Brooklyn loan hubs and neighborhoods</b><span>Return to the Brooklyn hub for every loan-type and neighborhood guide.</span></a>'
    )
    return '<div class="geo-related">' + "".join(links) + "</div>"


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


def _illustrative_html(page: dict, budget: LinkBudget | None = None) -> str:
    items = page.get("illustrative_scenarios") or []
    if not items:
        return ""
    cards = "".join(
        f"""<article class="geo-scan-card geo-example-card">
  <p class="geo-example-label">Illustrative example</p>
  <h3>{esc(item["title"])}</h3>
  <p>{budget.render(item["body"]) if budget is not None else esc(plain_text(item["body"]))}</p>
</article>"""
        for item in items
    )
    return f"""<section class="geo-section" id="illustrative-local-scenarios">
    <h2>Illustrative Local Scenarios</h2>
    <p class="geo-section-lead">These anonymized examples describe typical property types and financing structures in this area. They are illustrative examples, not quotes, approvals, or promised terms.</p>
    <div class="geo-scan-grid">{cards}</div>
  </section>"""


def _hub_sections_html(sections: list[dict], budget: LinkBudget) -> str:
    blocks = []
    for section in sections:
        paragraphs = "".join(f"<p>{budget.render(paragraph)}</p>" for paragraph in section["body"])
        blocks.append(
            f"""<section class="geo-section">
    <h2>{esc(section["h2"])}</h2>
    {paragraphs}
  </section>"""
        )
    return "\n".join(blocks)


def page_brooklyn_hub() -> str:
    crumbs = [("Home", f"{SITE}/"), ("Brooklyn", f"{SITE}/brooklyn")]
    budget = LinkBudget(HUB["path"])
    body = f"""{_geo_header(eyebrow="Brooklyn", start_href="/start?source=geo-brooklyn")}
<main class="wrap geo-wrap">
  <nav class="geo-crumbs" aria-label="Breadcrumb">
    <a href="/">Home</a> <span>/</span> <span>Brooklyn</span>
  </nav>
  <p class="eyebrow">{esc(HUB["eyebrow"])}</p>
  <h1>{esc(HUB["h1"])}</h1>
  <p class="lede geo-lede">{budget.render(HUB["intro"])}</p>
  <p>{esc(HUB["office_note"])}</p>
  {_hub_sections_html(HUB.get("sections") or [], budget)}
  <div class="geo-cta-actions">
    <a class="btn" href="/start?source=geo-brooklyn">Start with your home's value</a>
    <a class="btn secondary" href="tel:{esc(PHONE_TEL)}">Call {esc(PHONE_DISPLAY)}</a>
  </div>
  <section class="geo-section">
    <h2>Brooklyn loan-type hubs</h2>
    <p class="geo-section-lead">{budget.render(HUB.get("product_lead") or "Start with the product question: a HELOC, a DSCR rental loan, a self-employed or bank-statement mortgage, or an investment-property HELOC.")}</p>
    <div class="geo-hub-grid">
      {_hub_cards(list(SERVICE_HUBS.values()), button_label=lambda page: f"Read the {page['nav_label']} hub")}
    </div>
  </section>
  <section class="geo-section">
    <h2>Brooklyn neighborhood guides</h2>
    <p class="geo-section-lead">{budget.render(HUB.get("neighborhood_lead") or "Then open the neighborhood cluster that matches the house, ZIP codes, and local housing stock.")}</p>
    <div class="geo-hub-grid">
      {_hub_cards(list(PAGES.values()), button_label=lambda page: f"Read the {page['nav_label']} guide")}
    </div>
  </section>
  {_cta_band(start_href="/start?source=geo-brooklyn", heading="See an estimate for your Brooklyn home", copy="HomeWorth starts with the address and the current loan. Loan-type hubs and neighborhood guides stay here when you want the local product angle first.")}
  {_compliance_block()}
</main>"""
    json_ld = [
        *_page_entity_graph(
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
    budget = LinkBudget(page["path"])
    lead = budget.render(page["hero_lead"])
    more_intro = "".join(f"<p>{budget.render(paragraph)}</p>" for paragraph in page["intro"])
    scenarios = "".join(
        f"""<article class="geo-scan-card">
  <h3>{esc(item["title"])}</h3>
  <p>{budget.render(item["body"])}</p>
</article>"""
        for item in page["scenarios"]
    )
    steps = "".join(
        f"""<li class="geo-scan-card">
  <span class="geo-step-num">{index}</span>
  <b>{esc(item["title"])}</b>
  <p>{budget.render(item["body"])}</p>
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
  {_illustrative_html(page, budget)}
  <section class="geo-section">
    <h2>{esc(page["how_heading"])}</h2>
    <p class="geo-section-lead">{budget.render(page["how_intro"])}</p>
    <ol class="geo-steps">{steps}</ol>
  </section>
  <section class="module geo-compare">
    <h2>{esc(page["compare_heading"])}</h2>
    <p>{budget.render(page["compare_body"])}</p>
  </section>
  <section class="geo-section">
    <h2>Questions {esc(page["nav_label"])} owners ask</h2>
    <div class="geo-faq-list">{_faq_html(page["faqs"], budget)}</div>
  </section>
  <section>
    <h2>Related Brooklyn guides</h2>
    {_related_html(page["related"], service_slugs=page.get("service_hubs"))}
  </section>
  {_cta_band(start_href=start_href, heading=f"Continue from the {page['nav_label']} guide", copy=page["cta_copy"])}
  {_compliance_block()}
</main>"""
    canonical = f"{SITE}{page['path']}"
    json_ld = [
        *_page_entity_graph(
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


def page_service_hub(slug: str) -> str | None:
    page = service_by_slug(slug)
    if page is None:
        return None
    budget = LinkBudget(page["path"])
    lead = budget.render(page["hero_lead"])
    more_intro = "".join(f"<p>{budget.render(paragraph)}</p>" for paragraph in page["intro"])
    scenarios = "".join(
        f"""<article class="geo-scan-card">
  <h3>{esc(item["title"])}</h3>
  <p>{budget.render(item["body"])}</p>
</article>"""
        for item in page["scenarios"]
    )
    steps = "".join(
        f"""<li class="geo-scan-card">
  <span class="geo-step-num">{index}</span>
  <b>{esc(item["title"])}</b>
  <p>{budget.render(item["body"])}</p>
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
    {_glance_html(page, place_label="Service area")}
    {_hero_ctas(start_href)}
  </section>
  <div class="geo-intro">{more_intro}</div>
  {_hub_sections_html(page.get("sections") or [], budget)}
  {_cta_band(start_href=start_href, heading=f"Talk through this {page['nav_label']} question", copy=page["cta_copy"])}
  <section class="geo-section">
    <h2>{esc(page["scenarios_heading"])}</h2>
    <div class="geo-scan-grid">{scenarios}</div>
  </section>
  <section class="geo-section">
    <h2>{esc(page["how_heading"])}</h2>
    <p class="geo-section-lead">{budget.render(page["how_intro"])}</p>
    <ol class="geo-steps">{steps}</ol>
  </section>
  <section class="module geo-compare">
    <h2>{esc(page["compare_heading"])}</h2>
    <p>{budget.render(page["compare_body"])}</p>
  </section>
  <section class="geo-section">
    <h2>Questions about {esc(page["nav_label"])}</h2>
    <div class="geo-faq-list">{_faq_html(page["faqs"], budget)}</div>
  </section>
  <section>
    <h2>Related Brooklyn neighborhood guides</h2>
    {_related_html(page["related_neighborhoods"], service_slugs=page["related_hubs"])}
  </section>
  {_cta_band(start_href=start_href, heading=f"Continue from the {page['nav_label']} hub", copy=page["cta_copy"])}
  {_compliance_block()}
</main>"""
    canonical = f"{SITE}{page['path']}"
    json_ld = [
        *_page_entity_graph(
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


def page_brooklyn_child(slug: str) -> str | None:
    return page_service_hub(slug) or page_geo_neighborhood(slug)


def llms_txt() -> str:
    from .guides import GUIDES, GUIDES_HUB
    from .markets import MARKETS, MARKETS_HUB
    from .schema import ADVISOR_LEGAL_NAME, ADVISOR_LICENSED_TITLE, COMPLIANCE_CITY, COMPLIANCE_POSTAL, COMPLIANCE_REGION, COMPLIANCE_STREET

    advisor = BRAND["advisor"]
    lender = BRAND["lender"]
    neighborhood_lines = []
    for page in PAGES.values():
        neighborhood_lines.append(
            f"- [{page['nav_label']}]({SITE}{page['path']}): {page['hub_blurb']}"
        )
    service_lines = []
    for hub in SERVICE_HUBS.values():
        service_lines.append(f"- [{hub['nav_label']}]({SITE}{hub['path']}): {hub['hub_blurb']}")
    guide_lines = [
        f"- [{GUIDES_HUB['h1']}]({SITE}{GUIDES_HUB['path']}): {GUIDES_HUB['description']}"
    ]
    for guide in GUIDES.values():
        guide_lines.append(f"- [{guide['nav_label']}]({SITE}{guide['path']}): {guide['hub_blurb']}")
    market_lines = [
        f"- [{MARKETS_HUB['h1']}]({SITE}{MARKETS_HUB['path']}): {MARKETS_HUB['description']}"
    ]
    for market in MARKETS.values():
        market_lines.append(f"- [{market['nav_label']}]({SITE}{market['path']}): {market['hub_blurb']}")
    neighborhoods = "\n".join(neighborhood_lines)
    services = "\n".join(service_lines)
    guides = "\n".join(guide_lines)
    markets = "\n".join(market_lines)
    return f"""# HomeWorth

> HomeWorth ({SITE.replace("https://", "")}) is a homeowner equity dashboard and mortgage/home-equity guidance tool. Homeowners can review estimated home value, loan balance, and equity, then read guidance on HELOCs, DSCR rental loans, bank-statement and Non-QM mortgages, and cash-out refinancing.

HomeWorth is the consumer product on this site. Advisor identity and licensing details are listed separately below. Financing options and terms depend on borrower and property eligibility. Estimates are not an appraisal or a commitment to lend.

## Advisor

- {advisor["name"]} ({ADVISOR_LEGAL_NAME}), {ADVISOR_LICENSED_TITLE}, NMLS #{advisor["nmls"]}
- Active in NY, NJ, and FL
- {lender["legal_name"]}, NMLS #{lender["nmls"]}
- {COMPLIANCE_STREET}, {COMPLIANCE_CITY}, {COMPLIANCE_REGION} {COMPLIANCE_POSTAL}
- Phone: (917) 499-9599
- {lender["equal_housing"]}
- NMLS Consumer Access: https://www.nmlsconsumeraccess.org/EntityDetails.aspx/INDIVIDUAL/1775411

## Core specialties

- HELOCs up to $750,000, including automated or virtual appraisal options where eligible, self-employed options, and investment-property options.
- DSCR rental property loans qualified mainly on the property's cash flow.
- Bank statement and Non-QM mortgages for borrowers whose tax returns do not show full cash flow.
- Cash-out refinancing across Brooklyn, NYC, NY, NJ, and FL.

## Primary service areas

- Brooklyn neighborhoods, including Crown Heights (11213), Prospect Lefferts Gardens (11225), Borough Park (11219, 11204), Midwood (11230), Park Slope (11215, 11217), Williamsburg (11211, 11249), Greenpoint (11222), Bedford-Stuyvesant (11216, 11221, 11233), East Flatbush (11203), and Flatbush (11226, 11210).
- New York City five boroughs: Brooklyn, Manhattan, Queens, the Bronx, and Staten Island.
- New York, New Jersey, Connecticut, and Florida, subject to licensing and eligibility.

## Key pages

- [Start with your home's value]({SITE}/start): Open the HomeWorth homeowner equity dashboard with an address.
- [Guides]({SITE}/guides): Answer-first Q&A guides for HELOCs, DSCR loans, bank-statement mortgages, and investment-property equity.
- [Markets]({SITE}/markets): Brooklyn neighborhood pages plus Queens, Nassau County, Northern New Jersey, South Florida, and Central Florida.
- [Brooklyn hub]({SITE}/brooklyn): Loan-type hubs and neighborhood guides for Brooklyn home equity and mortgages.
- [Sitemap]({SITE}/sitemap.xml): Index of public HomeWorth pages.

## Guides

{guides}

## Markets

{markets}

## Loan-type service hubs

{services}

## Neighborhood geo pages

{neighborhoods}

## Authority profiles

- [Experience.com reviews](https://www.experience.com/reviews/zalman-12642501): Verified client review profile for {advisor["name"]}.
- [Google Maps](https://maps.app.goo.gl/QL457Dz3kj1V7xvJA): Office listing at {COMPLIANCE_STREET}, {COMPLIANCE_CITY}, {COMPLIANCE_REGION} {COMPLIANCE_POSTAL}.
- [Qwoted](https://app.qwoted.com/sources/zalman-chayo): Source profile for {advisor["name"]}.
- [BiggerPockets](https://www.biggerpockets.com/users/zalmanc1): Investor-community profile for {advisor["name"]}.
- [Nextdoor](https://nextdoor.com/pages/zalmans-mortgage-home-loans-new-york-city-ny/): Neighborhood business page for Zalman's Mortgage.
- [Meadowbrook loan officer profile](https://mfmbankers.com/loanofficers/zalman-chayo/): Company profile for {advisor["name"]}, NMLS #{advisor["nmls"]}.
- [X](https://x.com/Zalmanchayo): Public profile for {advisor["name"]}.
- [Instagram](https://www.instagram.com/zalmansmortgage/): Public profile for Zalman's Mortgage.
- [LinkedIn](https://www.linkedin.com/in/zalman-chayo-a85519167): Professional profile for {advisor["name"]}.
- [Facebook](https://www.facebook.com/zalmy.chayo): Public profile for {advisor["name"]}.
- [NMLS Consumer Access](https://www.nmlsconsumeraccess.org/EntityDetails.aspx/INDIVIDUAL/1775411): License record for NMLS #{advisor["nmls"]}.
"""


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


_PRIVATE_DISALLOWS = (
    "Disallow: /admin",
    "Disallow: /admin/",
    "Disallow: /api/",
    "Disallow: /d/",
    "Disallow: /claim/",
    "Disallow: /unsubscribe/",
)

_AI_CRAWLERS = (
    "GPTBot",
    "ChatGPT-User",
    "OAI-SearchBot",
    "Google-Extended",
    "GoogleOther",
    "anthropic-ai",
    "ClaudeBot",
    "Claude-Web",
    "PerplexityBot",
    "Applebot-Extended",
    "Amazonbot",
    "Bytespider",
    "CCBot",
    "meta-externalagent",
    "FacebookBot",
    "cohere-ai",
    "YouBot",
    "Diffbot",
)


def robots_txt() -> str:
    blocks = [
        "User-agent: *",
        "Allow: /",
        *_PRIVATE_DISALLOWS,
        "",
    ]
    for agent in _AI_CRAWLERS:
        blocks.extend(
            [
                f"User-agent: {agent}",
                "Allow: /",
                *_PRIVATE_DISALLOWS,
                "",
            ]
        )
    blocks.extend(
        [
            f"# LLM overview: {SITE}/llms.txt",
            f"Sitemap: {SITE}/sitemap.xml",
            "",
        ]
    )
    return "\n".join(blocks)
