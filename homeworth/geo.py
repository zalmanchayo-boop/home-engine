"""Brooklyn neighborhood landing-page content.

Each page is written for that area's housing stock, ZIP codes, and loan
angle. Copy is not a shared template with the neighborhood name swapped.
"""
from __future__ import annotations

SITE = "https://myhomeequitynow.com"
OFFICE_STREET = "332 New York Ave"
OFFICE_CITY = "Brooklyn"
OFFICE_REGION = "NY"
OFFICE_POSTAL = "11213"
PHONE_DISPLAY = "917-499-9599"
PHONE_TEL = "+19174999599"

HUB = {
    "path": "/brooklyn",
    "title": "Brooklyn Neighborhood Mortgage & Home Equity Guides | HomeWorth",
    "description": (
        "Neighborhood guides for Brooklyn homeowners and investors: Crown Heights HELOCs, "
        "Borough Park self-employed mortgages, Park Slope DSCR loans, Williamsburg investment "
        "HELOCs, Bed-Stuy brownstone equity, and East Flatbush home equity options."
    ),
    "h1": "Brooklyn neighborhood guides for home equity and mortgages",
    "eyebrow": "Brooklyn · HomeWorth",
    "intro": (
        "Brooklyn housing is not one market. A Crown Heights limestone with a long-held first "
        "mortgage is a different file from a Borough Park owner whose deposits do not match a "
        "W-2, a Park Slope rental that has to qualify on rent, or an East Flatbush buyer whose "
        "income does not fit an automated box. These guides stay with one neighborhood cluster "
        "and one primary loan question at a time."
    ),
    "office_note": (
        "Zalman Chayo works from 332 New York Ave, Brooklyn, NY 11213. Conversations can start "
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
                "Crown Heights and Prospect Lefferts Gardens still hold a large share of 1–4 family "
                "limestones, brownstones, and townhouses. Many of those owners already have a first "
                "mortgage they do not want to disturb. A HELOC is a second-lien line: it can sit "
                "behind the existing loan so the first-mortgage rate and remaining term stay as they are, "
                "subject to eligibility."
            ),
            (
                "This office is on New York Avenue in 11213, so the conversation is local: unit mix, "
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
                    "Many 11213 and 11225 buildings are 2–4 family. The owner may live in one unit "
                    "and rent the others, or hold the whole house as a rental. Occupancy, lease "
                    "status, and how rent is documented change which HELOC or investment-property "
                    "path can be reviewed. Primary and investment properties can both be discussed "
                    "where the program allows them."
                ),
            },
            {
                "title": "Renovation, family expansion, or investment capital",
                "body": (
                    "Equity draws in these neighborhoods are often tied to a specific use: bringing "
                    "an older limestone up to date, adding living space as a family grows, or freeing "
                    "capital for another Brooklyn purchase. The useful question is how much of the "
                    "line is needed, when it will be drawn, and whether a revolving structure fits "
                    "better than replacing the first mortgage."
                ),
            },
        ],
        "how_heading": "How a HELOC works for Crown Heights and PLG owners",
        "how_intro": (
            "The sequence below is about keeping the first mortgage intact. It is not a cash-out "
            "refinance of the whole loan."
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
        "compare_body": (
            "A cash-out refinance replaces the first mortgage. That can make sense in other "
            "situations, but it also gives up the existing first-lien rate and resets the loan. "
            "For Crown Heights and Prospect Lefferts Gardens owners whose main goal is to keep that "
            "first mortgage, the HELOC conversation stays in second position. Bed-Stuy owners who "
            "want a side-by-side of HELOC versus cash-out refinance can use the Bedford-Stuyvesant guide."
        ),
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
        "related": [
            "bed-stuy-brownstone-heloc",
            "williamsburg-investment-property-heloc",
            "east-flatbush-home-equity",
        ],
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
                "This page is about alternative documentation, not about skipping underwriting. "
                "Where eligible, bank-statement mortgages, other Non-QM paths, and self-employed "
                "HELOC reviews can look at deposits and business cash flow instead of relying only "
                "on W-2s or tax-return net income. Traditional full-doc loans are still an option "
                "when the returns already support the request."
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
        "related": [
            "east-flatbush-home-equity",
            "park-slope-dscr-loans",
            "crown-heights-heloc",
        ],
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
                "A DSCR loan looks first at whether the property's rent covers the proposed "
                "housing payment, using a debt-service coverage ratio. Personal tax returns are "
                "not the main qualifying tool on that path. Park Slope investors who already "
                "have a first mortgage they want to keep can also ask about an investment-property "
                "HELOC, where eligible, instead of refinancing the rental."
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
                    "Vacancy changes the cash-flow picture. Some DSCR programs can use a "
                    "market-rent estimate when a unit is empty; others want a lease in place. "
                    "A vacant Slope rental is not automatically ineligible, and it is not "
                    "automatically eligible either. The rent source the program accepts is "
                    "the deciding detail."
                ),
            },
        ],
        "related": [
            "williamsburg-investment-property-heloc",
            "bed-stuy-brownstone-heloc",
            "borough-park-self-employed-mortgage",
        ],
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
                "This page leads with the investment-property HELOC: a line that can sit behind "
                "the existing investor loan so equity can be used without replacing that mortgage, "
                "where eligible. Vacant investment properties may be considered where the program "
                "allows them. DSCR financing is the companion path when the investor needs a new "
                "or replacement rental mortgage qualified on property cash flow rather than a "
                "second-lien line."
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
        "related": [
            "park-slope-dscr-loans",
            "crown-heights-heloc",
            "bed-stuy-brownstone-heloc",
        ],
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
                "This page does not pick a winner in advance. It compares three tools Bed-Stuy "
                "owners actually ask about: a HELOC that can leave the first mortgage in place, "
                "a fixed-rate home equity loan, and a cash-out refinance that replaces the first "
                "mortgage. The right choice depends on the existing rate, how the cash will be "
                "used, and whether a second lien or a new first lien is the cleaner structure."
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
                    "On a 2–4 family in 11216, 11221, or 11233, equity is often used to update "
                    "more than one unit: kitchens, baths, systems, or bringing a vacant unit "
                    "back to rentable condition. Draw timing matters. A revolving line and a "
                    "one-time cash-out do not fund a multi-unit project the same way."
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
        "related": [
            "crown-heights-heloc",
            "east-flatbush-home-equity",
            "park-slope-dscr-loans",
        ],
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
                "East Flatbush and Flatbush are full of 1–4 family houses: detached and "
                "semi-attached homes, two-families, and small multi-family buildings on lots "
                "that do not look like a Park Slope brownstone row or a Williamsburg condo. "
                "Owners here ask about second mortgages and HELOCs. Buyers ask about purchase "
                "and refinance structures when income is non-traditional or when an automated "
                "underwriting system does not approve a file that still has a coherent story."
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
                    "Some 11203, 11226, and 11210 owners are paid in ways a standard W-2 "
                    "package does not capture cleanly. A refinance or equity request can "
                    "still be reviewed when the income can be documented in a form the "
                    "program accepts. Non-traditional does not mean undocumented."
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
        "compare_body": (
            "A closed-end second mortgage typically funds a set amount once and then amortizes. "
            "A HELOC is a line that can be drawn, repaid, and drawn again, where the program "
            "allows it. Both are usually second liens, so the existing first mortgage can stay. "
            "A purchase mortgage or a cash-out refinance is a first-lien loan: it is the tool "
            "for buying the house or replacing the current first mortgage, not for adding a "
            "small equity lien behind it. East Flatbush and Flatbush borrowers should pick the "
            "lien position first, then the documentation path."
        ),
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
        "related": [
            "borough-park-self-employed-mortgage",
            "bed-stuy-brownstone-heloc",
            "crown-heights-heloc",
        ],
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


def page_by_slug(slug: str) -> dict | None:
    return PAGES.get(slug)


def all_geo_paths() -> list[str]:
    return [HUB["path"], *[page["path"] for page in PAGES.values()]]


def sitemap_paths() -> list[str]:
    return ["/", "/start", *all_geo_paths()]
