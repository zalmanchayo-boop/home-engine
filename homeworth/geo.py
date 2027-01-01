"""Brooklyn neighborhood landing-page content.

Each page is written for that area's housing stock, ZIP codes, and loan
angle. Copy is not a shared template with the neighborhood name swapped.
"""
from __future__ import annotations

from .richtext import a

SITE = "https://myhomeequitynow.com"
OFFICE_STREET = "760 Montgomery St"
OFFICE_CITY = "Brooklyn"
OFFICE_REGION = "NY"
OFFICE_POSTAL = "11213"
PHONE_DISPLAY = "917-499-9599"
PHONE_TEL = "+19174999599"

# Verified profile URLs for JSON-LD sameAs.
SAME_AS: list[str] = [
    "https://www.experience.com/reviews/zalman-12642501",
    "https://maps.app.goo.gl/QL457Dz3kj1V7xvJA?g_st=ic",
    "https://maps.app.goo.gl/QL457Dz3kj1V7xvJA",
    "https://www.linkedin.com/in/zalman-chayo-a85519167",
    "https://x.com/Zalmanchayo",
    "https://www.facebook.com/zalmy.chayo",
    "https://www.instagram.com/zalmansmortgage/",
    "https://mfmbankers.com/loanofficers/zalman-chayo/",
    "https://www.nmlsconsumeraccess.org/EntityDetails.aspx/INDIVIDUAL/1775411",
    "https://www.google.com/maps?cid=17329620819162843282",
    "https://maps.apple.com/place?place-id=IAAC020BDEC05C0EE",
    "https://app.qwoted.com/sources/zalman-chayo",
    "https://www.biggerpockets.com/users/zalmanc1",
    "https://nextdoor.com/pages/zalmans-mortgage-home-loans-new-york-city-ny/",
]

HUB = {
    "path": "/brooklyn",
    "title": "Brooklyn Apartment Loans & Neighborhood Mortgage Guides | HomeWorth",
    "description": (
        "Brooklyn apartment, multi-family, and condo loan context, plus neighborhood guides "
        "and links to HELOC, DSCR, self-employed, and investment-property product hubs."
    ),
    "h1": "Brooklyn neighborhood guides, apartment loans, and local mortgage programs",
    "eyebrow": "Brooklyn · HomeWorth",
    "intro": [
        "Brooklyn housing is not one market, and the loan question is not one product. Owners "
        "comparing ",
        a("Brooklyn home equity lenders", "/brooklyn/heloc"),
        " can start on the HELOC hub. Other loan-type hubs cover a ",
        a("DSCR rental loan", "/brooklyn/dscr-loans"),
        ", a ",
        a("self-employed or bank-statement mortgage", "/brooklyn/self-employed-mortgages"),
        ", or an ",
        a("investment-property HELOC", "/brooklyn/investment-property-heloc"),
        ". Then open the neighborhood guide that matches "
        "the house: a ",
        a("Crown Heights", "/brooklyn/crown-heights-heloc"),
        " limestone, a ",
        a("Borough Park", "/brooklyn/borough-park-self-employed-mortgage"),
        " owner whose deposits do not match "
        "a W-2, a ",
        a("Park Slope", "/brooklyn/park-slope-dscr-loans"),
        " rental that has to qualify on rent, or an ",
        a("East Flatbush", "/brooklyn/east-flatbush-home-equity"),
        " buyer whose "
        "income does not fit an automated box. ",
        a("Williamsburg", "/brooklyn/williamsburg-investment-property-heloc"),
        " and ",
        a("Bed-Stuy", "/brooklyn/bed-stuy-brownstone-heloc"),
        " have their own neighborhood guides. Product explainers sit in the ",
        a("guides", "/guides"),
        ", and regional coverage is on the ",
        a("markets", "/markets"),
        " hub. Brooklyn apartment loans on a multi-family or condo, and home equity lenders "
        "in Brooklyn, NY, still depend on occupancy and building type.",
    ],
    "sections": [
        {
            "h2": "Home equity lenders in Brooklyn, NY",
            "body": [
                (
                    "Home equity lenders in Brooklyn, NY typically review remaining equity, "
                    "combined loan-to-value, occupancy, credit, and whether the owner wants "
                    "to keep an existing first mortgage. The Brooklyn HELOC hub is the "
                    "revolving second-lien page for that goal. A cash-out refinance replaces "
                    "the first loan. Product fit depends on the house, the current liens, "
                    "and the borrower."
                ),
            ],
        },
        {
            "h2": "Brooklyn apartment, multi-family, and condo loans",
            "body": [
                (
                    [
                        "Brooklyn apartment loans cover more than one building type. A 2–4 "
                        "family house, a small apartment building that still fits 1–4 unit "
                        "programs, and a condo or co-op apartment are different files. "
                        "Owner-occupied multi-family homes, rented investment units, and "
                        "condo association rules change which purchase, refinance, HELOC, or ",
                        a("DSCR rental loan", "/brooklyn/dscr-loans"),
                        " path can be reviewed. Financing options and terms depend on borrower "
                        "and property eligibility.",
                    ]
                ),
            ],
        },
    ],
    "product_lead": [
        "Start with the product question, then open a longer explainer such as the ",
        a("self-employed HELOC in Brooklyn", "/guides/self-employed-heloc-brooklyn-ny"),
        " guide or the ",
        a("HELOC vs. cash-out refinance", "/guides/heloc-vs-cash-out-refinance-brooklyn"),
        " comparison.",
    ],
    "neighborhood_lead": (
        "Then open the neighborhood cluster that matches the house, ZIP codes, and local housing stock."
    ),
    "office_note": (
        "Zalman Chayo works from 760 Montgomery St, Brooklyn, NY 11213. Conversations can start "
        "on HomeWorth or by phone. Financing options and terms depend on borrower and property eligibility."
    ),
}

PAGES: dict[str, dict] = {
    "crown-heights-heloc": {
        "slug": "crown-heights-heloc",
        "path": "/brooklyn/crown-heights-heloc",
        "nav_label": "Crown Heights & Prospect Lefferts Gardens",
        "hub_blurb": (
            "HELOCs for 1–4 family limestone, brownstone, and townhouse owners who want to keep "
            "an existing first mortgage in place. ZIPs 11213 and 11225."
        ),
        "title": "Crown Heights & PLG HELOC | Keep Your First Mortgage | HomeWorth",
        "description": (
            "HELOC options for Crown Heights (11213) and Prospect Lefferts Gardens (11225) "
            "owners of 1–4 family limestones, brownstones, and townhouses who want to tap equity "
            "without replacing a low-rate first mortgage."
        ),
        "h1": "Crown Heights and Prospect Lefferts Gardens HELOCs that leave the first mortgage alone",
        "eyebrow": "Crown Heights 11213 · Prospect Lefferts Gardens 11225",
        "kicker": "Primary angle: revolving home equity, not a refinance",
        "hero_lead": (
            "HELOC options for Crown Heights and PLG owners who want to keep the first mortgage in place."
        ),
        "glance": {
            "place": "Crown Heights 11213 · Prospect Lefferts Gardens 11225",
            "angle": "HELOC that can leave the first mortgage in place",
            "property": "1–4 family limestones, brownstones, and townhouses",
        },
        "intro": [
            (
                [
                    "Crown Heights and Prospect Lefferts Gardens still hold a large share of 1–4 family "
                    "limestones, brownstones, and townhouses. Many of those owners already have a first "
                    "mortgage they do not want to disturb. ",
                    a("Brooklyn HELOC options", "/brooklyn/heloc"),
                    " are typically a second-lien product: the line can sit "
                    "behind the existing loan so the first-mortgage rate and remaining term stay as they are, "
                    "subject to eligibility.",
                ]
            ),
            (
                "This office is on Montgomery Street in 11213, so the conversation is local: unit mix, "
                "whether the house is owner-occupied or held as a rental, and whether the equity is "
                "meant for a renovation, a growing household, or capital for another property. "
                "Revolving lines up to $750,000 may be available where eligible. Interest-only payment "
                "options and automated valuation options may also be available where eligible, on "
                "primary residences and on investment properties."
            ),
        ],
        "scenarios_heading": "Property and borrower situations that show up on these blocks",
        "scenarios": [
            {
                "title": "Owner-occupied limestone or brownstone, first mortgage kept",
                "body": (
                    "A household on a Crown Heights limestone or a PLG townhouse may have years of "
                    "principal paydown plus appreciation. If the first mortgage still carries a rate "
                    "the owner wants to keep, a HELOC can be reviewed as a separate line for repairs, "
                    "a kitchen or bath update, or cash reserves, without rewriting the first lien."
                ),
            },
            {
                "title": "Two- to four-family house with a rented unit",
                "body": (
                    [
                        "Many 11213 and 11225 buildings are 2–4 family. The owner may live in one unit "
                        "and rent the others, or hold the whole house as a rental. Occupancy, lease "
                        "status, and how rent is documented change which HELOC or ",
                        a("investment-property HELOC", "/brooklyn/investment-property-heloc"),
                        " path can be reviewed. Primary and investment properties can both be discussed "
                        "where the program allows them.",
                    ]
                ),
            },
            {
                "title": "Renovation, family expansion, or investment capital",
                "body": (
                    [
                        "Equity draws in these neighborhoods are often tied to a specific use: bringing "
                        "an older limestone up to date, adding living space as a family grows, or freeing "
                        "capital for another ",
                        a("Brooklyn", "/brooklyn"),
                        " purchase. The useful question is how much of the "
                        "line is needed, when it will be drawn, and whether a revolving structure fits "
                        "better than replacing the first mortgage.",
                    ]
                ),
            },
        ],
        "how_heading": "How a HELOC works for Crown Heights and PLG owners",
        "how_intro": (
            [
                "The sequence below is about keeping the first mortgage intact. It is not a ",
                a("cash-out refinance", "/guides/heloc-vs-cash-out-refinance-brooklyn"),
                " of the whole loan.",
            ]
        ),
        "how_steps": [
            {
                "title": "Start with the house and the existing first lien",
                "body": (
                    "Share the address in 11213 or 11225, whether the building is 1–4 family, and "
                    "the current first-mortgage balance. The review looks at equity behind that loan, "
                    "not at tearing the first mortgage up."
                ),
            },
            {
                "title": "Match occupancy to the right HELOC path",
                "body": (
                    "A primary residence and an investment limestone are underwritten differently. "
                    "Say whether you live in the house, rent part of it, or hold it only as a rental."
                ),
            },
            {
                "title": "Ask which valuation and payment options apply",
                "body": (
                    "Where eligible, an automated valuation may be used instead of a full appraisal, "
                    "and interest-only payments may be available on the drawn balance. Those features "
                    "are program-specific; they are not automatic on every file."
                ),
            },
            {
                "title": "Draw only what the project needs",
                "body": (
                    "A revolving line lets an owner borrow, repay, and borrow again up to the approved "
                    "limit, where the program allows it. That is useful when a renovation is staged "
                    "or when capital is needed in more than one step."
                ),
            },
        ],
        "compare_heading": "Why this page stays on the HELOC, not a full refinance",
        "compare_body": [
            "A cash-out refinance replaces the first mortgage. That can make sense in other "
            "situations, but it also gives up the existing first-lien rate and resets the loan. "
            "For Crown Heights and Prospect Lefferts Gardens owners whose main goal is to keep that "
            "first mortgage, the HELOC conversation stays in second position. ",
            a("Bed-Stuy", "/brooklyn/bed-stuy-brownstone-heloc"),
            " owners who "
            "want a side-by-side of HELOC versus cash-out refinance can use the Bedford-Stuyvesant guide.",
        ],
        "faqs": [
            {
                "q": "Can I open a HELOC on a Crown Heights limestone without refinancing my first mortgage?",
                "a": (
                    "Often that is the point of the HELOC review. A home equity line is typically a "
                    "second lien, so the existing first mortgage can remain in place if the combined "
                    "loan-to-value, credit, occupancy, and property type meet program rules. Approval "
                    "is never assumed; eligibility is decided on the full file."
                ),
            },
            {
                "q": "Do HELOCs work on 2–4 family brownstones in 11213 and 11225?",
                "a": (
                    "Many Crown Heights and Prospect Lefferts Gardens buildings are 2–4 family "
                    "brownstones, limestones, or townhouses. Unit count, owner occupancy, and whether "
                    "any unit is rented all matter. Primary residences and investment properties can "
                    "be reviewed where the HELOC program accepts that occupancy."
                ),
            },
            {
                "q": "Are revolving lines up to $750,000 available for these houses?",
                "a": (
                    "Where eligible, revolving HELOC lines up to $750,000 may be available. The "
                    "approved amount depends on value, existing liens, credit, income or other "
                    "qualifying method, and the property. A $750,000 figure is a program ceiling, "
                    "not an amount every owner will receive."
                ),
            },
            {
                "q": "Can an automated valuation be used on a Prospect Lefferts Gardens townhouse?",
                "a": (
                    "Some HELOC programs allow an automated valuation instead of a traditional "
                    "appraisal, where eligible. Whether that option applies depends on the property, "
                    "the line amount, and current program rules. If an automated value is not "
                    "accepted, another valuation method may be required."
                ),
            },
            {
                "q": "Can Crown Heights equity be used for renovations, family space, or another investment?",
                "a": (
                    "Owners commonly ask about renovation draws, adding living space as a household "
                    "grows, or freeing capital for another property. Use of funds can be discussed "
                    "up front. The line still has to meet borrower and property eligibility, and "
                    "investment-property rules can differ from a primary residence."
                ),
            },
        ],
        "illustrative_scenarios": [
            {
                "title": "Example: 2-family limestone, first mortgage kept",
                "body": (
                    "Illustrative example, not a quote: an owner-occupant of a 2-family limestone "
                    "in 11213 keeps a long-held first mortgage and asks about a second-lien HELOC "
                    "for a kitchen and systems update. The review looks at combined loan-to-value, "
                    "occupancy, and whether rent from the second unit is documented."
                ),
            },
            {
                "title": "Example: 3-family brownstone held as a rental",
                "body": [
                    "Illustrative example, not a quote: a 3-family brownstone in Prospect Lefferts "
                    "Gardens is held only as a rental. A ",
                    a("vacant or rented investment-property HELOC", "/guides/investment-property-heloc-vacant-or-rented"),
                    " may be reviewed "
                    "where eligible, with different occupancy and reserve rules than a primary residence.",
                ],
            },
            {
                "title": "Example: townhouse renovation in staged draws",
                "body": (
                    "Illustrative example, not a quote: a PLG townhouse owner wants to fund a roof "
                    "and interior work in more than one step. A revolving line, where eligible, is "
                    "compared with replacing the first mortgage. Amounts and terms depend on the file."
                ),
            },
        ],
        "related": [
            "bed-stuy-brownstone-heloc",
            "williamsburg-investment-property-heloc",
            "east-flatbush-home-equity",
        ],
        "service_hubs": ["heloc", "investment-property-heloc"],
        "cta_copy": (
            "Open HomeWorth with the Crown Heights or Prospect Lefferts Gardens address, "
            "or call to talk through occupancy and whether the first mortgage should stay in place."
        ),
        "start_source": "geo-crown-heights",
        "area_served": [
            {"name": "Crown Heights", "zips": ["11213"]},
            {"name": "Prospect Lefferts Gardens", "zips": ["11225"]},
        ],
        "service_type": "Home equity line of credit",
    },
    "borough-park-self-employed-mortgage": {
        "slug": "borough-park-self-employed-mortgage",
        "path": "/brooklyn/borough-park-self-employed-mortgage",
        "nav_label": "Borough Park & Midwood",
        "hub_blurb": (
            "Self-employed HELOCs and bank-statement or Non-QM mortgages for business owners "
            "whose tax returns do not show full cash flow. ZIPs 11219, 11204, and 11230."
        ),
        "title": "Borough Park & Midwood Self-Employed Mortgage & HELOC | HomeWorth",
        "description": (
            "Bank-statement, Non-QM, and self-employed HELOC options for Borough Park and Midwood "
            "business owners in 11219, 11204, and 11230 whose tax returns do not capture full cash flow."
        ),
        "h1": "Borough Park and Midwood mortgages and HELOCs for self-employed owners",
        "eyebrow": "Borough Park 11219 · 11204 · Midwood 11230",
        "kicker": "Primary angle: document cash flow when tax returns understate it",
        "hero_lead": (
            "Self-employed HELOC and bank-statement mortgage options for Borough Park and Midwood owners whose tax returns understate cash flow."
        ),
        "glance": {
            "place": "Borough Park 11219 · 11204 · Midwood 11230",
            "angle": "Self-employed HELOC and bank-statement / Non-QM mortgage",
            "property": "1–4 family and owner-occupied multi-family homes",
        },
        "intro": [
            (
                "Borough Park and Midwood have a high concentration of owner-operators: retail on "
                "the avenues, wholesale and service businesses, and family firms whose deposits "
                "do not look like a W-2. Conventional underwriting leans on tax returns. After "
                "legitimate business deductions, those returns can show less income than the "
                "household actually uses to carry a 1–4 family or owner-occupied multi-family home."
            ),
            (
                [
                    "This page is about alternative documentation, not about skipping underwriting. "
                    "Where eligible, ",
                    a("bank-statement mortgages", "/brooklyn/self-employed-mortgages"),
                    ", other ",
                    a("Non-QM", "/guides/bank-statement-non-qm-mortgages-ny-nj-fl"),
                    " paths, and ",
                    a("self-employed HELOC", "/guides/self-employed-heloc-brooklyn-ny"),
                    " reviews can look at deposits and business cash flow instead of relying only "
                    "on W-2s or tax-return net income. Traditional full-doc loans are still an option "
                    "when the returns already support the request. A revolving line can also be reviewed "
                    "with ",
                    a("Brooklyn HELOC options", "/brooklyn/heloc"),
                    ", and the wider ",
                    a("Brooklyn", "/brooklyn"),
                    " set covers nearby neighborhoods.",
                ]
            ),
        ],
        "scenarios_heading": "How Borough Park and Midwood files usually differ from a W-2 loan",
        "scenarios": [
            {
                "title": "Business owner whose returns are reduced by write-offs",
                "body": (
                    "A Borough Park owner may run payroll, inventory, and vehicle costs through the "
                    "business. Taxable income can look thin even when the household has steady "
                    "deposits. A bank-statement review, where eligible, looks at those deposits over "
                    "a set period rather than treating the tax-return bottom line as the only income story."
                ),
            },
            {
                "title": "Owner-occupied two- or three-family in 11219, 11204, or 11230",
                "body": (
                    "Many local owners live in one unit of a 1–4 family house. Occupancy, rent from "
                    "the other units, and whether the borrower is self-employed all affect the path. "
                    "The house type is common here; the documentation method is what usually needs "
                    "a closer look."
                ),
            },
            {
                "title": "HELOC for a self-employed Midwood homeowner",
                "body": (
                    "Some owners do not want a new first mortgage. They want a line against equity "
                    "in a Midwood or Borough Park home while keeping the existing first lien. "
                    "Self-employed HELOC programs may use alternative income documents where eligible, "
                    "instead of requiring the same W-2 package as a salaried borrower."
                ),
            },
        ],
        "how_heading": "How it works for Borough Park and Midwood business owners",
        "how_intro": (
            "The work is matching the income documents you actually have to a program that is "
            "allowed to read them."
        ),
        "how_steps": [
            {
                "title": "Separate tax-return income from deposit history",
                "body": (
                    "Bring a clear picture of how the business is paid: personal accounts, business "
                    "accounts, or a mix. The review starts with what a conventional underwriter "
                    "would see, then whether a bank-statement or other Non-QM path is a better fit."
                ),
            },
            {
                "title": "Choose purchase, refinance, or HELOC",
                "body": (
                    "A first-time purchase in Midwood, a refinance of an existing Borough Park "
                    "home, and a HELOC behind a current mortgage are three different requests. "
                    "Self-employed documentation can apply to more than one of them, where eligible."
                ),
            },
            {
                "title": "Confirm the property is 1–4 family or owner-occupied multi-family",
                "body": (
                    "These programs are discussed here for 1–4 family homes and owner-occupied "
                    "multi-family houses typical of 11219, 11204, and 11230. Larger or purely "
                    "commercial buildings are a different conversation."
                ),
            },
            {
                "title": "Expect a full credit and property review",
                "body": (
                    "Alternative documentation changes how income is read. It does not remove "
                    "credit, equity, occupancy, or property-condition requirements. Terms depend "
                    "on the borrower and the house."
                ),
            },
        ],
        "compare_heading": "Bank-statement and Non-QM versus a standard W-2 mortgage",
        "compare_body": (
            "A standard mortgage usually wants W-2s, pay stubs, and tax returns that already "
            "support the payment. A bank-statement or other Non-QM loan is built for borrowers "
            "whose qualifying income is clearer in deposits than in taxable net income. Neither "
            "path is automatically cheaper or easier. The right file is the one whose documents "
            "match the program. If the tax returns already work, a conventional loan may still "
            "be the cleaner review."
        ),
        "faqs": [
            {
                "q": "Can I qualify for a HELOC in Borough Park if I am self-employed?",
                "a": (
                    "Self-employed HELOC reviews are available where eligible. The lender still "
                    "needs a supportable income picture, which may come from tax returns, bank "
                    "statements, or another allowed document set. Being self-employed does not "
                    "by itself approve or decline the line."
                ),
            },
            {
                "q": "What is a bank-statement mortgage for a Midwood business owner?",
                "a": (
                    "A bank-statement mortgage is a Non-QM path that can qualify income from "
                    "personal or business deposits over a stated period, instead of relying only "
                    "on tax-return net income. It is used when write-offs make the returns look "
                    "smaller than the cash flow the household actually receives. Program rules "
                    "set the statement window and how deposits are counted."
                ),
            },
            {
                "q": "Do I need W-2s if my tax returns show lower income after deductions?",
                "a": (
                    "Not every eligible path requires W-2s. Some bank-statement and Non-QM programs "
                    "are built for borrowers without traditional wage documents. Other programs "
                    "still want returns even if they also review statements. The document list "
                    "depends on the product, not on a single Borough Park rule."
                ),
            },
            {
                "q": "Can owner-occupied 2–4 family homes in 11219, 11204, or 11230 use these programs?",
                "a": (
                    "Owner-occupied 1–4 family houses are a common property type in Borough Park "
                    "and Midwood, and they can be reviewed for self-employed purchase, refinance, "
                    "or HELOC options where the program allows that occupancy and unit count. "
                    "Rent from other units may be considered under the program's rules."
                ),
            },
            {
                "q": "Is a Non-QM loan the same as a conventional mortgage?",
                "a": (
                    "No. Conventional loans follow agency documentation and income rules. Non-QM "
                    "loans, including many bank-statement programs, use a different rule set for "
                    "income and sometimes for property or credit. They still require underwriting. "
                    "They are an alternative path, not a waiver of qualification."
                ),
            },
        ],
        "illustrative_scenarios": [
            {
                "title": "Example: Borough Park owner-operator, bank-statement purchase",
                "body": (
                    "Illustrative example, not a quote: a self-employed retailer buying a 2-family "
                    "in 11219 has tax returns reduced by inventory and payroll write-offs. A "
                    "bank-statement mortgage may be reviewed where eligible, using deposit history "
                    "instead of treating taxable net income as the only income picture."
                ),
            },
            {
                "title": "Example: Midwood 1-family HELOC, alternative income documents",
                "body": (
                    "Illustrative example, not a quote: a Midwood homeowner in 11230 wants a HELOC "
                    "behind an existing first mortgage and is paid through a family business. "
                    "Self-employed HELOC programs may accept alternative income documents where "
                    "eligible. The first lien is not assumed to be replaced."
                ),
            },
            {
                "title": "Example: owner-occupied 3-family with mixed deposits",
                "body": (
                    "Illustrative example, not a quote: an owner lives in one unit of a 3-family "
                    "in 11204 and collects rent on the others. Occupancy, rent, and whether income "
                    "is shown on returns or in deposits all change which purchase, refinance, or "
                    "HELOC path can be reviewed."
                ),
            },
        ],
        "related": [
            "east-flatbush-home-equity",
            "park-slope-dscr-loans",
            "crown-heights-heloc",
        ],
        "service_hubs": ["self-employed-mortgages", "heloc"],
        "cta_copy": (
            "Open HomeWorth with the Borough Park or Midwood address, or call to talk through "
            "self-employed documents, bank statements, and whether a HELOC or mortgage fits."
        ),
        "start_source": "geo-borough-park",
        "area_served": [
            {"name": "Borough Park", "zips": ["11219", "11204"]},
            {"name": "Midwood", "zips": ["11230"]},
        ],
        "service_type": "Self-employed mortgage and HELOC",
    },
    "park-slope-dscr-loans": {
        "slug": "park-slope-dscr-loans",
        "path": "/brooklyn/park-slope-dscr-loans",
        "nav_label": "Park Slope",
        "hub_blurb": (
            "DSCR rental loans and investor financing for 1–4 unit brownstones and townhouses, "
            "qualified mainly on property cash flow. ZIPs 11215 and 11217."
        ),
        "title": "Park Slope DSCR Loans & Investor HELOC | HomeWorth",
        "description": (
            "DSCR rental property loans and investment-property HELOC options for Park Slope "
            "brownstones and townhouses in 11215 and 11217, qualified primarily on property cash flow."
        ),
        "h1": "Park Slope DSCR loans for brownstone and townhouse rentals",
        "eyebrow": "Park Slope · 11215 and 11217",
        "kicker": "Primary angle: qualify the rental on its own cash flow",
        "hero_lead": (
            "DSCR loans for Park Slope brownstone and townhouse rentals, qualified mainly on the property's own cash flow."
        ),
        "glance": {
            "place": "Park Slope · 11215 and 11217",
            "angle": "DSCR rental loan qualified mainly on property cash flow",
            "property": "1–4 unit brownstones, townhouses, and small multifamily",
        },
        "intro": [
            (
                "Park Slope's housing stock is heavy with brownstones, townhouses, and small "
                "multifamily buildings in the 1–4 unit range. A share of those houses are held "
                "as rentals, sometimes with a garden unit, a parlor-floor apartment, or a "
                "converted multi-family layout. Investors often have complex personal returns "
                "even when the building itself collects enough rent to carry the debt."
            ),
            (
                [
                    "A ",
                    a("DSCR loan", "/brooklyn/dscr-loans"),
                    " looks first at whether the property's rent covers the proposed "
                    "housing payment, using a debt-service coverage ratio. Personal tax returns are "
                    "not the main qualifying tool on that path. Park Slope investors who already "
                    "have a first mortgage they want to keep can also ask about an ",
                    a("investment-property HELOC", "/brooklyn/investment-property-heloc"),
                    ", where eligible, instead of refinancing the rental. Multi-state ",
                    a("DSCR rental property loans", "/guides/dscr-rental-property-loans-ny-nj-fl"),
                    " follow the same cash-flow idea. Nearby ",
                    a("Williamsburg", "/brooklyn/williamsburg-investment-property-heloc"),
                    " and ",
                    a("Bed-Stuy", "/brooklyn/bed-stuy-brownstone-heloc"),
                    " rentals raise similar investor questions. An owner-occupied Slope house "
                    "that wants a revolving line can also review ",
                    a("Brooklyn HELOC options", "/brooklyn/heloc"),
                    ", and the ",
                    a("Brooklyn", "/brooklyn"),
                    " hub collects the neighborhood set.",
                ]
            ),
        ],
        "scenarios_heading": "Park Slope investor situations this page is written for",
        "scenarios": [
            {
                "title": "One- to four-unit brownstone held as a rental",
                "body": (
                    "A 11215 or 11217 brownstone with one to four units can be reviewed as a "
                    "DSCR rental if leases or market rent support the payment. The question is "
                    "coverage on that building, not whether the investor's W-2 or Schedule C "
                    "looks like a primary-residence borrower."
                ),
            },
            {
                "title": "Townhouse investor with several properties and busy returns",
                "body": (
                    "Some Park Slope owners hold more than one rental. Personal returns may "
                    "include depreciation and other properties. DSCR underwriting can keep the "
                    "conversation on this building's rent and proposed payment, where the "
                    "program allows it."
                ),
            },
            {
                "title": "Investment-property HELOC without replacing the first mortgage",
                "body": (
                    "If the Park Slope rental already has a first mortgage the investor wants "
                    "to keep, a HELOC on the investment property may be reviewed as a second "
                    "lien. That is a different product from a DSCR purchase or DSCR refinance, "
                    "and eligibility rules are not the same."
                ),
            },
        ],
        "how_heading": "How it works for Park Slope rental owners",
        "how_intro": (
            "DSCR is a property-cash-flow test. The steps below stay on the rental, not on "
            "a primary-residence income package."
        ),
        "how_steps": [
            {
                "title": "Identify the building and the rent",
                "body": (
                    "Share the Park Slope address, unit count, and whether each unit is leased. "
                    "Current leases, or a rent estimate the program accepts, are the starting "
                    "point for coverage."
                ),
            },
            {
                "title": "Compare rent to the proposed payment",
                "body": (
                    "The DSCR calculation asks whether rental income covers principal, interest, "
                    "taxes, insurance, and association dues as the program defines the payment. "
                    "A ratio above the program minimum is required; the exact threshold is "
                    "product-specific."
                ),
            },
            {
                "title": "Decide purchase, refinance, or equity line",
                "body": (
                    "Buying another Slope rental, refinancing a DSCR loan, and opening an "
                    "investment HELOC are separate requests. Say which one you need so the "
                    "review does not mix a cash-flow mortgage with a second-lien line."
                ),
            },
            {
                "title": "Confirm reserves, credit, and property condition",
                "body": (
                    "Even when personal income is not the main qualifier, DSCR programs still "
                    "review credit, reserves, appraisal or other valuation, and whether the "
                    "brownstone or townhouse meets property standards."
                ),
            },
        ],
        "compare_heading": "DSCR financing versus an investment-property HELOC in Park Slope",
        "compare_body": (
            "A DSCR loan is usually a first-lien mortgage on the rental, sized and qualified "
            "on that property's cash flow. An investment-property HELOC is a line that can sit "
            "behind an existing investor mortgage so that first loan stays in place. Use DSCR "
            "when you need to buy or replace the rental's main financing. Ask about a HELOC "
            "when the first mortgage should stay and you only need access to equity. Some "
            "investors will compare both; they are not interchangeable."
        ),
        "faqs": [
            {
                "q": "What is a DSCR loan for a Park Slope brownstone?",
                "a": (
                    "DSCR means debt-service coverage ratio. On a Park Slope rental brownstone, "
                    "the lender compares the property's rent with the proposed housing payment. "
                    "If coverage meets the program minimum, the loan can be reviewed primarily "
                    "on that cash flow rather than on the investor's personal tax-return income."
                ),
            },
            {
                "q": "Can I qualify a Park Slope rental without using personal tax returns as the main income?",
                "a": (
                    "That is the usual reason investors ask about DSCR. Where eligible, the "
                    "property's cash flow is the primary income test. Credit, reserves, and "
                    "property review still apply. Some files may still need extra documents; "
                    "DSCR is not a no-document loan."
                ),
            },
            {
                "q": "Do DSCR loans work for 2–4 unit buildings in 11215 and 11217?",
                "a": (
                    "Park Slope DSCR reviews on this page are aimed at 1–4 unit brownstones, "
                    "townhouses, and small multifamily buildings. Unit count, lease status, "
                    "and whether the borrower occupies a unit all matter. A building outside "
                    "that range is a different product conversation."
                ),
            },
            {
                "q": "Can I take a HELOC on a Park Slope investment property without refinancing?",
                "a": (
                    "Where eligible, an investment-property HELOC can be reviewed as a second "
                    "lien so the existing investor first mortgage stays in place. Combined "
                    "loan-to-value, occupancy as a rental, and program rules decide whether "
                    "that line is available. It is separate from a DSCR refinance."
                ),
            },
            {
                "q": "Does a vacant Park Slope rental still qualify for DSCR?",
                "a": (
                    [
                        "Vacancy changes the cash-flow picture. Some DSCR programs can use a "
                        "market-rent estimate when a unit is empty; others want a lease in place. "
                        "A vacant Slope rental is not automatically ineligible, and it is not "
                        "automatically eligible either. The rent source the program accepts is "
                        "the deciding detail. Vacant or rented equity lines are covered in the ",
                        a("investment property HELOC", "/guides/investment-property-heloc-vacant-or-rented"),
                        " guide.",
                    ]
                ),
            },
        ],
        "illustrative_scenarios": [
            {
                "title": "Example: 2-unit Park Slope brownstone as a DSCR rental",
                "body": (
                    "Illustrative example, not a quote: a 11215 brownstone with a parlor unit and "
                    "a garden unit is held as a rental. A DSCR review compares lease or market rent "
                    "with the proposed housing payment. Personal tax-return income is not the main "
                    "qualifier on that path, where the program allows it."
                ),
            },
            {
                "title": "Example: 3-family townhouse investor with several properties",
                "body": (
                    "Illustrative example, not a quote: an investor owns more than one Brooklyn "
                    "rental, including a 3-family townhouse in 11217. DSCR underwriting can stay "
                    "on this building's rent and proposed payment, where eligible, even when "
                    "personal returns include depreciation from other properties."
                ),
            },
            {
                "title": "Example: investment HELOC on a leased Slope rental",
                "body": (
                    "Illustrative example, not a quote: a leased 1–4 family rental already has an "
                    "investor first mortgage the owner wants to keep. An investment-property HELOC "
                    "may be reviewed as a second lien. That is a different product from a DSCR "
                    "purchase or DSCR refinance."
                ),
            },
        ],
        "related": [
            "williamsburg-investment-property-heloc",
            "bed-stuy-brownstone-heloc",
            "borough-park-self-employed-mortgage",
        ],
        "service_hubs": ["dscr-loans", "investment-property-heloc"],
        "cta_copy": (
            "Open HomeWorth with the Park Slope rental address, or call to talk through unit count, "
            "rent coverage, and whether DSCR or an investment HELOC is the right first question."
        ),
        "start_source": "geo-park-slope",
        "area_served": [
            {"name": "Park Slope", "zips": ["11215", "11217"]},
        ],
        "service_type": "DSCR rental property loan",
    },
    "williamsburg-investment-property-heloc": {
        "slug": "williamsburg-investment-property-heloc",
        "path": "/brooklyn/williamsburg-investment-property-heloc",
        "nav_label": "Williamsburg & Greenpoint",
        "hub_blurb": (
            "Investment-property HELOCs, including vacant rentals where eligible, plus DSCR "
            "financing for condos, townhouses, and 1–4 family rentals. ZIPs 11211, 11249, and 11222."
        ),
        "title": "Williamsburg & Greenpoint Investment Property HELOC | HomeWorth",
        "description": (
            "Investment-property HELOC and DSCR options for Williamsburg and Greenpoint condo, "
            "townhouse, and 1–4 family rental owners in 11211, 11249, and 11222 who want to tap "
            "equity without refinancing an existing investor mortgage."
        ),
        "h1": "Williamsburg and Greenpoint investment-property HELOCs and DSCR loans",
        "eyebrow": "Williamsburg 11211 · 11249 · Greenpoint 11222",
        "kicker": "Primary angle: tap rental equity without rewriting the investor first mortgage",
        "hero_lead": (
            "Investment-property HELOC and DSCR options for Williamsburg and Greenpoint rental owners who want to keep an existing investor mortgage."
        ),
        "glance": {
            "place": "Williamsburg 11211 · 11249 · Greenpoint 11222",
            "angle": "Investment-property HELOC, including vacant rentals where eligible",
            "property": "Condo, townhouse, and 1–4 family rentals",
        },
        "intro": [
            (
                "Williamsburg and Greenpoint mix condo buildings, townhouses, and 1–4 family "
                "rentals on the same few ZIP codes. An investor may own a waterfront or inland "
                "condo in 11249 or 11211, a Greenpoint townhouse in 11222, or a small multi-family "
                "held only as a rental. Many of those properties already have investor first "
                "mortgages that the owner does not want to refinance."
            ),
            (
                [
                    "This page leads with the ",
                    a("investment-property HELOC", "/brooklyn/investment-property-heloc"),
                    ": a line that can sit behind "
                    "the existing investor loan so equity can be used without replacing that mortgage, "
                    "where eligible. ",
                    a("Non-owner-occupied HELOC", "/guides/investment-property-heloc-vacant-or-rented"),
                    " rules for vacant or rented homes are covered in the investment-property "
                    "guide. ",
                    a("DSCR", "/brooklyn/dscr-loans"),
                    " financing is the companion path when the investor needs a new "
                    "or replacement rental mortgage qualified on property cash flow rather than a "
                    "second-lien line. ",
                    a("Park Slope", "/brooklyn/park-slope-dscr-loans"),
                    " and ",
                    a("Bed-Stuy", "/brooklyn/bed-stuy-brownstone-heloc"),
                    " cover nearby rental stock. A primary-residence line can be reviewed with ",
                    a("Brooklyn HELOC options", "/brooklyn/heloc"),
                    ", and the ",
                    a("Brooklyn", "/brooklyn"),
                    " hub links the rest of the neighborhood set.",
                ]
            ),
        ],
        "scenarios_heading": "Williamsburg and Greenpoint rental files that need a different product",
        "scenarios": [
            {
                "title": "Condo investor who wants equity, not a new first mortgage",
                "body": (
                    "A Williamsburg condo held as a rental may have appreciated while the "
                    "investor mortgage stayed in place. Condo HELOC rules can be tighter than "
                    "1–4 family rules: warrantability, association documents, and investor "
                    "occupancy all come up. The goal is still the same: tap equity without "
                    "refinancing the first lien, if the condo and the program allow it."
                ),
            },
            {
                "title": "Vacant investment property between tenants",
                "body": (
                    "A Greenpoint or Williamsburg rental can sit empty during turnover or "
                    "renovation. Some investment HELOC programs consider vacant investment "
                    "properties where eligible; others want a lease. Vacancy has to be stated "
                    "up front because it changes both valuation and program fit."
                ),
            },
            {
                "title": "Townhouse or 1–4 family rental that may need DSCR instead",
                "body": (
                    "If the investor is buying a Greenpoint townhouse or refinancing the main "
                    "loan on a 1–4 family rental, DSCR may be the first-lien tool. The HELOC "
                    "is for equity behind a mortgage that should stay. Mixing those two goals "
                    "is the most common way these files get pointed at the wrong product."
                ),
            },
        ],
        "how_heading": "How it works for Williamsburg and Greenpoint rental owners",
        "how_intro": (
            "Start by saying whether the property is a condo, townhouse, or 1–4 family house, "
            "and whether it is leased or vacant."
        ),
        "how_steps": [
            {
                "title": "Name the collateral type",
                "body": (
                    "Condo, townhouse, and 1–4 family rentals are not reviewed the same way. "
                    "Williamsburg condo associations and Greenpoint townhouse lots raise "
                    "different property questions even when the loan goal is identical."
                ),
            },
            {
                "title": "Keep or replace the investor first mortgage",
                "body": (
                    "If the existing investor rate and term should stay, the HELOC path is "
                    "the one to review. If the first mortgage itself needs to be replaced or "
                    "the property is being purchased, DSCR is usually the first-lien path."
                ),
            },
            {
                "title": "Disclose vacancy and renovation status",
                "body": (
                    "A vacant investment property may still be eligible for some HELOC programs. "
                    "Say whether the unit is between tenants, under renovation, or leased. "
                    "That fact belongs in the first conversation, not after a product is assumed."
                ),
            },
            {
                "title": "Use equity for the next rental step",
                "body": (
                    "Investors here often want capital for another down payment, a unit "
                    "refresh, or reserves. The line or DSCR loan still has to meet investment-"
                    "property eligibility. Primary-residence HELOC rules should not be assumed."
                ),
            },
        ],
        "compare_heading": "Investment HELOC versus DSCR on a Williamsburg or Greenpoint rental",
        "compare_body": (
            "Choose the investment HELOC conversation when the rental already has a first "
            "mortgage you intend to keep and you want a line against remaining equity. Choose "
            "the DSCR conversation when you are buying the rental or replacing its main loan "
            "and want qualification based mainly on rent. A condo may fit one path and miss "
            "the other. Vacancy can do the same. The property type and the lien you want to "
            "keep decide the order of the review."
        ),
        "faqs": [
            {
                "q": "Can I get a HELOC on a Williamsburg investment condo?",
                "a": (
                    "Some programs allow HELOCs on investment condos; many are stricter than "
                    "1–4 family lines. Association eligibility, investor occupancy, and combined "
                    "loan-to-value all matter. A Williamsburg condo HELOC is reviewed as an "
                    "investment-property request, not as a primary-residence line."
                ),
            },
            {
                "q": "Are vacant investment properties in Greenpoint eligible for a HELOC?",
                "a": (
                    "Vacant investment properties may be eligible where the HELOC program "
                    "allows them. Other programs require a lease. Tell the loan officer if "
                    "the Greenpoint unit is empty, because vacancy can change valuation, "
                    "reserves, and whether the line can be offered at all."
                ),
            },
            {
                "q": "Can I tap equity without refinancing my investor first mortgage?",
                "a": (
                    "That is the HELOC use case on this page. Where eligible, a second-lien "
                    "line can leave the existing investor mortgage in place. Combined liens "
                    "still have to fit program limits. If the first mortgage itself needs to "
                    "change, a refinance or DSCR loan is the other path."
                ),
            },
            {
                "q": "Do DSCR loans work for Williamsburg and Greenpoint 1–4 family rentals?",
                "a": (
                    "DSCR financing can be reviewed for 1–4 family rentals in 11211, 11249, "
                    "and 11222 when the property's rent is the main qualifying income. Condo "
                    "and townhouse DSCR rules can differ from small multi-family rules. Unit "
                    "count and lease or market-rent documentation still apply."
                ),
            },
            {
                "q": "Are townhouses treated differently from condos for investment HELOCs?",
                "a": (
                    "Yes. A Greenpoint townhouse is typically reviewed more like a 1–4 family "
                    "or townhouse property, while a Williamsburg condo brings association and "
                    "project eligibility into the file. Both can be investment properties; "
                    "the collateral type changes which HELOC or DSCR program can even be asked."
                ),
            },
        ],
        "illustrative_scenarios": [
            {
                "title": "Example: Williamsburg condo held as a rental",
                "body": (
                    "Illustrative example, not a quote: a 11249 condo is leased and already has an "
                    "investor first mortgage. A condo HELOC review looks at association eligibility, "
                    "investor occupancy, and combined loan-to-value. Primary-residence HELOC rules "
                    "are not assumed."
                ),
            },
            {
                "title": "Example: vacant Greenpoint townhouse between tenants",
                "body": (
                    "Illustrative example, not a quote: a 11222 townhouse sits empty during turnover. "
                    "Some investment HELOC programs consider vacant investment properties where "
                    "eligible; others want a lease. Vacancy is stated up front because it changes "
                    "valuation and program fit."
                ),
            },
            {
                "title": "Example: 1–4 family rental that may need DSCR instead",
                "body": (
                    "Illustrative example, not a quote: an investor buying a Williamsburg 3-family "
                    "needs a new first mortgage qualified mainly on rent. DSCR is the first-lien "
                    "conversation. A HELOC is for equity behind a mortgage that should stay."
                ),
            },
        ],
        "related": [
            "park-slope-dscr-loans",
            "crown-heights-heloc",
            "bed-stuy-brownstone-heloc",
        ],
        "service_hubs": ["investment-property-heloc", "dscr-loans"],
        "cta_copy": (
            "Open HomeWorth with the Williamsburg or Greenpoint rental address, or call to talk "
            "through condo versus townhouse rules, vacancy, and whether the investor first mortgage should stay."
        ),
        "start_source": "geo-williamsburg",
        "area_served": [
            {"name": "Williamsburg", "zips": ["11211", "11249"]},
            {"name": "Greenpoint", "zips": ["11222"]},
        ],
        "service_type": "Investment property HELOC and DSCR loan",
    },
    "bed-stuy-brownstone-heloc": {
        "slug": "bed-stuy-brownstone-heloc",
        "path": "/brooklyn/bed-stuy-brownstone-heloc",
        "nav_label": "Bedford-Stuyvesant",
        "hub_blurb": (
            "HELOCs, fixed-rate home equity, and cash-out refinance options for Bed-Stuy "
            "brownstone and 2–4 family owners, with a clear keep-the-first-mortgage comparison. "
            "ZIPs 11216, 11221, and 11233."
        ),
        "title": "Bed-Stuy Brownstone HELOC vs Cash-Out Refinance | HomeWorth",
        "description": (
            "Compare a HELOC, fixed-rate home equity, and cash-out refinance for Bedford-Stuyvesant "
            "brownstone and 2–4 family owners in 11216, 11221, and 11233 who need equity for "
            "renovations, multi-unit upgrades, or consolidation."
        ),
        "h1": "Bed-Stuy brownstone equity: keep the first mortgage, or replace it",
        "eyebrow": "Bedford-Stuyvesant · 11216, 11221, 11233",
        "kicker": "Primary angle: HELOC versus cash-out refinance, side by side",
        "hero_lead": (
            "Compare a HELOC, fixed home equity, and cash-out refinance for Bed-Stuy brownstone and 2–4 family owners."
        ),
        "glance": {
            "place": "Bedford-Stuyvesant · 11216, 11221, 11233",
            "angle": "Compare HELOC, fixed home equity, and cash-out refinance",
            "property": "Brownstones and 2–4 family houses",
        },
        "intro": [
            (
                "Bedford-Stuyvesant is still defined by brownstone rows and 2–4 family houses "
                "across 11216, 11221, and 11233. Owners who bought or refinanced years ago may "
                "be sitting on appreciated equity and a first mortgage they would rather not "
                "give up. Others have a first loan that no longer fits, or they want one new "
                "fixed payment instead of a revolving line."
            ),
            (
                [
                    "This page does not pick a winner in advance. It compares three tools Bed-Stuy "
                    "owners actually ask about: ",
                    a("Brooklyn home equity lenders", "/brooklyn/heloc"),
                    " reviewing a HELOC that can leave the first mortgage in place, "
                    "a fixed-rate home equity loan, and a ",
                    a("cash-out refinance", "/guides/heloc-vs-cash-out-refinance-brooklyn"),
                    " that replaces the first "
                    "mortgage. The right choice depends on the existing rate, how the cash will be "
                    "used, and whether a second lien or a new first lien is the cleaner structure. "
                    "Nearby ",
                    a("Crown Heights", "/brooklyn/crown-heights-heloc"),
                    " and ",
                    a("East Flatbush", "/brooklyn/east-flatbush-home-equity"),
                    " pages cover other second-lien files, and the ",
                    a("Brooklyn", "/brooklyn"),
                    " hub collects the neighborhood set.",
                ]
            ),
        ],
        "scenarios_heading": "Bed-Stuy brownstone and 2–4 family situations behind the comparison",
        "scenarios": [
            {
                "title": "Renovation of a brownstone while the first mortgage stays",
                "body": (
                    "A Stuyvesant Heights or wider Bed-Stuy brownstone may need roof, facade, "
                    "or interior work. If the first mortgage still fits the household, a HELOC "
                    "or fixed home-equity loan can fund the work as a second lien, subject to "
                    "eligibility, without resetting the first loan."
                ),
            },
            {
                "title": "Two- to four-family upgrade across units",
                "body": (
                    [
                        "On a 2–4 family in 11216, 11221, or 11233, equity is often used to update "
                        "more than one unit: kitchens, baths, systems, or bringing a vacant unit "
                        "back to rentable condition. Draw timing matters. A revolving line and a "
                        "one-time cash-out do not fund a multi-unit project the same way. A rented "
                        "building may also need an ",
                        a("investment-property HELOC", "/brooklyn/investment-property-heloc"),
                        " review, or a ",
                        a("DSCR", "/brooklyn/dscr-loans"),
                        " first mortgage if the main loan is being replaced.",
                    ]
                ),
            },
            {
                "title": "Debt consolidation when the first mortgage is the open question",
                "body": (
                    "Some owners want to consolidate other balances into housing debt. That "
                    "can be done with a second lien or with a cash-out refinance. The comparison "
                    "has to include what happens to the existing first-mortgage rate, not only "
                    "the new cash amount."
                ),
            },
        ],
        "how_heading": "How it works for Bed-Stuy owners comparing equity options",
        "how_intro": (
            "The comparison starts with the loan you already have, then with how you need the cash."
        ),
        "how_steps": [
            {
                "title": "Write down the current first mortgage",
                "body": (
                    "Balance, remaining term, and whether you intend to keep that loan are "
                    "the first facts. Without them, a HELOC versus cash-out comparison is incomplete."
                ),
            },
            {
                "title": "Match the cash need to a draw pattern",
                "body": (
                    "A staged brownstone renovation often fits a line that can be drawn more "
                    "than once. A single known payoff or a one-time contractor bill may fit a "
                    "fixed home-equity loan or a cash-out refinance."
                ),
            },
            {
                "title": "Price the structure, not a slogan",
                "body": (
                    "Keeping a first mortgage means adding a second payment. Replacing it "
                    "means one new first-lien payment and a new term. Compare those structures "
                    "on the actual Bed-Stuy file. This page does not quote rates."
                ),
            },
            {
                "title": "Check occupancy on the 2–4 family",
                "body": (
                    "Owner-occupied and investment 2–4 family houses can land in different "
                    "programs. Say whether you live in the Bed-Stuy building before choosing "
                    "among HELOC, fixed home equity, and cash-out refinance."
                ),
            },
        ],
        "compare_heading": "HELOC versus cash-out refinance for a Bed-Stuy brownstone",
        "compare_body": (
            "A HELOC is usually a second lien. The existing first mortgage stays, including "
            "its rate and remaining term, and the owner adds a line that can be drawn as "
            "needed, where the program allows revolving use. A cash-out refinance replaces "
            "the first mortgage with a new, larger first loan and returns equity as cash at "
            "closing. Cash-out can simplify to one payment and may fit when the current first "
            "loan should be replaced anyway. It also gives up the existing first-lien terms. "
            "A fixed-rate home equity loan sits between them: typically a second lien with a "
            "set payment rather than a revolving line. Bed-Stuy owners should compare those "
            "three structures against the renovation, multi-unit, or consolidation plan, not "
            "against a generic Brooklyn average."
        ),
        "faqs": [
            {
                "q": "Should a Bed-Stuy brownstone owner use a HELOC or a cash-out refinance?",
                "a": (
                    "Use the HELOC comparison when the first mortgage should stay and the cash "
                    "can be drawn over time. Use the cash-out comparison when replacing the "
                    "first mortgage is acceptable or necessary and a single new loan is preferred. "
                    "The existing first-lien terms, occupancy, and project timeline decide it. "
                    "Neither product is the default for every Bed-Stuy brownstone."
                ),
            },
            {
                "q": "What happens to my existing first-mortgage rate if I refinance in Bed-Stuy?",
                "a": (
                    "A cash-out refinance pays off and replaces the current first mortgage. "
                    "The old rate and remaining term end, and the new loan has its own terms. "
                    "A HELOC or typical fixed home-equity loan does not replace that first "
                    "mortgage; it adds a separate lien. That is the core tradeoff on this page."
                ),
            },
            {
                "q": "Can a HELOC fund renovations on a 2–4 family in 11216, 11221, or 11233?",
                "a": (
                    "Where eligible, a HELOC can be used for renovation draws on a Bed-Stuy "
                    "2–4 family house. Unit count, occupancy, and combined loan-to-value still "
                    "apply. A staged multi-unit project is one reason owners ask for a revolving "
                    "line instead of a single cash-out closing."
                ),
            },
            {
                "q": "When might a cash-out refinance make more sense than a HELOC?",
                "a": (
                    "Cash-out is often reviewed when the owner wants one mortgage payment, "
                    "when the current first loan should be replaced anyway, or when a fixed "
                    "lump sum at closing matches the project. It is a weaker fit when the "
                    "main goal is to preserve an existing first-mortgage rate. Eligibility "
                    "still depends on the borrower and the property."
                ),
            },
            {
                "q": "Can I consolidate other debts with home equity in Bed-Stuy?",
                "a": (
                    "Debt consolidation is a common reason to ask about equity. It can be "
                    "structured as a second lien or as cash-out, depending on whether the "
                    "first mortgage should remain. Consolidation changes the housing payment "
                    "and the liens on the brownstone or 2–4 family house, so the full monthly "
                    "picture matters more than the cash amount alone."
                ),
            },
        ],
        "illustrative_scenarios": [
            {
                "title": "Example: brownstone renovation, HELOC versus cash-out",
                "body": (
                    "Illustrative example, not a quote: a Bed-Stuy brownstone in 11216 needs facade "
                    "and interior work. If the first mortgage still fits, a HELOC or fixed home-equity "
                    "loan can be compared with a cash-out refinance that would replace that first lien."
                ),
            },
            {
                "title": "Example: 2-family multi-unit upgrade",
                "body": (
                    "Illustrative example, not a quote: an owner of a 2-family in 11221 wants to "
                    "update kitchens in both units over several months. Draw timing matters. A "
                    "revolving line and a one-time cash-out do not fund a multi-unit project the same way."
                ),
            },
            {
                "title": "Example: 3-family limestone, occupancy stated first",
                "body": (
                    "Illustrative example, not a quote: a 3-family limestone in 11233 may be "
                    "owner-occupied or held as a rental. Occupancy decides which HELOC, home-equity, "
                    "or cash-out path can be reviewed. This example is not a rate or approval."
                ),
            },
        ],
        "related": [
            "crown-heights-heloc",
            "east-flatbush-home-equity",
            "park-slope-dscr-loans",
        ],
        "service_hubs": ["heloc", "dscr-loans"],
        "cta_copy": (
            "Open HomeWorth with the Bed-Stuy address, or call to compare a HELOC, a fixed home-equity "
            "loan, and a cash-out refinance against the first mortgage already on the brownstone."
        ),
        "start_source": "geo-bed-stuy",
        "area_served": [
            {"name": "Bedford-Stuyvesant", "zips": ["11216", "11221", "11233"]},
        ],
        "service_type": "Home equity line, home equity loan, and cash-out refinance",
    },
    "east-flatbush-home-equity": {
        "slug": "east-flatbush-home-equity",
        "path": "/brooklyn/east-flatbush-home-equity",
        "nav_label": "East Flatbush & Flatbush",
        "hub_blurb": (
            "Second mortgages, HELOCs, and creative purchase or refinance structures for "
            "1–4 family owners and buyers, including non-traditional income. ZIPs 11203, 11226, and 11210."
        ),
        "title": "East Flatbush & Flatbush Home Equity, HELOC & Second Mortgage | HomeWorth",
        "description": (
            "Second mortgages, HELOCs, and purchase or refinance options for East Flatbush and "
            "Flatbush 1–4 family owners and buyers in 11203, 11226, and 11210, including "
            "non-traditional income and files that miss automated underwriting."
        ),
        "h1": "East Flatbush and Flatbush home equity, second mortgages, and flexible purchase paths",
        "eyebrow": "East Flatbush 11203 · Flatbush 11226 and 11210",
        "kicker": "Primary angle: second liens and purchase files that miss the automated box",
        "hero_lead": (
            "Second mortgages, HELOCs, and flexible purchase paths for East Flatbush and Flatbush owners and buyers."
        ),
        "glance": {
            "place": "East Flatbush 11203 · Flatbush 11226 and 11210",
            "angle": "Second mortgage, HELOC, and flexible purchase or refinance",
            "property": "1–4 family homes, including first-time buyer files",
        },
        "intro": [
            (
                [
                    "East Flatbush and Flatbush are full of 1–4 family houses: detached and "
                    "semi-attached homes, two-families, and small multi-family buildings on lots "
                    "that do not look like a ",
                    a("Park Slope", "/brooklyn/park-slope-dscr-loans"),
                    " brownstone row or a ",
                    a("Williamsburg", "/brooklyn/williamsburg-investment-property-heloc"),
                    " condo. "
                    "Owners here ask about second mortgages and ",
                    a("Brooklyn HELOC options", "/brooklyn/heloc"),
                    ". Buyers ask about purchase "
                    "and refinance structures when income is non-traditional or when an automated "
                    "underwriting system does not approve a file that still has a coherent story. "
                    "Nearby ",
                    a("Bed-Stuy", "/brooklyn/bed-stuy-brownstone-heloc"),
                    " and the ",
                    a("Brooklyn", "/brooklyn"),
                    " hub cover related equity questions.",
                ]
            ),
            (
                "This page covers both sides of that local mix. Existing owners can review a "
                "second mortgage or HELOC against a 11203, 11226, or 11210 house. First-time "
                "and move-up buyers can review purchase and refinance options when W-2s, "
                "standard tax-return income, or automated findings are not the whole picture. "
                "The common thread is a 1–4 family property and a file that needs a human "
                "underwriting path, not a one-click approval."
            ),
        ],
        "scenarios_heading": "East Flatbush and Flatbush owners and buyers this page is for",
        "scenarios": [
            {
                "title": "Current owner who wants a second mortgage or HELOC",
                "body": (
                    "An East Flatbush owner may need a closed-end second mortgage for a known "
                    "amount, or a HELOC if draws will happen over time. Both can sit behind "
                    "an existing first mortgage where eligible. The choice follows the cash "
                    "need: one disbursement versus a revolving line."
                ),
            },
            {
                "title": "First-time buyer whose file misses automated underwriting",
                "body": (
                    "A Flatbush first-time buyer can have stable income that still fails an "
                    "automated pass: mixed deposits, a thin traditional credit file, or a "
                    "1–4 family house the buyer will occupy while renting other units. Those "
                    "files need a purchase review that can look past a single automated finding."
                ),
            },
            {
                "title": "Non-traditional income on a 1–4 family refinance",
                "body": (
                    [
                        "Some 11203, 11226, and 11210 owners are paid in ways a standard W-2 "
                        "package does not capture cleanly. A refinance or equity request can "
                        "still be reviewed when the income can be documented in a form the "
                        "program accepts. Non-traditional does not mean undocumented. ",
                        a("Self-employed mortgages", "/brooklyn/self-employed-mortgages"),
                        " and ",
                        a("bank-statement", "/guides/bank-statement-non-qm-mortgages-ny-nj-fl"),
                        " reviews are the usual documentation paths.",
                    ]
                ),
            },
        ],
        "how_heading": "How it works for East Flatbush and Flatbush owners and buyers",
        "how_intro": (
            "Say first whether you already own the house or you are trying to buy it. The "
            "product set changes at that fork."
        ),
        "how_steps": [
            {
                "title": "Owner: second mortgage or HELOC",
                "body": (
                    "If you already own in East Flatbush or Flatbush, the equity review asks "
                    "for the first-mortgage balance, the property type, and whether you need "
                    "a lump-sum second mortgage or a line. Keeping the first lien is usually "
                    "part of that request."
                ),
            },
            {
                "title": "Buyer: purchase path for a 1–4 family",
                "body": (
                    "If you are buying, the review covers occupancy, down payment source, "
                    "and how income will be documented. A two-family the buyer will live in "
                    "is a different purchase than a house bought only as a rental."
                ),
            },
            {
                "title": "Flag non-traditional income early",
                "body": (
                    "If pay is not a simple W-2, say so at the start. Bank deposits, contract "
                    "income, or mixed household income can still be reviewed when the program "
                    "allows those documents. Hiding the income type only slows the file."
                ),
            },
            {
                "title": "Treat an automated decline as a starting point",
                "body": (
                    "An automated underwriting miss is not the end of a Flatbush purchase or "
                    "refinance conversation. It does mean the file needs another allowed path "
                    "and a complete document set. Eligibility is still decided on credit, "
                    "capacity, and the property."
                ),
            },
        ],
        "compare_heading": "Second mortgage versus HELOC versus a new first loan in East Flatbush",
        "compare_body": [
            "A closed-end second mortgage typically funds a set amount once and then amortizes. "
            "A HELOC is a line that can be drawn, repaid, and drawn again, where the program "
            "allows it. Both are usually second liens, so the existing first mortgage can stay. "
            "A purchase mortgage or a ",
            a("cash-out refinance", "/guides/heloc-vs-cash-out-refinance-brooklyn"),
            " is a first-lien loan: it is the tool "
            "for buying the house or replacing the current first mortgage, not for adding a "
            "small equity lien behind it. East Flatbush and Flatbush borrowers should pick the "
            "lien position first, then the documentation path.",
        ],
        "faqs": [
            {
                "q": "What is a second mortgage for an East Flatbush homeowner?",
                "a": (
                    "A second mortgage is a separate loan secured by the house, usually behind "
                    "the existing first mortgage. For an East Flatbush owner, it can provide a "
                    "lump sum while the first lien stays in place, where combined loan-to-value "
                    "and the rest of the file meet program rules. It is not the same as "
                    "refinancing the first mortgage."
                ),
            },
            {
                "q": "Can first-time buyers in Flatbush still be reviewed if automated underwriting declines them?",
                "a": (
                    "Yes, a decline or refer from an automated system can still be reviewed "
                    "on a manual or alternative program path, where eligible. The buyer still "
                    "needs supportable income, credit, assets, and a property that meets "
                    "guidelines. Automated findings are one input, not the only possible path."
                ),
            },
            {
                "q": "Do non-traditional income structures work for 11203, 11226, and 11210?",
                "a": (
                    "They can, when the income can be documented in a form the chosen program "
                    "accepts. East Flatbush and Flatbush files sometimes include mixed deposits, "
                    "contract work, or household income that is not a single W-2. The ZIP code "
                    "does not create a special income rule; the documentation path does."
                ),
            },
            {
                "q": "Can I buy a 1–4 family in East Flatbush if I will live in one unit and rent the others?",
                "a": (
                    "Owner-occupied 1–4 family purchases are a standard request in this housing "
                    "stock. Occupancy, reserves, and whether rent from the other units can be "
                    "counted depend on the program. Say that you will live in the house so the "
                    "file is not treated as a pure investment purchase."
                ),
            },
            {
                "q": "How is a second mortgage different from replacing my first loan?",
                "a": (
                    "A second mortgage or HELOC adds a lien and usually leaves the first "
                    "mortgage in place. Replacing the first loan means a refinance: the old "
                    "first mortgage is paid off and a new first mortgage takes its place. "
                    "East Flatbush owners who only need extra funds, and who want to keep "
                    "the current first lien, should start with the second-lien comparison."
                ),
            },
        ],
        "illustrative_scenarios": [
            {
                "title": "Example: East Flatbush 2-family, closed-end second mortgage",
                "body": (
                    "Illustrative example, not a quote: an owner of a 2-family in 11203 needs a "
                    "known lump sum and wants the first mortgage to stay. A closed-end second "
                    "mortgage is compared with a HELOC. Combined loan-to-value and occupancy still apply."
                ),
            },
            {
                "title": "Example: Flatbush first-time buyer, owner-occupied 2-family",
                "body": (
                    "Illustrative example, not a quote: a first-time buyer in 11226 will live in "
                    "one unit of a 2-family and rent the other. Occupancy, down-payment source, and "
                    "whether rent can be counted depend on the program. An automated finding is one input."
                ),
            },
            {
                "title": "Example: 3-family refinance with non-traditional income",
                "body": (
                    "Illustrative example, not a quote: a 11210 owner of a 3-family is paid through "
                    "mixed deposits rather than a single W-2. A refinance or equity request can still "
                    "be reviewed when the income can be documented in a form the program accepts."
                ),
            },
        ],
        "related": [
            "borough-park-self-employed-mortgage",
            "bed-stuy-brownstone-heloc",
            "crown-heights-heloc",
        ],
        "service_hubs": ["heloc", "self-employed-mortgages"],
        "cta_copy": (
            "Open HomeWorth with the East Flatbush or Flatbush address, or call to talk through a "
            "second mortgage, a HELOC, or a purchase file that did not clear automated underwriting."
        ),
        "start_source": "geo-east-flatbush",
        "area_served": [
            {"name": "East Flatbush", "zips": ["11203"]},
            {"name": "Flatbush", "zips": ["11226", "11210"]},
        ],
        "service_type": "Second mortgage, HELOC, and purchase or refinance",
    },
}


SERVICE_HUBS: dict[str, dict] = {
    "heloc": {
        "slug": "heloc",
        "path": "/brooklyn/heloc",
        "nav_label": "Brooklyn HELOCs",
        "hub_blurb": (
            "Home equity lines of credit for Brooklyn owners who want to keep an existing first "
            "mortgage, including automated valuation options, interest-only draw periods, lines "
            "up to $750,000, self-employed reviews, and investment-property HELOCs where eligible."
        ),
        "title": "Home Equity Lenders in Brooklyn, NY | Brooklyn HELOC | HomeWorth",
        "description": (
            "Home equity lenders in Brooklyn, NY and Brooklyn home equity line of credit options "
            "for 1–4 family owners: second-lien lines that can leave a first mortgage in place, "
            "automated valuation where eligible, interest-only draw periods, lines up to $750,000, "
            "self-employed documentation, and investment-property HELOCs."
        ),
        "h1": "Home equity lenders in Brooklyn, NY and Brooklyn home equity line of credit options",
        "eyebrow": "Brooklyn HELOC · HomeWorth",
        "kicker": "Brooklyn home equity line of credit · revolving home equity, not a refinance",
        "hero_lead": (
            "Home equity lenders in Brooklyn, NY review a Brooklyn home equity line of credit for homeowners and investors who want to tap equity without replacing the first mortgage."
        ),
        "glance": {
            "place": "Brooklyn neighborhoods, NYC boroughs, and NY / NJ / CT / FL files where licensed",
            "angle": "Second-lien HELOC that can leave the first mortgage in place",
            "property": "1–4 family homes, townhouses, and eligible investment properties",
        },
        "intro": [
            (
                "Home equity lenders in Brooklyn, NY usually start with remaining equity behind the "
                "current loan. A Brooklyn home equity line of credit is typically a second lien. "
                "New York City home equity line of credit reviews use the same first facts: occupancy, "
                "combined loan-to-value, and whether the first mortgage should stay. For a Brooklyn "
                "owner who already has a first mortgage, the HELOC conversation is about combined "
                "loan-to-value, occupancy, and whether a revolving line fits the cash need. "
                "The first-mortgage rate and remaining term can stay as they are when the file meets "
                "program rules."
            ),
            (
                [
                    "Where eligible, revolving lines up to $750,000 may be available. Interest-only "
                    "payments during a draw period, automated or virtual appraisal options, ",
                    a("self-employed HELOC", "/guides/self-employed-heloc-brooklyn-ny"),
                    " income reviews, and ",
                    a("investment-property HELOCs", "/brooklyn/investment-property-heloc"),
                    " may also be available. Those features "
                    "are program-specific. They are not automatic on every Brooklyn file. Neighborhood "
                    "guides for ",
                    a("Crown Heights", "/brooklyn/crown-heights-heloc"),
                    ", ",
                    a("Bedford-Stuyvesant", "/brooklyn/bed-stuy-brownstone-heloc"),
                    ", ",
                    a("Williamsburg", "/brooklyn/williamsburg-investment-property-heloc"),
                    ", and ",
                    a("East Flatbush", "/brooklyn/east-flatbush-home-equity"),
                    " cover "
                    "the local housing stock behind this product. The ",
                    a("Brooklyn", "/brooklyn"),
                    " hub also links ",
                    a("Borough Park", "/brooklyn/borough-park-self-employed-mortgage"),
                    " and ",
                    a("Park Slope", "/brooklyn/park-slope-dscr-loans"),
                    ".",
                ]
            ),
        ],
        "sections": [
            {
                "h2": "Home equity lenders in Brooklyn, NY",
                "body": [
                    (
                        "People comparing home equity lenders in Brooklyn, NY are usually "
                        "asking whether a Brooklyn home equity line of credit, a closed-end "
                        "second mortgage, or a cash-out refinance fits the house and the current "
                        "first loan. This hub stays on the HELOC path: a revolving second lien "
                        "that can leave the first mortgage in place when combined loan-to-value, "
                        "occupancy, credit, and property type meet program rules. New York City "
                        "home equity line of credit files outside Brooklyn can still start here "
                        "when the question is a second lien rather than a refinance. Apartment, "
                        "condo, and 1–4 family files are reviewed on their own building facts. "
                        "Eligibility is decided on the full file, not on a product name alone."
                    ),
                ],
            },
        ],
        "scenarios_heading": "Brooklyn HELOC situations this hub is written for",
        "scenarios": [
            {
                "title": "Owner-occupied 1–4 family, first mortgage kept",
                "body": (
                    "A household on a Crown Heights limestone, a Bed-Stuy brownstone, or an East "
                    "Flatbush two-family may have equity behind a first mortgage they want to keep. "
                    "A HELOC can be reviewed as a separate line for repairs, reserves, or a staged "
                    "project, subject to eligibility."
                ),
            },
            {
                "title": "Self-employed owner who needs a line, not a new first loan",
                "body": (
                    [
                        "Some Brooklyn owners are paid through a business. A self-employed HELOC review "
                        "may use tax returns, ",
                        a("bank statements", "/guides/bank-statement-non-qm-mortgages-ny-nj-fl"),
                        ", or another allowed document set where "
                        "eligible. Alternative documentation changes how income is read. It does not "
                        "remove credit or property requirements. Purchase and refinance files sit on the ",
                        a("self-employed mortgages", "/brooklyn/self-employed-mortgages"),
                        " hub.",
                    ]
                ),
            },
            {
                "title": "Investment property HELOC behind an investor first mortgage",
                "body": (
                    "A Williamsburg condo or a Crown Heights 2–4 family held as a rental can be a "
                    "different HELOC file from a primary residence. Occupancy, vacancy, and condo "
                    "association rules matter. The investment-property HELOC hub covers that path "
                    "in more detail."
                ),
            },
        ],
        "how_heading": "How a Brooklyn HELOC review usually proceeds",
        "how_intro": (
            "The sequence stays on the existing first lien and the equity behind it."
        ),
        "how_steps": [
            {
                "title": "Start with the address, occupancy, and first-mortgage balance",
                "body": (
                    "Share the Brooklyn address, whether the building is 1–4 family, and the current "
                    "first-mortgage balance. The review looks at equity behind that loan."
                ),
            },
            {
                "title": "Match occupancy to a primary or investment HELOC path",
                "body": (
                    "A primary residence and a rental are underwritten differently. Say whether you "
                    "live in the house, rent part of it, or hold it only as a rental."
                ),
            },
            {
                "title": "Ask which valuation and payment options apply",
                "body": (
                    "Where eligible, an automated or virtual appraisal may be used, and interest-only "
                    "payments may be available on the drawn balance during the draw period. Those "
                    "features depend on the program and the property."
                ),
            },
            {
                "title": "Draw only what the project needs",
                "body": (
                    "A revolving line lets an owner borrow, repay, and borrow again up to the approved "
                    "limit, where the program allows it. A $750,000 figure is a program ceiling, not "
                    "an amount every owner will receive."
                ),
            },
        ],
        "compare_heading": "HELOC versus cash-out refinance on a Brooklyn house",
        "compare_body": (
            [
                "A ",
                a("cash-out refinance", "/guides/heloc-vs-cash-out-refinance-brooklyn"),
                " replaces the first mortgage. That can make sense when the current "
                "first loan should be replaced anyway. It also gives up the existing first-lien rate and "
                "resets the loan. A HELOC typically adds a second lien so the first mortgage can remain. "
                "Bed-Stuy owners who want that comparison on a brownstone can use the Bedford-Stuyvesant "
                "guide. This hub does not quote rates.",
            ]
        ),
        "faqs": [
            {
                "q": "Can a Brooklyn HELOC leave my existing first mortgage in place?",
                "a": (
                    "Often that is the point of the HELOC review. A home equity line is typically a "
                    "second lien, so the existing first mortgage can remain if combined loan-to-value, "
                    "credit, occupancy, and property type meet program rules. Eligibility is decided "
                    "on the full file."
                ),
            },
            {
                "q": "Are Brooklyn HELOC lines up to $750,000 available?",
                "a": (
                    "Where eligible, revolving HELOC lines up to $750,000 may be available. The "
                    "approved amount depends on value, existing liens, credit, income or another "
                    "qualifying method, and the property. The ceiling is not an amount every owner receives."
                ),
            },
            {
                "q": "Can an automated or virtual appraisal be used on a Brooklyn HELOC?",
                "a": (
                    "Some HELOC programs allow an automated or virtual appraisal instead of a "
                    "traditional appraisal, where eligible. Whether that option applies depends on "
                    "the property, the line amount, and current program rules."
                ),
            },
            {
                "q": "Do Brooklyn HELOCs offer an interest-only draw period?",
                "a": (
                    "Interest-only payments on the drawn balance may be available during a draw "
                    "period, where the program allows them. After the draw period, repayment terms "
                    "follow the note. Payment structure is product-specific."
                ),
            },
            {
                "q": "What do home equity lenders in Brooklyn, NY usually review first?",
                "a": (
                    "Home equity lenders in Brooklyn, NY usually start with the address, "
                    "occupancy, estimated value, current liens, and whether the first mortgage "
                    "should stay in place. Combined loan-to-value, credit, income or another "
                    "qualifying method, and property type decide whether a HELOC or another "
                    "equity structure can be reviewed. Eligibility is decided on the full file."
                ),
            },
            {
                "q": "Can I open a HELOC on a Brooklyn investment property?",
                "a": (
                    [
                        "Investment-property HELOCs may be reviewed where eligible. Occupancy as a rental, "
                        "vacancy, condo rules, and combined loan-to-value can differ from a primary "
                        "residence. See the investment-property HELOC hub and the Williamsburg guide. "
                        "Rented or vacant files are also covered in the ",
                        a("investment property HELOC", "/guides/investment-property-heloc-vacant-or-rented"),
                        " guide. Rental purchases qualified on cash flow belong with ",
                        a("Brooklyn DSCR loans", "/brooklyn/dscr-loans"),
                        ".",
                    ]
                ),
            },
        ],
        "related_neighborhoods": [
            "crown-heights-heloc",
            "bed-stuy-brownstone-heloc",
            "williamsburg-investment-property-heloc",
            "east-flatbush-home-equity",
            "borough-park-self-employed-mortgage",
            "park-slope-dscr-loans",
        ],
        "related_hubs": [
            "investment-property-heloc",
            "self-employed-mortgages",
            "dscr-loans",
        ],
        "cta_copy": (
            "Open HomeWorth with the Brooklyn address, or call to talk through occupancy and whether "
            "the first mortgage should stay in place."
        ),
        "start_source": "geo-brooklyn-heloc",
        "service_type": "Home equity line of credit",
        "area_served": [
            {"name": "Brooklyn", "zips": ["11213", "11216", "11221", "11233", "11203"]},
        ],
    },
    "dscr-loans": {
        "slug": "dscr-loans",
        "path": "/brooklyn/dscr-loans",
        "nav_label": "Brooklyn DSCR loans",
        "hub_blurb": (
            "DSCR rental property loans for Brooklyn investors who want qualification based mainly "
            "on the property's rent rather than personal tax-return income."
        ),
        "title": "Brooklyn DSCR Loans | Rental Property Cash Flow | HomeWorth",
        "description": (
            "Brooklyn DSCR rental property loans for 1–4 unit brownstones, townhouses, and small "
            "multifamily buildings, qualified primarily on property cash flow in Park Slope, "
            "Williamsburg, Bed-Stuy, Crown Heights, and nearby neighborhoods."
        ),
        "h1": "Brooklyn DSCR loans qualified mainly on rental cash flow",
        "eyebrow": "Brooklyn DSCR · HomeWorth",
        "kicker": "Loan-type hub: qualify the rental on its own rent",
        "hero_lead": (
            "DSCR rental property loans for Brooklyn investors whose buildings collect rent that can be compared with the proposed payment."
        ),
        "glance": {
            "place": "Brooklyn rental neighborhoods, including Park Slope, Williamsburg, Bed-Stuy, and Crown Heights",
            "angle": "DSCR loan qualified mainly on property cash flow",
            "property": "1–4 unit brownstones, townhouses, condos, and small multifamily rentals",
        },
        "intro": [
            (
                [
                    "A DSCR loan looks first at whether a rental's rent covers the proposed housing "
                    "payment, using a debt-service coverage ratio. Personal tax returns are not the main "
                    "qualifying tool on that path. Brooklyn investors often have complex returns even "
                    "when a ",
                    a("Park Slope", "/brooklyn/park-slope-dscr-loans"),
                    " brownstone, a ",
                    a("Williamsburg", "/brooklyn/williamsburg-investment-property-heloc"),
                    " condo, or a ",
                    a("Bed-Stuy", "/brooklyn/bed-stuy-brownstone-heloc"),
                    " 2–4 family "
                    "collects enough rent to carry the debt. The multi-state rules are in the ",
                    a("DSCR rental property loans", "/guides/dscr-rental-property-loans-ny-nj-fl"),
                    " guide.",
                ]
            ),
            (
                [
                    "DSCR is usually a first-lien mortgage used to buy a rental or replace its main "
                    "loan. It is not the same product as an ",
                    a("investment-property HELOC", "/brooklyn/investment-property-heloc"),
                    ", which is a line "
                    "that can sit behind an existing investor mortgage. Neighborhood guides for Park "
                    "Slope and Williamsburg cover local unit mix, vacancy, and condo versus townhouse rules. "
                    "The ",
                    a("Brooklyn", "/brooklyn"),
                    " hub also links ",
                    a("Crown Heights", "/brooklyn/crown-heights-heloc"),
                    " and ",
                    a("Brooklyn HELOC options", "/brooklyn/heloc"),
                    " when the first mortgage should stay.",
                ]
            ),
        ],
        "scenarios_heading": "Brooklyn rental files that usually start as a DSCR question",
        "scenarios": [
            {
                "title": "1–4 unit brownstone or townhouse held as a rental",
                "body": (
                    "A Park Slope or Bed-Stuy brownstone with one to four units can be reviewed as "
                    "a DSCR rental if leases or market rent support the payment. The question is "
                    "coverage on that building."
                ),
            },
            {
                "title": "Investor with several properties and busy personal returns",
                "body": (
                    "Some Brooklyn owners hold more than one rental. Personal returns may include "
                    "depreciation and other properties. DSCR underwriting can keep the conversation "
                    "on this building's rent and proposed payment, where the program allows it."
                ),
            },
            {
                "title": "Purchase or refinance of the rental's main loan",
                "body": (
                    "Buying another Brooklyn rental, or replacing the first mortgage on a Crown "
                    "Heights or Williamsburg rental, is a DSCR first-lien question. Tapping equity "
                    "while keeping that first mortgage is an investment HELOC question."
                ),
            },
        ],
        "how_heading": "How a Brooklyn DSCR review usually proceeds",
        "how_intro": (
            "DSCR is a property-cash-flow test. The steps stay on the rental, not on a primary-residence income package."
        ),
        "how_steps": [
            {
                "title": "Identify the building and the rent",
                "body": (
                    "Share the Brooklyn address, unit count, and whether each unit is leased. Current "
                    "leases, or a rent estimate the program accepts, are the starting point for coverage."
                ),
            },
            {
                "title": "Compare rent to the proposed payment",
                "body": (
                    "The DSCR calculation asks whether rental income covers principal, interest, "
                    "taxes, insurance, and association dues as the program defines the payment. The "
                    "exact threshold is product-specific."
                ),
            },
            {
                "title": "Decide purchase, refinance, or a separate equity line",
                "body": (
                    "Buying a rental, refinancing a DSCR loan, and opening an investment HELOC are "
                    "separate requests. Say which one you need so the review does not mix a cash-flow "
                    "mortgage with a second-lien line."
                ),
            },
            {
                "title": "Confirm reserves, credit, and property condition",
                "body": (
                    "Even when personal income is not the main qualifier, DSCR programs still review "
                    "credit, reserves, valuation, and whether the brownstone, condo, or townhouse "
                    "meets property standards."
                ),
            },
        ],
        "compare_heading": "DSCR financing versus an investment-property HELOC in Brooklyn",
        "compare_body": (
            "A DSCR loan is usually a first-lien mortgage on the rental, sized and qualified on that "
            "property's cash flow. An investment-property HELOC is a line that can sit behind an "
            "existing investor mortgage so that first loan stays in place. Use DSCR when you need to "
            "buy or replace the rental's main financing. Ask about a HELOC when the first mortgage "
            "should stay and you only need access to equity. They are not interchangeable."
        ),
        "faqs": [
            {
                "q": "What is a DSCR loan for a Brooklyn rental property?",
                "a": (
                    "DSCR means debt-service coverage ratio. On a Brooklyn rental, the lender compares "
                    "the property's rent with the proposed housing payment. If coverage meets the "
                    "program minimum, the loan can be reviewed primarily on that cash flow rather "
                    "than on the investor's personal tax-return income."
                ),
            },
            {
                "q": "Can I qualify a Brooklyn rental without using personal tax returns as the main income?",
                "a": (
                    "That is the usual reason investors ask about DSCR. Where eligible, the property's "
                    "cash flow is the primary income test. Credit, reserves, and property review still "
                    "apply. DSCR is not a no-document loan."
                ),
            },
            {
                "q": "Do DSCR loans work for 2–4 unit buildings in Brooklyn?",
                "a": (
                    "Brooklyn DSCR reviews on this hub are aimed at 1–4 unit brownstones, townhouses, "
                    "condos, and small multifamily buildings. Unit count, lease status, and whether "
                    "the borrower occupies a unit all matter."
                ),
            },
            {
                "q": "Does a vacant Brooklyn rental still qualify for DSCR?",
                "a": (
                    [
                        "Vacancy changes the cash-flow picture. Some DSCR programs can use a market-rent "
                        "estimate when a unit is empty; others want a lease in place. The rent source the "
                        "program accepts is the deciding detail. Vacant or rented equity lines are covered "
                        "in the ",
                        a("investment property HELOC", "/guides/investment-property-heloc-vacant-or-rented"),
                        " guide.",
                    ]
                ),
            },
            {
                "q": "Is a DSCR loan the same as an investment-property HELOC?",
                "a": (
                    "No. DSCR is typically first-lien financing for a purchase or refinance of the "
                    "rental. An investment-property HELOC is typically a second lien used when the "
                    "existing investor mortgage should stay in place."
                ),
            },
        ],
        "related_neighborhoods": [
            "park-slope-dscr-loans",
            "williamsburg-investment-property-heloc",
            "bed-stuy-brownstone-heloc",
            "crown-heights-heloc",
            "east-flatbush-home-equity",
            "borough-park-self-employed-mortgage",
        ],
        "related_hubs": [
            "investment-property-heloc",
            "heloc",
            "self-employed-mortgages",
        ],
        "cta_copy": (
            "Open HomeWorth with the Brooklyn rental address, or call to talk through unit count, "
            "rent coverage, and whether DSCR or an investment HELOC is the right first question."
        ),
        "start_source": "geo-brooklyn-dscr",
        "service_type": "DSCR rental property loan",
        "area_served": [
            {"name": "Brooklyn", "zips": ["11215", "11217", "11211", "11216"]},
        ],
    },
    "self-employed-mortgages": {
        "slug": "self-employed-mortgages",
        "path": "/brooklyn/self-employed-mortgages",
        "nav_label": "Brooklyn self-employed mortgages",
        "hub_blurb": (
            "Bank-statement, Non-QM, and self-employed mortgage or HELOC options for Brooklyn "
            "business owners whose tax returns do not show full cash flow."
        ),
        "title": "Brooklyn Self-Employed & Bank-Statement Mortgages | HomeWorth",
        "description": (
            "Bank-statement, self-employed, and Non-QM mortgage options for Brooklyn business owners "
            "in Borough Park, Crown Heights, East Flatbush, and nearby neighborhoods whose tax "
            "returns do not capture full cash flow."
        ),
        "h1": "Brooklyn self-employed and bank-statement mortgages",
        "eyebrow": "Brooklyn self-employed · HomeWorth",
        "kicker": "Loan-type hub: document cash flow when tax returns understate it",
        "hero_lead": (
            "Bank-statement, Non-QM, and self-employed HELOC options for Brooklyn owners whose tax returns understate cash flow."
        ),
        "glance": {
            "place": "Brooklyn neighborhoods with many owner-operators, including Borough Park, Crown Heights, and East Flatbush",
            "angle": "Bank-statement, Non-QM, and self-employed HELOC or mortgage",
            "property": "1–4 family and owner-occupied multi-family homes",
        },
        "intro": [
            (
                [
                    "Conventional underwriting leans on tax returns. After legitimate business deductions, "
                    "those returns can show less income than a Brooklyn household actually uses to carry "
                    "a 1–4 family or owner-occupied multi-family home. ",
                    a("Borough Park", "/brooklyn/borough-park-self-employed-mortgage"),
                    " and Midwood have a "
                    "high concentration of owner-operators. ",
                    a("Crown Heights", "/brooklyn/crown-heights-heloc"),
                    " and ",
                    a("East Flatbush", "/brooklyn/east-flatbush-home-equity"),
                    " files also "
                    "include mixed deposits and contract income.",
                ]
            ),
            (
                [
                    "This hub is about alternative documentation, not about skipping underwriting. Where "
                    "eligible, ",
                    a("bank-statement mortgages", "/guides/bank-statement-non-qm-mortgages-ny-nj-fl"),
                    ", other Non-QM paths, and ",
                    a("self-employed HELOC", "/guides/self-employed-heloc-brooklyn-ny"),
                    " reviews can look at deposits and business cash flow instead of relying only on W-2s "
                    "or tax-return net income. Traditional full-doc loans remain an option when the "
                    "returns already support the request. The Borough Park neighborhood guide covers "
                    "local property types in more detail. A revolving line can also be reviewed with ",
                    a("Brooklyn HELOC options", "/brooklyn/heloc"),
                    ", with the rest of the ",
                    a("Brooklyn", "/brooklyn"),
                    " set nearby.",
                ]
            ),
        ],
        "scenarios_heading": "Brooklyn self-employed files that usually need a documentation review",
        "scenarios": [
            {
                "title": "Business owner whose returns are reduced by write-offs",
                "body": (
                    "A Borough Park or Midwood owner may run payroll, inventory, and vehicle costs "
                    "through the business. A bank-statement review, where eligible, looks at deposits "
                    "over a set period rather than treating the tax-return bottom line as the only "
                    "income story."
                ),
            },
            {
                "title": "Self-employed HELOC while the first mortgage stays",
                "body": (
                    "Some owners do not want a new first mortgage. They want a line against equity "
                    "in a Crown Heights or East Flatbush home. Self-employed HELOC programs may use "
                    "alternative income documents where eligible."
                ),
            },
            {
                "title": "Purchase or refinance with non-traditional income",
                "body": (
                    "An East Flatbush or Flatbush buyer may have mixed deposits or contract income "
                    "that a standard W-2 package does not capture cleanly. The file can still be "
                    "reviewed when the income can be documented in a form the program accepts."
                ),
            },
        ],
        "how_heading": "How a Brooklyn self-employed mortgage review usually proceeds",
        "how_intro": (
            "The work is matching the income documents you actually have to a program that is allowed to read them."
        ),
        "how_steps": [
            {
                "title": "Separate tax-return income from deposit history",
                "body": (
                    "Bring a clear picture of how the business is paid: personal accounts, business "
                    "accounts, or a mix. The review starts with what a conventional underwriter would "
                    "see, then whether a bank-statement or other Non-QM path is a better fit."
                ),
            },
            {
                "title": "Choose purchase, refinance, or HELOC",
                "body": (
                    "A purchase, a refinance of an existing Brooklyn home, and a HELOC behind a "
                    "current mortgage are three different requests. Self-employed documentation can "
                    "apply to more than one of them, where eligible."
                ),
            },
            {
                "title": "Confirm the property is 1–4 family or owner-occupied multi-family",
                "body": (
                    "These programs are discussed here for 1–4 family homes and owner-occupied "
                    "multi-family houses typical of Brooklyn neighborhoods. Larger or purely "
                    "commercial buildings are a different conversation."
                ),
            },
            {
                "title": "Expect a full credit and property review",
                "body": (
                    "Alternative documentation changes how income is read. It does not remove credit, "
                    "equity, occupancy, or property-condition requirements. Terms depend on the "
                    "borrower and the house."
                ),
            },
        ],
        "compare_heading": "Bank-statement and Non-QM versus a standard W-2 mortgage in Brooklyn",
        "compare_body": (
            "A standard mortgage usually wants W-2s, pay stubs, and tax returns that already support "
            "the payment. A bank-statement or other Non-QM loan is built for borrowers whose "
            "qualifying income is clearer in deposits than in taxable net income. Neither path is "
            "automatically cheaper. The right file is the one whose documents match the program. If "
            "the tax returns already work, a conventional loan may still be the cleaner review."
        ),
        "faqs": [
            {
                "q": "Can I qualify for a Brooklyn mortgage if I am self-employed?",
                "a": (
                    "Self-employed purchase, refinance, and HELOC reviews are available where eligible. "
                    "The lender still needs a supportable income picture, which may come from tax "
                    "returns, bank statements, or another allowed document set."
                ),
            },
            {
                "q": "What is a bank-statement mortgage for a Brooklyn business owner?",
                "a": (
                    "A bank-statement mortgage is a Non-QM path that can qualify income from personal "
                    "or business deposits over a stated period, instead of relying only on tax-return "
                    "net income. Program rules set the statement window and how deposits are counted."
                ),
            },
            {
                "q": "Do I need W-2s if my Brooklyn tax returns show lower income after deductions?",
                "a": (
                    "Not every eligible path requires W-2s. Some bank-statement and Non-QM programs "
                    "are built for borrowers without traditional wage documents. Other programs still "
                    "want returns even if they also review statements."
                ),
            },
            {
                "q": "Can a self-employed Brooklyn owner open a HELOC?",
                "a": (
                    "Self-employed HELOC reviews are available where eligible. Being self-employed "
                    "does not by itself approve or decline the line. Income documentation, credit, "
                    "occupancy, and combined loan-to-value still apply."
                ),
            },
            {
                "q": "Is a Non-QM loan the same as a conventional Brooklyn mortgage?",
                "a": (
                    "No. Conventional loans follow agency documentation and income rules. Non-QM "
                    "loans, including many bank-statement programs, use a different rule set. They "
                    "still require underwriting. They are an alternative path, not a waiver of qualification."
                ),
            },
        ],
        "related_neighborhoods": [
            "borough-park-self-employed-mortgage",
            "crown-heights-heloc",
            "east-flatbush-home-equity",
            "bed-stuy-brownstone-heloc",
            "park-slope-dscr-loans",
            "williamsburg-investment-property-heloc",
        ],
        "related_hubs": [
            "heloc",
            "dscr-loans",
            "investment-property-heloc",
        ],
        "cta_copy": (
            "Open HomeWorth with the Brooklyn address, or call to talk through self-employed "
            "documents, bank statements, and whether a HELOC or mortgage fits."
        ),
        "start_source": "geo-brooklyn-self-employed",
        "service_type": "Self-employed and bank-statement mortgage",
        "area_served": [
            {"name": "Brooklyn", "zips": ["11219", "11204", "11230", "11203"]},
        ],
    },
    "investment-property-heloc": {
        "slug": "investment-property-heloc",
        "path": "/brooklyn/investment-property-heloc",
        "nav_label": "NYC & Brooklyn investment property HELOCs",
        "hub_blurb": (
            "Investment-property HELOCs for NYC and Brooklyn rental owners who want to tap equity "
            "without refinancing an existing investor first mortgage, including vacant rentals where eligible."
        ),
        "title": "NYC & Brooklyn Investment Property HELOC | HomeWorth",
        "description": (
            "Investment-property HELOC options for NYC and Brooklyn condo, townhouse, and 1–4 family "
            "rental owners in Williamsburg, Park Slope, Bed-Stuy, Crown Heights, and nearby areas "
            "who want to tap equity without refinancing an investor mortgage."
        ),
        "h1": "NYC and Brooklyn investment-property HELOCs",
        "eyebrow": "Investment property HELOC · NYC & Brooklyn",
        "kicker": "Loan-type hub: tap rental equity without rewriting the investor first mortgage",
        "hero_lead": (
            "Investment-property HELOC options for NYC and Brooklyn rental owners who want to keep an existing investor mortgage."
        ),
        "glance": {
            "place": "NYC five boroughs, with Brooklyn guides for Williamsburg, Park Slope, Bed-Stuy, and Crown Heights",
            "angle": "Investment-property HELOC behind an existing investor first mortgage",
            "property": "Condo, townhouse, mixed-use, and 1–4 family rentals",
        },
        "intro": [
            (
                [
                    "An investment-property HELOC is a line that can sit behind an existing investor "
                    "first mortgage so equity can be used without replacing that loan, where eligible. "
                    "NYC and Brooklyn rentals include ",
                    a("Williamsburg", "/brooklyn/williamsburg-investment-property-heloc"),
                    " condos, Greenpoint townhouses, ",
                    a("Park Slope", "/brooklyn/park-slope-dscr-loans"),
                    " brownstones, and ",
                    a("Crown Heights", "/brooklyn/crown-heights-heloc"),
                    " or ",
                    a("Bed-Stuy", "/brooklyn/bed-stuy-brownstone-heloc"),
                    " 2–4 family houses. Many of those "
                    "properties already have investor mortgages the owner does not want to refinance.",
                ]
            ),
            (
                [
                    a("Non-owner-occupied investment property HELOC", "/guides/investment-property-heloc-vacant-or-rented"),
                    " rules cover vacant or rented homes in New York, New Jersey, and Florida. Condo "
                    "HELOC rules can be tighter than 1–4 family rules. ",
                    a("DSCR", "/brooklyn/dscr-loans"),
                    " financing is the companion "
                    "path when the investor needs a new or replacement rental mortgage qualified on "
                    "property cash flow rather than a second-lien line. Primary-residence ",
                    a("Brooklyn HELOC options", "/brooklyn/heloc"),
                    " should not be assumed on a rental. ",
                    a("East Flatbush", "/brooklyn/east-flatbush-home-equity"),
                    " and the ",
                    a("Brooklyn", "/brooklyn"),
                    " hub cover related 1–4 family files.",
                ]
            ),
        ],
        "scenarios_heading": "NYC and Brooklyn rental files that need an investment HELOC review",
        "scenarios": [
            {
                "title": "Condo investor who wants equity, not a new first mortgage",
                "body": (
                    "A Williamsburg condo held as a rental may have appreciated while the investor "
                    "mortgage stayed in place. Condo HELOC rules can include warrantability, "
                    "association documents, and investor occupancy."
                ),
            },
            {
                "title": "Vacant investment property between tenants",
                "body": (
                    "A Greenpoint, Park Slope, or wider Brooklyn rental can sit empty during turnover "
                    "or renovation. Some investment HELOC programs consider vacant investment "
                    "properties where eligible; others want a lease."
                ),
            },
            {
                "title": "2–4 family rental that may need DSCR instead",
                "body": (
                    "If the investor is buying a Bed-Stuy or Crown Heights 2–4 family, or refinancing "
                    "the main loan, DSCR may be the first-lien tool. The HELOC is for equity behind "
                    "a mortgage that should stay."
                ),
            },
        ],
        "how_heading": "How an NYC or Brooklyn investment-property HELOC review usually proceeds",
        "how_intro": (
            "Start by saying whether the property is a condo, townhouse, mixed-use building, or 1–4 family house, and whether it is leased or vacant."
        ),
        "how_steps": [
            {
                "title": "Name the collateral type",
                "body": (
                    "Condo, townhouse, mixed-use, and 1–4 family rentals are not reviewed the same "
                    "way. Williamsburg condo associations and Brooklyn townhouse lots raise different "
                    "property questions even when the loan goal is identical."
                ),
            },
            {
                "title": "Keep or replace the investor first mortgage",
                "body": (
                    "If the existing investor rate and term should stay, the HELOC path is the one "
                    "to review. If the first mortgage itself needs to be replaced or the property is "
                    "being purchased, DSCR is usually the first-lien path."
                ),
            },
            {
                "title": "Disclose vacancy and renovation status",
                "body": (
                    "A vacant investment property may still be eligible for some HELOC programs. Say "
                    "whether the unit is between tenants, under renovation, or leased."
                ),
            },
            {
                "title": "Use equity for the next rental step",
                "body": (
                    "Investors often want capital for another down payment, a unit refresh, or "
                    "reserves. The line still has to meet investment-property eligibility."
                ),
            },
        ],
        "compare_heading": "Investment HELOC versus DSCR on an NYC or Brooklyn rental",
        "compare_body": (
            "Choose the investment HELOC conversation when the rental already has a first mortgage "
            "you intend to keep and you want a line against remaining equity. Choose the DSCR "
            "conversation when you are buying the rental or replacing its main loan and want "
            "qualification based mainly on rent. A condo may fit one path and miss the other. "
            "Vacancy can do the same. The property type and the lien you want to keep decide the "
            "order of the review."
        ),
        "faqs": [
            {
                "q": "Can I get a HELOC on a Brooklyn or NYC investment condo?",
                "a": (
                    "Some programs allow HELOCs on investment condos; many are stricter than 1–4 "
                    "family lines. Association eligibility, investor occupancy, and combined "
                    "loan-to-value all matter. An investment condo HELOC is not reviewed as a "
                    "primary-residence line."
                ),
            },
            {
                "q": "Are vacant investment properties in Brooklyn eligible for a HELOC?",
                "a": (
                    "Vacant investment properties may be eligible where the HELOC program allows "
                    "them. Other programs require a lease. Vacancy can change valuation, reserves, "
                    "and whether the line can be offered at all."
                ),
            },
            {
                "q": "Can I tap rental equity without refinancing my investor first mortgage?",
                "a": (
                    "That is the HELOC use case on this hub. Where eligible, a second-lien line can "
                    "leave the existing investor mortgage in place. Combined liens still have to fit "
                    "program limits. If the first mortgage itself needs to change, a refinance or "
                    "DSCR loan is the other path."
                ),
            },
            {
                "q": "Do investment-property HELOCs work on Brooklyn 2–4 family rentals?",
                "a": (
                    "Where eligible, 2–4 family rentals in neighborhoods such as Crown Heights, "
                    "Bed-Stuy, and East Flatbush can be reviewed for an investment-property HELOC. "
                    "Unit count, lease status, and occupancy as a rental all matter."
                ),
            },
            {
                "q": "Are NYC townhouses treated differently from condos for an investment-property HELOC?",
                "a": (
                    "Yes. A Greenpoint or Park Slope townhouse is typically reviewed more like a "
                    "1–4 family or townhouse property, while a Williamsburg condo brings association "
                    "and project eligibility into the file."
                ),
            },
        ],
        "related_neighborhoods": [
            "williamsburg-investment-property-heloc",
            "park-slope-dscr-loans",
            "bed-stuy-brownstone-heloc",
            "crown-heights-heloc",
            "east-flatbush-home-equity",
            "borough-park-self-employed-mortgage",
        ],
        "related_hubs": [
            "dscr-loans",
            "heloc",
            "self-employed-mortgages",
        ],
        "cta_copy": (
            "Open HomeWorth with the rental address, or call to talk through condo versus townhouse "
            "rules, vacancy, and whether the investor first mortgage should stay."
        ),
        "start_source": "geo-brooklyn-investment-heloc",
        "service_type": "Investment property HELOC",
        "area_served": [
            {"name": "Brooklyn", "zips": ["11211", "11249", "11222", "11215"]},
        ],
    },
}


def page_by_slug(slug: str) -> dict | None:
    return PAGES.get(slug)


def service_by_slug(slug: str) -> dict | None:
    return SERVICE_HUBS.get(slug)


def all_geo_paths() -> list[str]:
    return [
        HUB["path"],
        *[hub["path"] for hub in SERVICE_HUBS.values()],
        *[page["path"] for page in PAGES.values()],
    ]


def sitemap_paths() -> list[str]:
    from .guides import guide_paths
    from .markets import market_paths

    return ["/", "/start", *all_geo_paths(), *guide_paths(), *market_paths()]


def same_as_urls() -> list[str]:
    return [url for url in SAME_AS if url]
