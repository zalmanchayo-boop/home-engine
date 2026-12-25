"""Shared HomeWorth JSON-LD entity graph.

Person, LocalBusiness/FinancialService, Organization, and WebSite nodes use
stable @id values so public pages describe one connected entity.
"""
from __future__ import annotations

import json

from .brand import BRAND
from .geo import PHONE_TEL, SITE, same_as_urls

WEBSITE_ID = f"{SITE}/#website"
PERSON_ID = f"{SITE}/#person"
LENDER_ID = f"{SITE}/#lender"
ORG_ID = f"{SITE}/#organization"

ADVISOR_LEGAL_NAME = "Schneur Zalman Chayo"
ADVISOR_LICENSED_TITLE = "Licensed Mortgage Loan Originator"

COMPLIANCE_STREET = "110 Stewart Ave"
COMPLIANCE_CITY = "Hicksville"
COMPLIANCE_REGION = "NY"
COMPLIANCE_POSTAL = "11801"

LICENSED_STATES = ["New York", "New Jersey", "Florida"]
SPECIALTIES = [
    "HELOC",
    "DSCR rental property loans",
    "Bank statement mortgages",
    "Non-QM mortgages",
    "Cash-out refinancing",
    "Home equity",
]


def json_ld_script(payload: dict | list) -> str:
    dumped = json.dumps(payload, ensure_ascii=True, separators=(",", ":"))
    return f'<script type="application/ld+json">{dumped}</script>'


def describedby_link() -> str:
    return f'<link rel="describedby" href="{SITE}/llms.txt">'


def _postal_address(
    *,
    street: str,
    city: str,
    region: str,
    postal: str,
) -> dict:
    return {
        "@type": "PostalAddress",
        "streetAddress": street,
        "addressLocality": city,
        "addressRegion": region,
        "postalCode": postal,
        "addressCountry": "US",
    }


def compliance_address() -> dict:
    return _postal_address(
        street=COMPLIANCE_STREET,
        city=COMPLIANCE_CITY,
        region=COMPLIANCE_REGION,
        postal=COMPLIANCE_POSTAL,
    )


def website_schema() -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "@id": WEBSITE_ID,
        "name": BRAND["product_name"],
        "url": f"{SITE}/",
        "description": (
            "HomeWorth is a homeowner equity dashboard and mortgage and home-equity "
            "guidance tool for estimated home value, loan balance, and equity."
        ),
        "inLanguage": "en-US",
        "publisher": {"@id": LENDER_ID},
        "about": {"@id": PERSON_ID},
        "creator": {"@id": PERSON_ID},
    }


def person_schema() -> dict:
    advisor = BRAND["advisor"]
    return {
        "@context": "https://schema.org",
        "@type": "Person",
        "@id": PERSON_ID,
        "name": advisor["name"],
        "alternateName": ADVISOR_LEGAL_NAME,
        "jobTitle": ADVISOR_LICENSED_TITLE,
        "identifier": f"NMLS #{advisor['nmls']}",
        "telephone": PHONE_TEL,
        "url": f"{SITE}/",
        "image": f"{SITE}{advisor['headshot_path']}",
        "worksFor": {"@id": ORG_ID},
        "homeLocation": {
            "@type": "Place",
            "address": compliance_address(),
        },
        "areaServed": LICENSED_STATES,
        "knowsAbout": SPECIALTIES,
        "sameAs": same_as_urls(),
    }


def organization_schema() -> dict:
    lender = BRAND["lender"]
    return {
        "@context": "https://schema.org",
        "@type": "Organization",
        "@id": ORG_ID,
        "name": lender["legal_name"],
        "legalName": lender["legal_name"],
        "identifier": f"NMLS #{lender['nmls']}",
        "url": f"{SITE}/",
        "telephone": PHONE_TEL,
        "address": compliance_address(),
        "areaServed": LICENSED_STATES,
        "employee": {"@id": PERSON_ID},
    }


def lender_schema(
    *,
    url: str,
    area_served: list | None = None,
    service_type: str | None = None,
    include_rating: bool = False,
    include_local_business: bool = True,
    address: dict | None = None,
    aggregate_rating: dict | None = None,
) -> dict:
    advisor = BRAND["advisor"]
    lender = BRAND["lender"]
    types = ["FinancialService", "MortgageLender"]
    if include_local_business:
        types = ["LocalBusiness", "FinancialService", "MortgageLender"]
    schema = {
        "@context": "https://schema.org",
        "@type": types,
        "@id": LENDER_ID,
        "name": f"{advisor['name']} · {BRAND['product_name']}",
        "alternateName": BRAND["product_name"],
        "url": url,
        "telephone": PHONE_TEL,
        "image": f"{SITE}/",
        "priceRange": "Varies by eligibility",
        "address": address or compliance_address(),
        "areaServed": area_served or LICENSED_STATES,
        "founder": {"@id": PERSON_ID},
        "employee": {"@id": PERSON_ID},
        "parentOrganization": {"@id": ORG_ID},
        "brand": {"@type": "Brand", "name": BRAND["product_name"]},
        "isPartOf": {"@id": WEBSITE_ID},
        "slogan": "Financing options and terms depend on borrower and property eligibility.",
        "sameAs": same_as_urls(),
    }
    if service_type:
        schema["knowsAbout"] = service_type
    if include_rating:
        if aggregate_rating is None:
            raise ValueError("aggregate_rating is required when include_rating is True")
        schema["aggregateRating"] = aggregate_rating
    return schema


def entity_graph(
    *,
    url: str,
    area_served: list | None = None,
    service_type: str | None = None,
    include_rating: bool = False,
    include_local_business: bool = True,
    address: dict | None = None,
    aggregate_rating: dict | None = None,
) -> list[dict]:
    return [
        website_schema(),
        person_schema(),
        organization_schema(),
        lender_schema(
            url=url,
            area_served=area_served,
            service_type=service_type,
            include_rating=include_rating,
            include_local_business=include_local_business,
            address=address,
            aggregate_rating=aggregate_rating,
        ),
    ]


def entity_graph_html(**kwargs) -> str:
    return "\n".join(json_ld_script(item) for item in entity_graph(**kwargs))
