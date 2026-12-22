"""Three sample Brooklyn homeowners. Loan facts live here; current value comes from the provider."""
from __future__ import annotations

HOMEOWNERS: list[dict] = [
    {
        "token": "rachel-garfield-3f8a",
        "property_key": "hw-garfield-pl",
        "first_name": "Rachel",
        "last_name": "Klein",
        "email": "rachel.klein@example.com",
        "address": "48 Garfield Place",
        "city": "Brooklyn",
        "state": "NY",
        "zip": "11215",
        "neighborhood": "Park Slope",
        "beds": 4,
        "baths": 2.5,
        "sqft": 2240,
        "scenario": "high_equity_low_rate",
        "scenario_title": "High equity, low first-mortgage rate",
        "scenario_blurb": (
            "Bought in 2016 with a 3.25% first mortgage. A large share of the home is "
            "illustrated as equity, so a HELOC can be explored without replacing that rate."
        ),
        "dashboard_lead": (
            "Your first mortgage is illustrated at 3.25%. The HELOC explorer keeps that rate "
            "in place and prices a second lien separately."
        ),
        "purchase_price": 1_280_000,
        "purchase_date": "2016-03-15",
        "loan_amount": 1_024_000,
        "rate": 3.25,
        "term_years": 30,
        "first_payment": "2016-04-01",
        "credit": "760+",
    },
    {
        "token": "daniel-hancock-91c2",
        "property_key": "hw-hancock-st",
        "first_name": "Daniel",
        "last_name": "Okonkwo",
        "email": "daniel.okonkwo@example.com",
        "address": "217 Hancock Street",
        "city": "Brooklyn",
        "state": "NY",
        "zip": "11216",
        "neighborhood": "Bedford-Stuyvesant",
        "beds": 3,
        "baths": 2,
        "sqft": 1680,
        "scenario": "pmi_removal",
        "scenario_title": "Recent buyer near the PMI threshold",
        "scenario_blurb": (
            "Closed in 2024 with 10% down, so mortgage insurance was part of the original loan. "
            "The current illustrated value puts loan-to-value at or under 80%."
        ),
        "dashboard_lead": (
            "This loan started with private mortgage insurance. The refinance and PMI section "
            "compares today's estimated loan-to-value with the 80% threshold."
        ),
        "purchase_price": 985_000,
        "purchase_date": "2024-06-18",
        "loan_amount": 886_500,
        "rate": 6.875,
        "term_years": 30,
        "first_payment": "2024-07-01",
        "credit": "720-739",
    },
    {
        "token": "priya-79th-44e7",
        "property_key": "hw-79th-st",
        "first_name": "Priya",
        "last_name": "Shah",
        "email": "priya.shah@example.com",
        "address": "712 79th Street",
        "city": "Brooklyn",
        "state": "NY",
        "zip": "11209",
        "neighborhood": "Bay Ridge",
        "beds": 3,
        "baths": 1.5,
        "sqft": 1540,
        "scenario": "refinance",
        "scenario_title": "Higher rate, refinance illustration",
        "scenario_blurb": (
            "Financed in late 2023 at 7.375%. Compared with a lower market rate, a new loan "
            "on the remaining balance shows a lower principal and interest payment."
        ),
        "dashboard_lead": (
            "This first mortgage is illustrated at 7.375%. The refinance section compares that "
            "note rate with a current market rate."
        ),
        "purchase_price": 875_000,
        "purchase_date": "2023-10-20",
        "loan_amount": 700_000,
        "rate": 7.375,
        "term_years": 30,
        "first_payment": "2023-11-01",
        "credit": "740-759",
    },
]


# Sample nearby sales for the monthly email. Static demo rows — no provider call.
NEARBY_SALES: dict[str, list[dict]] = {
    "11215": [
        {"price": 1_895_000, "address": "186 Park Place", "city": "Brooklyn, NY 11215", "beds": 4, "baths": 3, "sqft": 2450},
        {"price": 1_450_000, "address": "55 Park Slope Ave", "city": "Brooklyn, NY 11215", "beds": 3, "baths": 2, "sqft": 1550},
        {"price": 1_650_000, "address": "412 Bergen Street", "city": "Brooklyn, NY 11217", "beds": 3, "baths": 2.5, "sqft": 1980},
        {"price": 1_125_000, "address": "318 Eastern Parkway", "city": "Brooklyn, NY 11225", "beds": 4, "baths": 2.5, "sqft": 2100},
    ],
    "11216": [
        {"price": 1_350_000, "address": "903 Bedford Avenue", "city": "Brooklyn, NY 11205", "beds": 4, "baths": 2, "sqft": 2050},
        {"price": 875_000, "address": "742 Eastern Pkwy", "city": "Brooklyn, NY 11213", "beds": 3, "baths": 2, "sqft": 1680},
        {"price": 1_125_000, "address": "318 Eastern Parkway", "city": "Brooklyn, NY 11225", "beds": 4, "baths": 2.5, "sqft": 2100},
        {"price": 795_000, "address": "14 Court Street", "city": "Brooklyn, NY 11241", "beds": 2, "baths": 2, "sqft": 1050},
    ],
    "11209": [
        {"price": 965_000, "address": "428 82nd Street", "city": "Brooklyn, NY 11209", "beds": 3, "baths": 2, "sqft": 1620},
        {"price": 888_000, "address": "214 Colonial Road", "city": "Brooklyn, NY 11209", "beds": 3, "baths": 1.5, "sqft": 1480},
        {"price": 1_075_000, "address": "7901 Shore Road", "city": "Brooklyn, NY 11209", "beds": 4, "baths": 2, "sqft": 1880},
        {"price": 795_000, "address": "14 Court Street", "city": "Brooklyn, NY 11241", "beds": 2, "baths": 2, "sqft": 1050},
    ],
}


def nearby_sales(zip_code: str) -> list[dict]:
    return list(NEARBY_SALES.get(str(zip_code), NEARBY_SALES["11215"]))


def full_address(homeowner: dict) -> str:
    return f"{homeowner['address']}, {homeowner['city']}, {homeowner['state']} {homeowner['zip']}"


def full_name(homeowner: dict) -> str:
    return f"{homeowner['first_name']} {homeowner['last_name']}"


def get_homeowner(token: str) -> dict | None:
    for homeowner in HOMEOWNERS:
        if homeowner["token"] == token:
            return homeowner
    return None


def by_scenario(scenario: str) -> dict:
    for homeowner in HOMEOWNERS:
        if homeowner["scenario"] == scenario:
            return homeowner
    raise KeyError(scenario)
