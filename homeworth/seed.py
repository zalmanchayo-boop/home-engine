"""Three sample Brooklyn homeowners. Loan facts live here; current value comes from the provider."""
from __future__ import annotations

import math
from pathlib import Path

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
        "lat": 40.67285,
        "lon": -73.97655,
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
        "lat": 40.68255,
        "lon": -73.94785,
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
        "lat": 40.62355,
        "lon": -74.02845,
        "purchase_price": 875_000,
        "purchase_date": "2023-10-20",
        "loan_amount": 700_000,
        "rate": 7.375,
        "term_years": 30,
        "first_payment": "2023-11-01",
        "credit": "740-759",
    },
]


COMP_PHOTO_DIR = Path(__file__).resolve().parent / "static" / "comps"

# Real recently sold comps from public Redfin listing cards. Photos are stored
# locally so the demo never depends on a hotlinked CDN URL. Phase 2 can swap
# this table for a live MLS / RentCast / Redfin / Zillow feed with the same keys.
NEARBY_SALES: dict[str, list[dict]] = {
    "11215": [
        {
            "address": "266 10th St #3",
            "city": "Brooklyn, NY 11215",
            "neighborhood": "Park Slope",
            "sold_price": 1_765_000,
            "sold_date": "2026-12-21",
            "beds": 3,
            "baths": 3,
            "sqft": 1514,
            "lat": 40.67055,
            "lon": -73.98415,
            "photo_file": "11215-266-10th.jpg",
            "photo_url": "https://ssl.cdn-redfin.com/photo/204/bigphoto/443/502443_0.jpg",
            "listing_url": "https://www.redfin.com/NY/Brooklyn/266-10th-St-11215/unit-3/home/199890713",
            "source": "Redfin",
        },
        {
            "address": "328 19th St",
            "city": "Brooklyn, NY 11215",
            "neighborhood": "South Slope",
            "sold_price": 1_410_000,
            "sold_date": "2026-11-24",
            "beds": None,
            "baths": 2,
            "sqft": 1800,
            "lat": 40.66085,
            "lon": -73.98655,
            "photo_file": "11215-328-19th.jpg",
            "photo_url": "https://ssl.cdn-redfin.com/photo/204/bigphoto/362/504362_0.jpg",
            "listing_url": "https://www.redfin.com/NY/Brooklyn/328-19th-St-11215/home/40696469",
            "source": "Redfin",
        },
        {
            "address": "287 23rd St",
            "city": "Brooklyn, NY 11215",
            "neighborhood": "Greenwood Heights",
            "sold_price": 1_100_000,
            "sold_date": "2026-09-30",
            "beds": 5,
            "baths": 3,
            "sqft": 2947,
            "lat": 40.65715,
            "lon": -73.98985,
            "photo_file": "11215-287-23rd.jpg",
            "photo_url": "https://ssl.cdn-redfin.com/photo/204/bigphoto/188/499188_0.jpg",
            "listing_url": "https://www.redfin.com/NY/Brooklyn/287-23rd-St-11215/home/40696519",
            "source": "Redfin",
        },
    ],
    "11216": [
        {
            "address": "113 Halsey St",
            "city": "Brooklyn, NY 11216",
            "neighborhood": "Bedford-Stuyvesant",
            "sold_price": 1_800_000,
            "sold_date": "2026-10-01",
            "beds": 6,
            "baths": 3,
            "sqft": 2880,
            "lat": 40.68515,
            "lon": -73.94155,
            "photo_file": "11216-113-halsey.jpg",
            "photo_url": "https://ssl.cdn-redfin.com/photo/204/bigphoto/653/494653_3.jpg",
            "listing_url": "https://www.redfin.com/NY/Brooklyn/113-Halsey-St-11216/home/40728903",
            "source": "Redfin",
        },
        {
            "address": "367A Quincy St",
            "city": "Brooklyn, NY 11216",
            "neighborhood": "Bedford-Stuyvesant",
            "sold_price": 1_650_000,
            "sold_date": "2026-11-11",
            "beds": 5,
            "baths": 2,
            "sqft": 2250,
            "lat": 40.68635,
            "lon": -73.93985,
            "photo_file": "11216-367a-quincy.jpg",
            "photo_url": "https://ssl.cdn-redfin.com/photo/269/bigphoto/816/990816_0.jpg",
            "listing_url": "https://www.redfin.com/NY/Brooklyn/367a-Quincy-St-11216/home/205467445",
            "source": "Redfin",
        },
        {
            "address": "43 Halsey St #3",
            "city": "Brooklyn, NY 11216",
            "neighborhood": "Bedford-Stuyvesant",
            "sold_price": 843_000,
            "sold_date": "2026-10-20",
            "beds": 2,
            "baths": 2,
            "sqft": 743,
            "lat": 40.68905,
            "lon": -73.95455,
            "photo_file": "11216-43-halsey.jpg",
            "photo_url": "https://ssl.cdn-redfin.com/photo/269/bigphoto/991/944991_1.jpg",
            "listing_url": "https://www.redfin.com/NY/Brooklyn/43-Halsey-St-11216/unit-3/home/146394671",
            "source": "Redfin",
        },
    ],
    "11209": [
        {
            "address": "173 79th St",
            "city": "Brooklyn, NY 11209",
            "neighborhood": "Bay Ridge",
            "sold_price": 1_940_000,
            "sold_date": "2026-10-27",
            "beds": 3,
            "baths": 3,
            "sqft": 2150,
            "lat": 40.62415,
            "lon": -74.03325,
            "photo_file": "11209-173-79th.jpg",
            "photo_url": "https://ssl.cdn-redfin.com/photo/204/bigphoto/309/502309_0.jpg",
            "listing_url": "https://www.redfin.com/NY/Brooklyn/173-79th-St-11209/home/40815791",
            "source": "Redfin",
        },
        {
            "address": "573 79th St",
            "city": "Brooklyn, NY 11209",
            "neighborhood": "Bay Ridge",
            "sold_price": 1_890_000,
            "sold_date": "2026-12-11",
            "beds": 6,
            "baths": 3,
            "sqft": 2600,
            "lat": 40.62185,
            "lon": -74.02155,
            "photo_file": "11209-573-79th.jpg",
            "photo_url": "https://ssl.cdn-redfin.com/photo/204/bigphoto/053/502053_0.jpg",
            "listing_url": "https://www.redfin.com/NY/Brooklyn/573-79th-St-11209/home/40815890",
            "source": "Redfin",
        },
        {
            "address": "518 78th St",
            "city": "Brooklyn, NY 11209",
            "neighborhood": "Bay Ridge",
            "sold_price": 1_420_000,
            "sold_date": "2026-11-20",
            "beds": 3,
            "baths": 1.5,
            "sqft": 1544,
            "lat": 40.62375,
            "lon": -74.02385,
            "photo_file": "11209-518-78th.jpg",
            "photo_url": "https://ssl.cdn-redfin.com/photo/187/bigphoto/295/2602295_0.jpg",
            "listing_url": "https://www.redfin.com/NY/Brooklyn/518-78th-St-11209/home/40815922",
            "source": "Redfin",
        },
    ],
}


def _haversine_miles(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius = 3958.8
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlmb = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlmb / 2) ** 2
    return round(2 * radius * math.asin(math.sqrt(a)), 1)


def nearby_sales(zip_code: str, homeowner: dict | None = None) -> list[dict]:
    rows = []
    for raw in NEARBY_SALES.get(str(zip_code), NEARBY_SALES["11215"]):
        row = dict(raw)
        photo_file = row.get("photo_file")
        photo_path = COMP_PHOTO_DIR / photo_file if photo_file else None
        row["photo_src"] = f"/hw-static/comps/{photo_file}" if photo_path and photo_path.is_file() else ""
        if homeowner and homeowner.get("lat") is not None and row.get("lat") is not None:
            row["distance_miles"] = _haversine_miles(
                float(homeowner["lat"]),
                float(homeowner["lon"]),
                float(row["lat"]),
                float(row["lon"]),
            )
        else:
            row["distance_miles"] = None
        rows.append(row)
    return rows


def sold_month_label(iso_date: str) -> str:
    text = str(iso_date or "").strip()
    if len(text) < 7 or "-" not in text:
        return ""
    year, month, *_rest = text.split("-")
    names = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    try:
        return f"{names[int(month) - 1]} {year}"
    except (TypeError, ValueError, IndexError):
        return ""


def full_address(homeowner: dict) -> str:
    return f"{homeowner['address']}, {homeowner['city']}, {homeowner['state']} {homeowner['zip']}"


def full_name(homeowner: dict) -> str:
    return f"{homeowner['first_name']} {homeowner['last_name']}"


DEMO_TOKENS = frozenset(row["token"] for row in HOMEOWNERS)
DEMO_EMAILS = frozenset(str(row["email"]).strip().lower() for row in HOMEOWNERS)
DEMO_PROPERTY_KEYS = frozenset(row["property_key"] for row in HOMEOWNERS)


def is_demo_homeowner(homeowner: dict | None) -> bool:
    """True for seeded sample profiles such as Rachel Klein, Daniel Okonkwo, and Priya Shah."""
    if not homeowner:
        return False
    if homeowner.get("is_demo") in (True, 1, "1"):
        return True
    token = str(homeowner.get("token") or "").strip()
    email = str(homeowner.get("email") or "").strip().lower()
    property_key = str(homeowner.get("property_key") or "").strip()
    return token in DEMO_TOKENS or email in DEMO_EMAILS or property_key in DEMO_PROPERTY_KEYS


def get_homeowner(token: str) -> dict | None:
    try:
        from .store import get_homeowner_record

        row = get_homeowner_record(token)
        if row:
            return row
    except RuntimeError:
        pass
    for homeowner in HOMEOWNERS:
        if homeowner["token"] == token:
            return homeowner
    return None


def get_homeowner_by_property(property_key: str) -> dict | None:
    try:
        from .store import get_homeowner_by_property_key

        row = get_homeowner_by_property_key(property_key)
        if row:
            return row
    except RuntimeError:
        pass
    for homeowner in HOMEOWNERS:
        if homeowner["property_key"] == property_key:
            return homeowner
    return None


def by_scenario(scenario: str) -> dict:
    for homeowner in HOMEOWNERS:
        if homeowner["scenario"] == scenario:
            return homeowner
    raise KeyError(scenario)
