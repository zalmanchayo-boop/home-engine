"""Regional HomeWorth market pages beyond the Brooklyn neighborhood set."""
from __future__ import annotations

from .richtext import a

MARKETS_HUB = {
    "path": "/markets",
    "title": "Home Equity Markets: Brooklyn, Queens, NY, NJ & FL | HomeWorth",
    "description": (
        "HomeWorth market hub for Brooklyn neighborhood guides plus Queens neighborhoods "
        "such as Flushing and Astoria, Nassau County and Long Island, Northern New Jersey, "
        "South Florida, and Central Florida."
    ),
    "h1": "Home equity and mortgage markets HomeWorth covers",
    "eyebrow": "Markets · HomeWorth",
    "intro": [
        "Start with a ",
        a("Brooklyn", "/brooklyn"),
        " neighborhood or loan-type page, or open a regional guide for ",
        a("Queens home loans in Flushing and Astoria", "/markets/queens-ny"),
        ", ",
        a("Long Island home equity and HELOC options", "/markets/nassau-county-long-island-ny"),
        ", ",
        a("Northern New Jersey", "/markets/northern-new-jersey"),
        ", ",
        a("South Florida", "/markets/south-florida"),
        ", or ",
        a("Central Florida", "/markets/central-florida"),
        ". Queens coverage includes Flushing and Astoria mortgage financing, Queens apartment "
        "loans, cash-out HELOC options, and self-employed or 1099 Non-QM reviews for 1–4 unit "
        "homes, co-ops, and condos. Each page is written for that "
        "market's housing and financing questions. Product explainers are in the ",
        a("guides", "/guides"),
        ". Programs, rates, and eligibility vary by borrower and property.",
    ],
    "sections": [
        {
            "h2": "Home loans in Flushing and Astoria, Queens",
            "body": [
                (
                    "A Flushing home loan search usually starts with the building, not a "
                    "single product name. Flushing has 1–4 unit houses, mixed-use and "
                    "small apartment buildings, condos, and co-ops. A purchase mortgage, a "
                    "refinance, or a HELOC has to match occupancy, unit count, and any "
                    "co-op or condo rules. Self-employed owners and investors are common "
                    "on these files, so documentation can include tax returns, bank "
                    "statements, or rental cash flow, depending on the program."
                ),
                (
                    [
                        "Astoria, Queens mortgage, refinance, and HELOC reviews follow the "
                        "same first facts: whether the property is a two-family or small "
                        "apartment house, a condo, or a co-op, and whether the owner lives "
                        "there. Neighborhood detail for Flushing, Astoria, and the rest of "
                        "the borough is on the Queens market page. There is no single loan "
                        "that fits every Flushing or Astoria file. Eligibility depends on "
                        "the borrower and the property.",
                    ]
                ),
            ],
        },
    ],
    "faqs": [
        {
            "q": "What home loan options can be reviewed in Flushing, Queens?",
            "a": (
                "Flushing files may include a purchase mortgage, a refinance, or a HELOC "
                "on an eligible 1–4 unit home, condo, or co-op. Self-employed and investor "
                "documentation can differ from a W-2 primary-residence file. The Queens "
                "market page covers Flushing housing and financing in more detail. Terms "
                "depend on borrower and property eligibility."
            ),
        },
        {
            "q": "Does this markets hub cover Astoria, Queens mortgages?",
            "a": (
                "Yes. Astoria, Queens mortgage, refinance, and HELOC questions are covered "
                "here and on the Queens market page. Astoria two-families, condos, and "
                "co-ops are different collateral types, so occupancy and building rules "
                "come before a product is discussed."
            ),
        },
    ],
    "neighborhood_lead": [
        a("Crown Heights", "/brooklyn/crown-heights-heloc"),
        " and Prospect Lefferts Gardens, ",
        a("Borough Park", "/brooklyn/borough-park-self-employed-mortgage"),
        " and Midwood, ",
        a("Park Slope", "/brooklyn/park-slope-dscr-loans"),
        ", ",
        a("Williamsburg", "/brooklyn/williamsburg-investment-property-heloc"),
        " and Greenpoint, ",
        a("Bed-Stuy", "/brooklyn/bed-stuy-brownstone-heloc"),
        ", and ",
        a("East Flatbush", "/brooklyn/east-flatbush-home-equity"),
        " and Flatbush.",
    ],
    "product_lead": [
        "The four Brooklyn product hubs that sit with the neighborhood set: a ",
        a("Brooklyn HELOC", "/brooklyn/heloc"),
        ", ",
        a("Brooklyn DSCR loans", "/brooklyn/dscr-loans"),
        ", ",
        a("self-employed mortgages", "/brooklyn/self-employed-mortgages"),
        ", and an ",
        a("investment-property HELOC", "/brooklyn/investment-property-heloc"),
        ".",
    ],
}

MARKETS: dict[str, dict] = {
    "queens-ny": {
        "slug": "queens-ny",
        "path": "/markets/queens-ny",
        "nav_label": "Queens, NY",
        "hub_blurb": (
            "Queens home loans, apartment loans, cash-out HELOC options, and 1099 Non-QM "
            "reviews for Flushing, Astoria, Forest Hills, Long Island City, Kew Gardens, and Bayside."
        ),
        "title": "Queens Home Loans, Apartment Loans & Cash-Out HELOC | HomeWorth",
        "description": (
            "Queens home loan, apartment loan, cash-out HELOC, and mortgage context for "
            "Flushing, Astoria, Forest Hills, Long Island City, Kew Gardens, and Bayside, "
            "including 1–4 unit homes, co-ops, condos, and self-employed or 1099 Non-QM reviews."
        ),
        "h1": "Queens home loans, apartment financing, and HELOC options in Flushing and Astoria",
        "eyebrow": "Queens, NY · HomeWorth",
        "kicker": "Flushing · Astoria · apartment loans · cash-out HELOC · 1099 Non-QM",
        "hero_lead": (
            "Queens housing runs from Flushing and Astoria 1–4 unit homes, apartment buildings, "
            "and condos to Forest Hills co-ops and Bayside one-family houses, so a home loan, "
            "cash-out HELOC, or 1099 Non-QM review depends on the building as much as the borough."
        ),
        "glance": {
            "place": "Flushing, Astoria, Forest Hills, Long Island City, Kew Gardens, Bayside",
            "angle": "Home loan, refinance, and HELOC reviews matched to Queens housing stock",
            "property": "1–4 family houses, condos, co-ops, and investment rentals",
        },
        "intro": [
            (
                "Queens is not one collateral type. Flushing mixes 1–4 unit houses, condos, "
                "co-ops, and small apartment buildings. Astoria still has brick two-families "
                "and small apartment houses. Long Island City is heavier on condos and newer "
                "multifamily. Forest Hills and Kew Gardens mix co-ops, condos, and houses. "
                "Bayside is more one-family suburban stock inside the city line. A Flushing "
                "or Astoria mortgage, a Queens apartment loan, a cash-out HELOC, a DSCR "
                "rental loan, or a self-employed 1099 Non-QM mortgage has to match that "
                "building, the occupancy, and any co-op or condo rules."
            ),
            (
                [
                    "Many Queens owners already hold a first mortgage they want to keep. A "
                    "second-lien ",
                    a("HELOC", "/brooklyn/heloc"),
                    " can be reviewed for that goal where combined loan-to-value "
                    "and program rules allow it. Investors holding a rented two-family may look "
                    "at a ",
                    a("DSCR rental loan", "/guides/dscr-rental-property-loans-ny-nj-fl"),
                    " or an ",
                    a("investment-property HELOC", "/guides/investment-property-heloc-vacant-or-rented"),
                    " instead. ",
                    a("Self-employed", "/guides/self-employed-heloc-brooklyn-ny"),
                    " owners whose deposits do not match a W-2 may ask about ",
                    a("bank-statement and 1099 Non-QM", "/guides/bank-statement-non-qm-mortgages-ny-nj-fl"),
                    " documentation. Nearby ",
                    a("Brooklyn", "/brooklyn"),
                    " and ",
                    a("Nassau County", "/markets/nassau-county-long-island-ny"),
                    " pages cover adjacent markets.",
                ]
            ),
        ],
        "sections": [
            {
                "h2": "Flushing home loans, refinances, and HELOCs",
                "body": [
                    (
                        "A home loan in Flushing, Queens is reviewed against the property "
                        "first. One-family and 1–4 unit houses, condos, and co-ops do not "
                        "use the same document list. A purchase mortgage looks at down "
                        "payment, income, credit, and the building. A refinance looks at "
                        "the current loan, remaining term, and whether cash-out is part of "
                        "the request. A HELOC is typically a second lien that can leave an "
                        "existing first mortgage in place when combined loan-to-value and "
                        "program rules allow it."
                    ),
                    (
                        "Self-employed Flushing owners may ask about bank-statement or "
                        "other Non-QM documentation when tax returns do not show full cash "
                        "flow. Investors holding a rented Flushing house or condo may look "
                        "at a DSCR rental loan or an investment-property HELOC instead of "
                        "an owner-occupied product. Co-op boards and condo associations can "
                        "limit junior liens or investor occupancy. Those rules are part of "
                        "the file."
                    ),
                ],
            },
            {
                "h2": "Queens multi-family and apartment loans",
                "body": [
                    (
                        "Queens apartment loans cover more than one building type. A 2–4 unit "
                        "house, a small apartment building that still fits 1–4 unit programs, "
                        "and a condo or co-op apartment are different files. Flushing and "
                        "Astoria both have mixed owner-plus-rental buildings, so occupancy, "
                        "unit count, and any co-op or condo rules come before a purchase, "
                        "refinance, HELOC, or DSCR path is discussed."
                    ),
                ],
            },
            {
                "h2": "Queens cash-out HELOC options",
                "body": [
                    (
                        [
                            "Queens owners asking about a cash-out HELOC usually want "
                            "equity without automatically replacing the first mortgage. "
                            "A revolving HELOC is typically a second lien. A ",
                            a("cash-out refinance", "/guides/heloc-vs-cash-out-refinance-brooklyn"),
                            " replaces the first loan and its rate. Flushing, Astoria, and "
                            "Bayside owners often compare those two structures after remaining "
                            "equity, occupancy, and building rules are known.",
                        ]
                    ),
                ],
            },
            {
                "h2": "Queens self-employed and 1099 Non-QM mortgages",
                "body": [
                    (
                        "A Queens self-employed or 1099 Non-QM mortgage is usually a file "
                        "whose tax returns do not show full cash flow. "
                        "Bank-statement or other Non-QM documentation may be reviewed where "
                        "eligible. Credit, equity, occupancy, and the property still have to "
                        "meet the program. This is a documentation path, not a skip of "
                        "underwriting."
                    ),
                ],
            },
            {
                "h2": "Astoria, Queens mortgage, refinance, and HELOC reviews",
                "body": [
                    (
                        "An Astoria, Queens mortgage file often involves a two-family, a "
                        "small apartment house, a condo, or a co-op. Owner occupancy, mixed "
                        "owner-plus-rental use, and fully rented investment occupancy are "
                        "different reviews. A refinance can replace the first mortgage. A "
                        "HELOC can be reviewed when the owner wants to keep the first loan "
                        "and remaining equity supports a second lien."
                    ),
                    (
                        "Astoria investors and self-employed owners should say how rent is "
                        "collected and how income is documented. Unit count, leases, and "
                        "building rules decide whether a conventional, Non-QM, DSCR, or "
                        "HELOC path can even be discussed. Financing options and terms "
                        "depend on borrower and property eligibility."
                    ),
                ],
            },
        ],
        "scenarios_heading": "Queens situations that change the financing review",
        "scenarios": [
            {
                "title": "Flushing or Astoria 1–4 family, first mortgage kept",
                "body": (
                    "A Flushing or Astoria two-family or three-family owner may live in one "
                    "unit and rent the others. Occupancy, leases, and remaining equity "
                    "decide whether an owner-occupied HELOC or an investment path is the review."
                ),
            },
            {
                "title": "Flushing, Long Island City, or Forest Hills condo or co-op",
                "body": (
                    "Condo questionnaires, co-op board rules, and warrantability can limit "
                    "which equity or refinance products are even available. The building "
                    "package is part of the file, not an afterthought."
                ),
            },
            {
                "title": "Bayside one-family house used as a primary residence",
                "body": (
                    [
                        "A detached or attached house in Bayside is closer to suburban collateral. "
                        "Owners often compare a HELOC that leaves the first mortgage in place "
                        "with a ",
                        a("cash-out refinance", "/guides/heloc-vs-cash-out-refinance-brooklyn"),
                        " that would replace the first-lien rate.",
                    ]
                ),
            },
        ],
        "how_heading": "How a Queens equity or mortgage review usually starts",
        "how_intro": (
            "The first facts are the neighborhood, the building type, occupancy, and whether "
            "the first mortgage should stay."
        ),
        "how_steps": [
            {
                "title": "Name the Queens neighborhood and building",
                "body": "Flushing condo, Astoria two-family, LIC condo, Forest Hills co-op, or Bayside house: the collateral type comes first.",
            },
            {
                "title": "Say whether anyone lives there",
                "body": "Primary, mixed owner-plus-rental, fully rented, or vacant occupancy changes the product path.",
            },
            {
                "title": "Match income documents to how the owner is paid",
                "body": "W-2, tax returns, bank statements, or rental cash flow are different qualifying methods.",
            },
            {
                "title": "Open HomeWorth with the address",
                "body": "The equity check starts with value and the current loan. Product fit is reviewed after those facts.",
            },
        ],
        "faqs": [
            {
                "q": "Can a Queens owner review a HELOC without refinancing the first mortgage?",
                "a": (
                    "A HELOC is typically a second lien, so the first mortgage can remain "
                    "when combined loan-to-value, credit, occupancy, and property type meet "
                    "program rules. Co-op and some condo buildings may restrict junior liens."
                ),
            },
            {
                "q": "Do Astoria two-families and Bayside houses use the same equity products?",
                "a": (
                    "Not always. Unit count, owner occupancy, and whether any unit is rented "
                    "change the review. A Bayside primary residence and an Astoria investment "
                    "two-family are different files."
                ),
            },
            {
                "q": "What home loan, refinance, or HELOC options apply in Flushing, Queens?",
                "a": (
                    "A Flushing home loan review starts with the building: 1–4 unit house, "
                    "condo, co-op, or small apartment property. Purchase, refinance, and "
                    "HELOC paths are different structures. Self-employed and investor files "
                    "may use bank statements, rental cash flow, or other allowed documents. "
                    "Co-op and condo rules can limit junior liens. Eligibility depends on "
                    "the borrower and the property."
                ),
            },
            {
                "q": "How does an Astoria, Queens mortgage, refinance, or HELOC review work?",
                "a": (
                    "An Astoria Queens mortgage review looks at occupancy, unit count, and "
                    "whether the building is a house, condo, or co-op. A refinance replaces "
                    "the first mortgage. A HELOC is typically a second lien that can leave "
                    "the first loan in place when program rules allow it. Investor and "
                    "self-employed documentation is reviewed separately from a W-2 "
                    "primary-residence file."
                ),
            },
            {
                "q": "Are DSCR loans used on Queens rental property?",
                "a": (
                    "DSCR loans may be reviewed on eligible 1–4 unit Queens rentals, "
                    "qualifying mainly on rent rather than personal tax returns. Condo and "
                    "lease rules still apply."
                ),
            },
            {
                "q": "Can a self-employed Queens borrower use bank statements?",
                "a": (
                    "Some Non-QM programs use 12 or 24 months of personal or business bank "
                    "statements, where eligible. Credit, equity, and property requirements "
                    "still apply."
                ),
            },
            {
                "q": "Does HomeWorth cover Flushing, Long Island City, and Forest Hills as well as Bayside?",
                "a": (
                    "Yes. This Queens page covers Flushing, Astoria, Forest Hills, Long Island "
                    "City, Kew Gardens, and Bayside. Financing options and terms depend on "
                    "borrower and property eligibility."
                ),
            },
        ],
        "related_guides": [
            "/guides/self-employed-heloc-brooklyn-ny",
            "/guides/dscr-rental-property-loans-ny-nj-fl",
            "/guides/heloc-vs-cash-out-refinance-brooklyn",
            "/guides/bank-statement-non-qm-mortgages-ny-nj-fl",
        ],
        "related_markets": [
            "/brooklyn",
            "/markets/nassau-county-long-island-ny",
            "/brooklyn/heloc",
        ],
        "cta_copy": (
            "Open HomeWorth with the Queens address, or call to talk through building type, "
            "occupancy, and whether the first mortgage should stay in place."
        ),
        "start_source": "geo-queens",
        "service_type": "Queens home equity and mortgage guidance",
        "area_served": [
            {"@type": "City", "name": "Queens", "containedInPlace": {"@type": "State", "name": "New York"}},
            {"@type": "Place", "name": "Flushing, Queens, NY"},
            {"@type": "Place", "name": "Astoria, Queens, NY"},
            {"@type": "Place", "name": "Forest Hills, Queens, NY"},
            {"@type": "Place", "name": "Long Island City, Queens, NY"},
            {"@type": "Place", "name": "Kew Gardens, Queens, NY"},
            {"@type": "Place", "name": "Bayside, Queens, NY"},
        ],
    },
    "nassau-county-long-island-ny": {
        "slug": "nassau-county-long-island-ny",
        "path": "/markets/nassau-county-long-island-ny",
        "nav_label": "Nassau County & Long Island, NY",
        "hub_blurb": (
            "Long Island home equity and HELOC options for Hicksville, the Five Towns, "
            "Great Neck, Plainview, and Syosset."
        ),
        "title": "Long Island Home Equity & HELOC Options | Nassau County | HomeWorth",
        "description": (
            "Long Island home equity and HELOC options in Nassau County, including how "
            "owners review remaining equity, a second-lien line, and how buyers review a "
            "$1 million house: down payment, conforming versus jumbo limits, property "
            "taxes, and bank-statement options."
        ),
        "h1": "Long Island home equity and HELOC options from Nassau County to the Five Towns",
        "eyebrow": "Nassau County · Long Island · HomeWorth",
        "kicker": "Long Island home equity · HELOC · Hicksville · Five Towns · Great Neck",
        "hero_lead": (
            "Long Island home equity reviews in Nassau County usually start with a one-family "
            "suburban house, a long-held first mortgage, and whether a HELOC can sit behind "
            "that loan. Higher-value pockets sit in Great Neck and the Five Towns, with more "
            "mid-island houses in Hicksville, Plainview, and Syosset."
        ),
        "glance": {
            "place": "Hicksville, Five Towns, Great Neck, Plainview, Syosset",
            "angle": "Keep a suburban first mortgage or document self-employed income",
            "property": "One-family houses, some 1–4 family and investment homes",
        },
        "intro": [
            (
                [
                    "Long Island home equity questions often start with a long-held first "
                    "mortgage, a one-family house, and equity built through paydown and "
                    "appreciation. The common question is whether to open a ",
                    a("HELOC", "/brooklyn/heloc"),
                    " behind that loan or to replace the "
                    "first mortgage with a ",
                    a("cash-out refinance", "/guides/heloc-vs-cash-out-refinance-brooklyn"),
                    ". Rate, remaining term, and the "
                    "cash need decide which Long Island HELOC or refinance structure is worth reviewing.",
                ]
            ),
            (
                "Hicksville is also the licensed office location for Meadowbrook Financial "
                "Mortgage Bankers Corp. at 110 Stewart Ave. Great Neck and the Five Towns "
                "include higher-value houses and a large self-employed owner base. Plainview "
                "and Syosset are typical mid-island suburban files. Investment homes exist "
                "across the county, but most conversations start as primary-residence equity."
            ),
        ],
        "sections": [
            {
                "h2": "How can I afford a $1 million house in Nassau County?",
                "body": [
                    (
                        "Affording a $1 million house in Nassau County depends on income, "
                        "debts, credit, cash reserves, the down payment, and the full monthly "
                        "housing payment. That payment is principal and interest plus Nassau "
                        "school, town, and county property taxes and homeowners insurance. "
                        "Taxes vary by district, so two houses at the same price can have "
                        "different monthly costs."
                    ),
                    (
                        "Down payment and loan-to-value set the loan amount. On a $1,000,000 "
                        "purchase, 20% down is $200,000 and an $800,000 loan at 80% LTV. "
                        "10% down is $100,000 and a $900,000 loan at 90% LTV. Some programs "
                        "allow a smaller down payment, often with mortgage insurance when LTV "
                        "is above 80%. Cash to close also includes transfer taxes, title, and "
                        "lender fees. These figures are illustrations, not quotes."
                    ),
                    (
                        "Jumbo versus conforming is based on the loan amount, not the purchase "
                        "price. Nassau County is a high-cost area. FHFA's 2027 one-unit "
                        "conforming loan limit for Nassau County is $1,224,750. A $1 million "
                        "house with a typical down payment is often still a conforming loan "
                        "when the amount borrowed stays at or below the county limit. A loan "
                        "above that limit is a jumbo loan, which usually has its own credit, "
                        "reserve, and down-payment rules. Limits are published each year."
                    ),
                    (
                        "A useful monthly estimate adds principal, interest, the current "
                        "Nassau tax bill, insurance, and mortgage insurance if the down "
                        "payment is under 20%. Ask for the tax bill, any exemptions, and "
                        "insurance quotes before treating a payment as realistic. This page "
                        "does not quote rates."
                    ),
                    (
                        [
                            "Move-up buyers sometimes use equity in a current home. A ",
                            a("HELOC", "/brooklyn/heloc"),
                            " on the current house may help fund a down payment or reserves "
                            "when combined loan-to-value and occupancy rules allow it. Bridge "
                            "financing is a short-term loan used when the next purchase closes "
                            "before the current house sells. Both structures have qualification, "
                            "lien, and timing rules.",
                        ]
                    ),
                    (
                        [
                            "Self-employed buyers whose tax returns understate cash flow may "
                            "ask about ",
                            a("bank-statement or Non-QM", "/guides/bank-statement-non-qm-mortgages-ny-nj-fl"),
                            " documentation. Alternative documents change how income is read. "
                            "Credit, down payment, reserves, and the property still have to "
                            "meet the program.",
                        ]
                    ),
                ],
            },
        ],
        "scenarios_heading": "Nassau and Long Island files that show up often",
        "scenarios": [
            {
                "title": "Hicksville, Plainview, or Syosset one-family, first mortgage kept",
                "body": (
                    "A household may want renovation funds or reserves without rewriting a "
                    "first mortgage originated when rates were lower. A HELOC is the "
                    "structure usually reviewed for that goal, subject to eligibility."
                ),
            },
            {
                "title": "Great Neck or Five Towns self-employed owner",
                "body": (
                    [
                        "Tax returns may understate cash flow. A ",
                        a("bank-statement", "/guides/bank-statement-non-qm-mortgages-ny-nj-fl"),
                        " or other "
                        "Non-QM review, or a ",
                        a("self-employed HELOC", "/guides/self-employed-heloc-brooklyn-ny"),
                        ", may be discussed where the "
                        "program accepts that documentation. Brooklyn documentation context is on the ",
                        a("self-employed mortgages", "/brooklyn/self-employed-mortgages"),
                        " hub.",
                    ]
                ),
            },
            {
                "title": "Long Island investment or two-family house",
                "body": (
                    [
                        "A rented or vacant investment house is underwritten differently from "
                        "a primary residence. ",
                        a("DSCR", "/guides/dscr-rental-property-loans-ny-nj-fl"),
                        " first-lien loans and ",
                        a("investment-property HELOCs", "/guides/investment-property-heloc-vacant-or-rented"),
                        " are separate products. Nearby ",
                        a("Queens", "/markets/queens-ny"),
                        " and ",
                        a("Brooklyn", "/brooklyn"),
                        " pages cover city rental stock.",
                    ]
                ),
            },
        ],
        "how_heading": "How a Nassau County equity review usually starts",
        "how_intro": "Town, occupancy, current first-mortgage rate, and income documents come before product talk.",
        "how_steps": [
            {
                "title": "Identify the town and the house",
                "body": "Hicksville, Great Neck, Five Towns, Plainview, or Syosset, and whether the house is one-family or 1–4 family.",
            },
            {
                "title": "Note the current first-mortgage rate and balance",
                "body": "Those two facts drive the HELOC versus cash-out comparison.",
            },
            {
                "title": "Match documentation to the borrower",
                "body": "W-2, tax returns, or bank statements, depending on how income is earned and what the program allows.",
            },
            {
                "title": "Start the HomeWorth equity check",
                "body": "The address opens estimated value and the current loan picture before a product conversation.",
            },
        ],
        "faqs": [
            {
                "q": "Can a Nassau County owner tap equity without replacing a low first-mortgage rate?",
                "a": (
                    "A second-lien HELOC is the structure usually reviewed for that goal, "
                    "where combined loan-to-value, credit, occupancy, and property type meet "
                    "program rules. A cash-out refinance would replace the first-lien rate."
                ),
            },
            {
                "q": "Does HomeWorth cover Hicksville, Great Neck, and the Five Towns?",
                "a": (
                    "Yes. This page covers Hicksville, the Five Towns, Great Neck, Plainview, "
                    "and Syosset. Financing options and terms depend on borrower and property "
                    "eligibility."
                ),
            },
            {
                "q": "Are bank-statement mortgages used by self-employed Long Island owners?",
                "a": (
                    "Some Non-QM programs use 12 or 24 months of bank statements, where "
                    "eligible, when tax returns do not show full cash flow. That path is "
                    "not available on every file."
                ),
            },
            {
                "q": "Where is the mortgage office for these Long Island conversations?",
                "a": (
                    "Zalman Chayo is a Mortgage Loan Originator with Meadowbrook Financial "
                    "Mortgage Bankers Corp. The office address is 110 Stewart Ave, "
                    "Hicksville, NY 11801. Phone (917) 499-9599."
                ),
            },
            {
                "q": "How can I afford a $1 million house in Nassau County?",
                "a": (
                    "Start with the down payment, the loan amount, and the full monthly "
                    "payment, including Nassau County property taxes and insurance. A $1 "
                    "million price is not automatically a jumbo loan: conforming versus jumbo "
                    "depends on whether the borrowed amount is within Nassau's high-cost "
                    "conforming limit. Move-up buyers may review a HELOC or bridge loan "
                    "against current-home equity. Self-employed buyers may review "
                    "bank-statement or Non-QM documentation. Eligibility depends on the "
                    "borrower and the property."
                ),
            },
            {
                "q": "Can a rented Long Island house be reviewed for a HELOC or DSCR loan?",
                "a": (
                    "Investment occupancy can be reviewed where the program accepts it. A "
                    "DSCR loan looks mainly at rent. An investment HELOC is usually a second "
                    "lien behind an existing investor first mortgage."
                ),
            },
        ],
        "related_guides": [
            "/guides/heloc-vs-cash-out-refinance-brooklyn",
            "/guides/bank-statement-non-qm-mortgages-ny-nj-fl",
            "/guides/self-employed-heloc-brooklyn-ny",
        ],
        "related_markets": [
            "/markets/queens-ny",
            "/brooklyn",
            "/guides",
        ],
        "cta_copy": (
            "Open HomeWorth with the Nassau or Long Island address, or call to talk through "
            "the first-mortgage rate, occupancy, and income documents."
        ),
        "start_source": "geo-nassau",
        "service_type": "Nassau County and Long Island home equity guidance",
        "area_served": [
            {"@type": "AdministrativeArea", "name": "Nassau County, New York"},
            {"@type": "Place", "name": "Hicksville, NY"},
            {"@type": "Place", "name": "Five Towns, NY"},
            {"@type": "Place", "name": "Great Neck, NY"},
            {"@type": "Place", "name": "Plainview, NY"},
            {"@type": "Place", "name": "Syosset, NY"},
        ],
    },
    "northern-new-jersey": {
        "slug": "northern-new-jersey",
        "path": "/markets/northern-new-jersey",
        "nav_label": "Northern New Jersey",
        "hub_blurb": (
            "Bergen County, Teaneck, Englewood, Hackensack, Jersey City, Hoboken, and "
            "Union County home equity and investor context."
        ),
        "title": "Northern New Jersey Home Equity, HELOC & DSCR Guide | HomeWorth",
        "description": (
            "Northern New Jersey home equity and financing context for Bergen County, "
            "Teaneck, Englewood, Hackensack, Jersey City, Hoboken, and Union County."
        ),
        "h1": "Northern New Jersey home equity from Bergen County to Jersey City",
        "eyebrow": "Northern New Jersey · HomeWorth",
        "kicker": "Bergen · Teaneck · Englewood · Hackensack · Jersey City · Hoboken · Union County",
        "hero_lead": (
            "Northern New Jersey mixes Bergen County houses, Hudson County condos, and "
            "Union County suburban stock, so equity and investor loans follow the town "
            "and the building, not a single statewide template."
        ),
        "glance": {
            "place": "Bergen County, Jersey City, Hoboken, Union County",
            "angle": "Primary-residence equity and investor DSCR or HELOC reviews",
            "property": "Houses, 1–4 family homes, condos, and investment rentals",
        },
        "intro": [
            (
                "Bergen County towns such as Teaneck, Englewood, and Hackensack include "
                "one-family houses, two-families, and a large self-employed owner base. "
                "Jersey City and Hoboken are condo-heavy, with investor units and primary "
                "residences in the same buildings. Union County is closer to suburban New "
                "Jersey house stock. A HELOC on a Teaneck house is a different file from a "
                "DSCR loan on a Jersey City condo."
            ),
            (
                [
                    "New Jersey licensing, condo documents, flood or insurance facts, and "
                    "occupancy all sit on the file. Owners who want to keep a first-mortgage "
                    "rate look at a second-lien ",
                    a("HELOC", "/brooklyn/heloc"),
                    " where the building allows junior liens. "
                    "Investors qualifying on rent look at ",
                    a("DSCR rental property loans", "/guides/dscr-rental-property-loans-ny-nj-fl"),
                    ". Self-employed buyers look at ",
                    a("bank-statement", "/guides/bank-statement-non-qm-mortgages-ny-nj-fl"),
                    " or other Non-QM documentation. Nearby ",
                    a("Queens", "/markets/queens-ny"),
                    " and ",
                    a("Brooklyn", "/brooklyn"),
                    " pages cover the New York side of the same questions.",
                ]
            ),
        ],
        "scenarios_heading": "Northern New Jersey situations that change the product",
        "scenarios": [
            {
                "title": "Teaneck, Englewood, or Hackensack house or two-family",
                "body": (
                    "Primary-residence equity, mixed occupancy, or a fully rented "
                    "two-family each point to a different HELOC or investor review. "
                    "Self-employed income is common in these towns."
                ),
            },
            {
                "title": "Jersey City or Hoboken condo",
                "body": (
                    "Warrantability, HOA dues, investor concentration, and whether the "
                    "unit is rented decide whether a HELOC, a DSCR loan, or a conventional "
                    "path can even be discussed."
                ),
            },
            {
                "title": "Union County suburban primary residence",
                "body": (
                    [
                        "A one-family house with a first mortgage the owner wants to keep is "
                        "often a ",
                        a("HELOC versus cash-out", "/guides/heloc-vs-cash-out-refinance-brooklyn"),
                        " comparison, similar to other suburban "
                        "Northeast files.",
                    ]
                ),
            },
        ],
        "how_heading": "How a Northern New Jersey review usually starts",
        "how_intro": "Town, building type, occupancy, and whether the unit is a condo come first.",
        "how_steps": [
            {
                "title": "Name the town and building",
                "body": "Bergen house, Hudson condo, or Union County suburban home: collateral type sets the document list.",
            },
            {
                "title": "State occupancy and rent",
                "body": [
                    "Primary, rented, or vacant. DSCR and ",
                    a("investment HELOC", "/guides/investment-property-heloc-vacant-or-rented"),
                    " reviews need the lease picture.",
                ],
            },
            {
                "title": "Match income method",
                "body": "W-2, bank statements, or rental cash flow, depending on the borrower and the program.",
            },
            {
                "title": "Open HomeWorth with the New Jersey address",
                "body": "Estimated value and the current loan come first. Product fit follows eligibility.",
            },
        ],
        "faqs": [
            {
                "q": "Can a Northern New Jersey owner review a HELOC on a Bergen County house?",
                "a": (
                    "A HELOC may be reviewed as a second lien where combined loan-to-value, "
                    "credit, occupancy, and property type meet program rules. Condo and "
                    "some townhouse associations can restrict junior liens."
                ),
            },
            {
                "q": "Are DSCR loans used on Jersey City or Hoboken rentals?",
                "a": (
                    "DSCR loans may be reviewed on eligible investment condos or 1–4 unit "
                    "rentals, qualifying mainly on rent. Warrantability, HOA rules, and "
                    "lease status still apply."
                ),
            },
            {
                "q": "Does this page cover Teaneck, Englewood, Hackensack, and Union County?",
                "a": (
                    "Yes. This Northern New Jersey page covers Bergen County, Teaneck, "
                    "Englewood, Hackensack, Jersey City, Hoboken, and Union County."
                ),
            },
            {
                "q": "Can a self-employed New Jersey borrower use bank statements?",
                "a": (
                    "Some Non-QM programs use 12 or 24 months of personal or business bank "
                    "statements, where eligible. Credit and property requirements still apply."
                ),
            },
            {
                "q": "Is Northern New Jersey financing the same as a New York HELOC file?",
                "a": (
                    "The product names can be similar. State licensing, taxes, insurance, "
                    "and condo rules differ. Each file is reviewed on its own property and "
                    "borrower facts."
                ),
            },
        ],
        "related_guides": [
            "/guides/dscr-rental-property-loans-ny-nj-fl",
            "/guides/bank-statement-non-qm-mortgages-ny-nj-fl",
            "/guides/investment-property-heloc-vacant-or-rented",
        ],
        "related_markets": [
            "/markets/queens-ny",
            "/brooklyn",
            "/guides",
        ],
        "cta_copy": (
            "Open HomeWorth with the Northern New Jersey address, or call to talk through "
            "condo versus house rules, occupancy, and income documents."
        ),
        "start_source": "geo-northern-nj",
        "service_type": "Northern New Jersey home equity and mortgage guidance",
        "area_served": [
            {"@type": "State", "name": "New Jersey"},
            {"@type": "AdministrativeArea", "name": "Bergen County, New Jersey"},
            {"@type": "Place", "name": "Teaneck, NJ"},
            {"@type": "Place", "name": "Englewood, NJ"},
            {"@type": "Place", "name": "Hackensack, NJ"},
            {"@type": "City", "name": "Jersey City"},
            {"@type": "City", "name": "Hoboken"},
            {"@type": "AdministrativeArea", "name": "Union County, New Jersey"},
        ],
    },
    "south-florida": {
        "slug": "south-florida",
        "path": "/markets/south-florida",
        "nav_label": "South Florida",
        "hub_blurb": (
            "Condo, coastal, and suburban equity context for Miami Beach, Surfside, "
            "Bal Harbour, Aventura, Hollywood, and Boca Raton."
        ),
        "title": "South Florida Home Equity, Condo & Investor Guide | HomeWorth",
        "description": (
            "South Florida home equity and financing context for Miami Beach, Surfside, "
            "Bal Harbour, Aventura, Hollywood, and Boca Raton."
        ),
        "h1": "South Florida home equity from Miami Beach to Boca Raton",
        "eyebrow": "South Florida · HomeWorth",
        "kicker": "Miami Beach · Surfside · Bal Harbour · Aventura · Hollywood · Boca Raton",
        "hero_lead": (
            "South Florida files are often condos, coastal insurance, and investor or "
            "second-home occupancy, which is a different equity conversation from a "
            "Northeast one-family house."
        ),
        "glance": {
            "place": "Miami Beach, Surfside, Bal Harbour, Aventura, Hollywood, Boca Raton",
            "angle": "Condo equity, investor occupancy, and second-home financing",
            "property": "Condos, townhouses, and eligible houses",
        },
        "intro": [
            (
                "Miami Beach, Surfside, and Bal Harbour are condo- and coastal-insurance "
                "markets. Aventura mixes high-rise condos with nearby houses. Hollywood "
                "and Boca Raton add more suburban and townhouse stock. Association budgets, "
                "special assessments, wind and flood insurance, and investor concentration "
                "can decide whether a HELOC, a cash-out refinance, or a DSCR loan is even "
                "available on a given building."
            ),
            (
                [
                    "Some owners live in the unit. Others hold it as a rental, a seasonal "
                    "home, or a vacant investment. Occupancy has to be stated plainly. A "
                    "primary-residence HELOC, a ",
                    a("Florida investment property HELOC", "/guides/investment-property-heloc-vacant-or-rented"),
                    ", and a ",
                    a("DSCR", "/guides/dscr-rental-property-loans-ny-nj-fl"),
                    " first "
                    "mortgage are three different reviews. Florida licensing and program rules "
                    "also apply. ",
                    a("Central Florida", "/markets/central-florida"),
                    " covers Orlando and Tampa Bay housing.",
                ]
            ),
        ],
        "scenarios_heading": "South Florida files that need a local reading",
        "scenarios": [
            {
                "title": "Miami Beach, Surfside, or Bal Harbour condo",
                "body": (
                    "Building financials, assessments, insurance, and whether the unit is "
                    "owner-occupied or rented sit at the center of the file. Junior liens "
                    "are not accepted in every association."
                ),
            },
            {
                "title": "Aventura condo or nearby house held as a rental",
                "body": (
                    [
                        "Investor occupancy may point to a DSCR first mortgage or an "
                        "investment-property HELOC, depending on whether a first loan is "
                        "already in place. Brooklyn investor context is on the ",
                        a("investment-property HELOC hub", "/brooklyn/investment-property-heloc"),
                        ".",
                    ]
                ),
            },
            {
                "title": "Hollywood or Boca Raton house or townhouse",
                "body": (
                    [
                        "A primary residence with equity may compare a HELOC that leaves the "
                        "first mortgage in place with a ",
                        a("cash-out refinance", "/guides/heloc-vs-cash-out-refinance-brooklyn"),
                        ". Insurance and "
                        "property type still matter.",
                    ]
                ),
            },
        ],
        "how_heading": "How a South Florida equity review usually starts",
        "how_intro": "Building type, occupancy, insurance, and association rules come before product names.",
        "how_steps": [
            {
                "title": "Identify the city and the building",
                "body": "Miami Beach condo, Aventura high-rise, or Boca house: collateral and association rules differ.",
            },
            {
                "title": "State occupancy",
                "body": "Primary, second home, rented, or vacant. Each occupancy has its own program limits.",
            },
            {
                "title": "Collect association and insurance facts",
                "body": "Condo questionnaires, assessments, wind, and flood coverage often decide product availability.",
            },
            {
                "title": "Start with the HomeWorth address check",
                "body": "Estimated value and the current loan open the conversation. Eligibility is decided on the full file.",
            },
        ],
        "faqs": [
            {
                "q": "Can a South Florida condo owner review a HELOC?",
                "a": (
                    "Some programs allow condo HELOCs where the association, combined "
                    "loan-to-value, occupancy, and insurance meet program rules. Not every "
                    "Miami Beach or Aventura building accepts a junior lien."
                ),
            },
            {
                "q": "Are DSCR loans used on Miami, Hollywood, or Boca Raton rentals?",
                "a": (
                    "DSCR loans may be reviewed on eligible investment condos or houses, "
                    "qualifying mainly on rent. Association, insurance, and lease rules "
                    "still apply."
                ),
            },
            {
                "q": "Does this page cover Surfside, Bal Harbour, and Boca Raton?",
                "a": (
                    "Yes. This South Florida page covers Miami Beach, Surfside, Bal Harbour, "
                    "Aventura, Hollywood, and Boca Raton."
                ),
            },
            {
                "q": "Does vacant or seasonal occupancy change a Florida equity review?",
                "a": (
                    "Yes. Vacant, seasonal, second-home, and rented occupancy are different "
                    "facts. Insurance and program rules often change with occupancy."
                ),
            },
            {
                "q": "Is South Florida financing reviewed the same way as a New York HELOC?",
                "a": (
                    "Product names can overlap. Condo documents, coastal insurance, and "
                    "Florida licensing make the file different. Eligibility is decided on "
                    "the property and the borrower."
                ),
            },
        ],
        "related_guides": [
            "/guides/investment-property-heloc-vacant-or-rented",
            "/guides/dscr-rental-property-loans-ny-nj-fl",
            "/guides/heloc-vs-cash-out-refinance-brooklyn",
        ],
        "related_markets": [
            "/markets/central-florida",
            "/guides",
            "/markets",
        ],
        "cta_copy": (
            "Open HomeWorth with the South Florida address, or call to talk through condo "
            "rules, occupancy, insurance, and whether a first mortgage is already in place."
        ),
        "start_source": "geo-south-florida",
        "service_type": "South Florida home equity and mortgage guidance",
        "area_served": [
            {"@type": "Place", "name": "South Florida"},
            {"@type": "City", "name": "Miami Beach"},
            {"@type": "Place", "name": "Surfside, FL"},
            {"@type": "Place", "name": "Bal Harbour, FL"},
            {"@type": "City", "name": "Aventura"},
            {"@type": "City", "name": "Hollywood"},
            {"@type": "City", "name": "Boca Raton"},
        ],
    },
    "central-florida": {
        "slug": "central-florida",
        "path": "/markets/central-florida",
        "nav_label": "Central Florida",
        "hub_blurb": (
            "Orlando, Winter Park, Kissimmee, and Tampa Bay equity, rental, and "
            "second-home financing context."
        ),
        "title": "Central Florida Home Equity, DSCR & HELOC Guide | HomeWorth",
        "description": (
            "Central Florida home equity and financing context for Orlando, Winter Park, "
            "Kissimmee, and Tampa Bay, including rentals and second homes."
        ),
        "h1": "Central Florida home equity for Orlando, Winter Park, Kissimmee, and Tampa Bay",
        "eyebrow": "Central Florida · HomeWorth",
        "kicker": "Orlando · Winter Park · Kissimmee · Tampa Bay",
        "hero_lead": (
            "Central Florida mixes primary-residence suburbs, Winter Park houses, "
            "Kissimmee short-term or long-term rentals, and Tampa Bay investor stock, "
            "so occupancy drives the loan path."
        ),
        "glance": {
            "place": "Orlando, Winter Park, Kissimmee, Tampa Bay",
            "angle": "Primary equity, long-term rentals, and investor occupancy",
            "property": "Houses, townhouses, condos, and 1–4 unit rentals",
        },
        "intro": [
            (
                "Orlando and Tampa Bay include a large share of single-family rentals and "
                "primary-residence subdivisions. Winter Park is a higher-value pocket with "
                "more established houses. Kissimmee has both long-term rentals and "
                "short-term or vacation occupancy near the theme-park corridor. A DSCR "
                "program written for a long-term lease may treat short-term rental income "
                "differently, or not accept it."
            ),
            (
                [
                    "Owners who live in the house may compare a HELOC with a ",
                    a("cash-out refinance", "/guides/heloc-vs-cash-out-refinance-brooklyn"),
                    ". Investors who already have a first mortgage may look at a ",
                    a("non-owner-occupied investment property HELOC", "/guides/investment-property-heloc-vacant-or-rented"),
                    ". Investors buying or replacing a first loan may "
                    "look at ",
                    a("DSCR rental property loans", "/guides/dscr-rental-property-loans-ny-nj-fl"),
                    ". Vacant homes, HOA rules, and insurance still sit on the file. ",
                    a("South Florida", "/markets/south-florida"),
                    " covers coastal condo files. Self-employed owners can also review ",
                    a("bank-statement and Non-QM", "/guides/bank-statement-non-qm-mortgages-ny-nj-fl"),
                    " documentation. Brooklyn product context, including the ",
                    a("investment-property HELOC hub", "/brooklyn/investment-property-heloc"),
                    ", stays available for comparison.",
                ]
            ),
        ],
        "scenarios_heading": "Central Florida situations that change the review",
        "scenarios": [
            {
                "title": "Orlando or Tampa Bay primary residence",
                "body": (
                    "A household with equity may want renovation funds or reserves without "
                    "replacing the first mortgage. A HELOC is the structure usually "
                    "reviewed for that goal, subject to eligibility."
                ),
            },
            {
                "title": "Kissimmee or Orlando long-term rental",
                "body": (
                    "A leased investment house may be reviewed for DSCR if the first "
                    "mortgage is being placed or replaced, or for an investment HELOC if "
                    "the first loan should stay."
                ),
            },
            {
                "title": "Winter Park house or a vacant investment property",
                "body": (
                    "Higher-value primary residences and vacant investor homes are "
                    "different files. Vacancy, condition, and insurance have to be "
                    "disclosed before a product is discussed."
                ),
            },
        ],
        "how_heading": "How a Central Florida equity or investor review usually starts",
        "how_intro": "City, occupancy, lease type, and whether a first mortgage is already in place come first.",
        "how_steps": [
            {
                "title": "Name the city and occupancy",
                "body": "Orlando primary residence, Kissimmee rental, Winter Park house, or Tampa Bay investment property.",
            },
            {
                "title": "Say how rent is earned",
                "body": "Long-term lease, short-term rental, vacant, or owner-occupied. Programs do not treat those the same.",
            },
            {
                "title": "Decide whether the first mortgage should stay",
                "body": "A HELOC can leave it in place. A DSCR or cash-out loan replaces or places a first lien.",
            },
            {
                "title": "Open HomeWorth with the address",
                "body": "Estimated value and the current loan start the conversation. Eligibility follows the full file.",
            },
        ],
        "faqs": [
            {
                "q": "Can an Orlando or Tampa Bay owner review a HELOC without refinancing?",
                "a": (
                    "A HELOC is typically a second lien, so the first mortgage can remain "
                    "when combined loan-to-value, credit, occupancy, and property type meet "
                    "program rules."
                ),
            },
            {
                "q": "Are DSCR loans used on Kissimmee or Orlando rentals?",
                "a": (
                    "DSCR loans may be reviewed on eligible investment properties, "
                    "qualifying mainly on rent. Short-term rental income is not accepted "
                    "the same way on every program."
                ),
            },
            {
                "q": "Does this page cover Winter Park and Tampa Bay as well as Orlando?",
                "a": (
                    "Yes. This Central Florida page covers Orlando, Winter Park, Kissimmee, "
                    "and Tampa Bay."
                ),
            },
            {
                "q": "Can a vacant Central Florida investment home be reviewed for equity?",
                "a": (
                    "Vacancy is disclosed and can limit product options. Some programs "
                    "decline vacant investment properties. Others review them when value, "
                    "condition, and insurance meet program rules."
                ),
            },
            {
                "q": "Is Central Florida investor financing the same as a South Florida condo file?",
                "a": (
                    "Not always. Central Florida has more single-family rental stock. South "
                    "Florida has more coastal condo and association issues. Each property "
                    "is reviewed on its own facts."
                ),
            },
        ],
        "related_guides": [
            "/guides/dscr-rental-property-loans-ny-nj-fl",
            "/guides/investment-property-heloc-vacant-or-rented",
            "/guides/bank-statement-non-qm-mortgages-ny-nj-fl",
        ],
        "related_markets": [
            "/markets/south-florida",
            "/guides",
            "/markets",
        ],
        "cta_copy": (
            "Open HomeWorth with the Central Florida address, or call to talk through "
            "occupancy, lease type, and whether the first mortgage should stay in place."
        ),
        "start_source": "geo-central-florida",
        "service_type": "Central Florida home equity and mortgage guidance",
        "area_served": [
            {"@type": "Place", "name": "Central Florida"},
            {"@type": "City", "name": "Orlando"},
            {"@type": "City", "name": "Winter Park"},
            {"@type": "City", "name": "Kissimmee"},
            {"@type": "Place", "name": "Tampa Bay, FL"},
        ],
    },
}


def market_by_slug(slug: str) -> dict | None:
    return MARKETS.get(slug)


def market_paths() -> list[str]:
    return [MARKETS_HUB["path"], *[market["path"] for market in MARKETS.values()]]
