"""Answer-first HomeWorth Q&A guides. Static copy only; no valuation calls."""
from __future__ import annotations

from .richtext import a

GUIDES_HUB = {
    "path": "/guides",
    "title": "Home Equity, HELOC & Mortgage Guides | HomeWorth",
    "description": (
        "Answer-first HomeWorth guides on self-employed HELOCs, DSCR rental loans, "
        "bank-statement and Non-QM mortgages, HELOC versus cash-out refinance, and "
        "investment-property equity in New York, New Jersey, and Florida."
    ),
    "h1": "Answer-first guides for home equity and mortgage questions",
    "eyebrow": "Guides · HomeWorth",
    "intro": [
        "These guides open with a direct answer, then walk through the product, the "
        "usual documentation, and the questions owners ask before they start a HomeWorth "
        "equity check. Start with a ",
        a("self-employed HELOC in Brooklyn", "/guides/self-employed-heloc-brooklyn-ny"),
        ", ",
        a("DSCR rental property loans", "/guides/dscr-rental-property-loans-ny-nj-fl"),
        ", ",
        a("bank-statement and Non-QM mortgages", "/guides/bank-statement-non-qm-mortgages-ny-nj-fl"),
        ", ",
        a("HELOC vs. cash-out refinance", "/guides/heloc-vs-cash-out-refinance-brooklyn"),
        ", or a ",
        a("non-owner-occupied investment property HELOC", "/guides/investment-property-heloc-vacant-or-rented"),
        " for a vacant or rented home in New York, New Jersey, or Florida. A ",
        a("New York City home equity line of credit", "/brooklyn/heloc"),
        " review, including Brooklyn home equity lenders and Brooklyn HELOC options, "
        "starts on the Brooklyn HELOC hub. Other Brooklyn product hubs sit under ",
        a("Brooklyn", "/brooklyn"),
        ": ",
        a("Brooklyn DSCR loans", "/brooklyn/dscr-loans"),
        ", ",
        a("self-employed mortgages", "/brooklyn/self-employed-mortgages"),
        ", and ",
        a("investment-property HELOC", "/brooklyn/investment-property-heloc"),
        " pages. ",
        a("Long Island home equity", "/markets/nassau-county-long-island-ny"),
        " and HELOC questions are on the Nassau County market page. Regional context is on the ",
        a("markets", "/markets"),
        " hub. Programs, rates, and eligibility vary by borrower and property.",
    ],
}

GUIDES: dict[str, dict] = {
    "self-employed-heloc-brooklyn-ny": {
        "slug": "self-employed-heloc-brooklyn-ny",
        "path": "/guides/self-employed-heloc-brooklyn-ny",
        "nav_label": "Self-employed HELOC in Brooklyn & NY",
        "hub_blurb": (
            "How a self-employed HELOC can work in Brooklyn and New York, including lines "
            "up to $750,000, automated or virtual appraisal options, and interest-only draws."
        ),
        "title": "Self-Employed HELOC in Brooklyn & New York | HomeWorth",
        "description": (
            "How a self-employed HELOC works in Brooklyn and New York: revolving lines up to "
            "$750,000 where eligible, automated or virtual appraisal options, interest-only "
            "draws, and keeping an existing first-mortgage rate."
        ),
        "h1": "How a self-employed HELOC works in Brooklyn and New York",
        "eyebrow": "Self-employed HELOC · Brooklyn & New York",
        "kicker": "Direct answer first, then the documentation and draw details",
        "answer": [
            "A self-employed HELOC in Brooklyn and New York is typically a revolving second-lien "
            "line that can sit behind an existing first mortgage, so an owner may review equity "
            "without replacing a current first-lien rate. Where eligible, lines may go up to "
            "$750,000, some files may use an automated or virtual appraisal with no in-person "
            "appraisal visit, and some self-employed reviews may proceed without tax returns or "
            "W-2s. Local product context is on the ",
            a("Brooklyn HELOC", "/brooklyn/heloc"),
            " hub. Programs, rates, documentation, and eligibility vary by borrower and property.",
        ],
        "glance": {
            "place": "Brooklyn and New York, with related NY files where licensed",
            "angle": "Self-employed HELOC that can leave the first mortgage in place",
            "property": "Primary residences and eligible 1–4 family homes",
        },
        "sections": [
            {
                "h2": "What is a self-employed HELOC?",
                "body": [
                    (
                        "A home equity line of credit is usually a second lien. The owner draws, "
                        "repays, and may draw again up to the approved limit during the draw period, "
                        "where the program allows revolving use. A self-employed review looks at "
                        "how the owner is paid when W-2 wages are not the full income picture."
                    ),
                    (
                        "In Brooklyn and the rest of New York, many owners already hold a first "
                        "mortgage they want to keep. The HELOC conversation is about remaining "
                        "equity, combined loan-to-value, occupancy, credit, and which income "
                        "documents the program accepts."
                    ),
                ],
            },
            {
                "h2": "Can a self-employed owner qualify without tax returns or W-2s?",
                "body": [
                    (
                        [
                            "Some HELOC programs allow alternative income documentation for "
                            "self-employed borrowers, where eligible. That can include ",
                            a("bank-statement", "/guides/bank-statement-non-qm-mortgages-ny-nj-fl"),
                            " reviews or another allowed document set instead of tax returns or W-2s. "
                            "Alternative documentation changes how income is read. It does not remove "
                            "credit, equity, occupancy, or property requirements. Purchase and refinance "
                            "files are on the ",
                            a("self-employed mortgages", "/brooklyn/self-employed-mortgages"),
                            " hub, including ",
                            a("Borough Park", "/brooklyn/borough-park-self-employed-mortgage"),
                            ".",
                        ]
                    ),
                    (
                        "Whether a file can proceed without tax returns or W-2s depends on the "
                        "program, the property, and the rest of the application. It is not a "
                        "feature of every self-employed HELOC."
                    ),
                ],
            },
            {
                "h2": "How large can the line be, and how does the draw work?",
                "body": [
                    (
                        "Where eligible, revolving HELOC lines up to $750,000 may be available. "
                        "That figure is a program ceiling, not an amount every owner receives. "
                        "The approved line depends on value, existing liens, credit, income or "
                        "another qualifying method, and the property."
                    ),
                    (
                        "During an interest-only draw period, the payment may be calculated on "
                        "the drawn balance rather than as a fully amortizing loan payment, where "
                        "the program offers that option. After the draw period, repayment terms "
                        "follow the note. Interest-only features are program-specific."
                    ),
                ],
            },
            {
                "h2": "Is an in-person appraisal always required?",
                "body": [
                    (
                        "Some HELOC programs allow an automated valuation or a virtual appraisal "
                        "instead of a traditional in-person appraisal, where eligible. Whether "
                        "that option applies depends on the property, the line amount, occupancy, "
                        "and current program rules. If an automated or virtual value is not "
                        "accepted, another valuation method may be required."
                    ),
                ],
            },
            {
                "h2": "Can the existing first-mortgage rate stay in place?",
                "body": [
                    (
                        "Because a HELOC is typically a second lien, the existing first mortgage "
                        "can remain in place if combined loan-to-value, credit, occupancy, and "
                        "property type meet program rules. That is different from a cash-out "
                        "refinance, which replaces the first mortgage and the first-lien rate."
                    ),
                    (
                        [
                            "Owners comparing a line with a full refinance can use the ",
                            a("HELOC versus cash-out refinance", "/guides/heloc-vs-cash-out-refinance-brooklyn"),
                            " guide. Brooklyn neighborhood context is on the ",
                            a("Crown Heights", "/brooklyn/crown-heights-heloc"),
                            ", ",
                            a("Bedford-Stuyvesant", "/brooklyn/bed-stuy-brownstone-heloc"),
                            ", and Brooklyn HELOC pages. Related New York files include ",
                            a("Queens", "/markets/queens-ny"),
                            " and ",
                            a("Nassau County", "/markets/nassau-county-long-island-ny"),
                            ".",
                        ]
                    ),
                ],
            },
        ],
        "table": {
            "caption": "Self-employed HELOC features that may be available where eligible",
            "headers": ["Topic", "Typical HELOC treatment", "What still varies"],
            "rows": [
                [
                    "Lien position",
                    "Usually a second lien behind the existing first mortgage",
                    "Combined loan-to-value and lien rules",
                ],
                [
                    "Line size",
                    "Revolving lines up to $750,000 where eligible",
                    "Value, equity, credit, and program limits",
                ],
                [
                    "Valuation",
                    "Automated or virtual appraisal on qualifying files",
                    "Property type, line amount, and program rules",
                ],
                [
                    "Payments in the draw period",
                    "Interest-only on the drawn balance where offered",
                    "Draw length, index, margin, and later repayment",
                ],
                [
                    "Self-employed income",
                    "Tax returns, bank statements, or another allowed set",
                    "Which documents the program accepts on that file",
                ],
            ],
        },
        "faqs": [
            {
                "q": "How does a self-employed HELOC work in Brooklyn and New York?",
                "a": (
                    "It is typically a revolving second-lien line. An eligible owner may draw "
                    "against remaining equity while the existing first mortgage stays in place. "
                    "Self-employed documentation, line size, valuation method, and payment "
                    "options depend on the program and the file."
                ),
            },
            {
                "q": "Are self-employed HELOC lines up to $750,000 available in New York?",
                "a": (
                    "Where eligible, revolving lines up to $750,000 may be available. The "
                    "approved amount depends on value, existing liens, credit, income or another "
                    "qualifying method, and the property. $750,000 is a program ceiling, not a "
                    "standard line for every owner."
                ),
            },
            {
                "q": "Can a Brooklyn self-employed HELOC use an automated or virtual appraisal?",
                "a": (
                    "Some programs allow an automated valuation or virtual appraisal with no "
                    "in-person appraisal visit on qualifying files. If that option is not "
                    "accepted for the property or line amount, another valuation method may "
                    "be required."
                ),
            },
            {
                "q": "Can I keep my current first-mortgage rate with a self-employed HELOC?",
                "a": (
                    "Often that is the point of the HELOC review. A second-lien line can leave "
                    "the first mortgage and its rate in place when combined loan-to-value, "
                    "credit, occupancy, and property type meet program rules. Eligibility is "
                    "decided on the full file."
                ),
            },
            {
                "q": "Can a self-employed borrower qualify for a HELOC without tax returns or W-2s?",
                "a": (
                    "Some programs allow alternative documentation, where eligible, instead of "
                    "tax returns or W-2s. Bank statements or another allowed set may be used. "
                    "Credit, equity, occupancy, and property requirements still apply."
                ),
            },
        ],
        "related_guides": [
            "heloc-vs-cash-out-refinance-brooklyn",
            "bank-statement-non-qm-mortgages-ny-nj-fl",
            "investment-property-heloc-vacant-or-rented",
        ],
        "related_markets": [
            "/markets/queens-ny",
            "/markets/nassau-county-long-island-ny",
            "/brooklyn/borough-park-self-employed-mortgage",
            "/brooklyn/heloc",
            "/brooklyn/crown-heights-heloc",
        ],
        "cta_copy": (
            "Open HomeWorth with the Brooklyn or New York address, or call to talk through "
            "self-employed documentation and whether the first mortgage should stay in place."
        ),
        "start_source": "guide-self-employed-heloc",
        "service_type": "Self-employed home equity line of credit",
        "area_served": [
            {"@type": "City", "name": "Brooklyn", "containedInPlace": {"@type": "State", "name": "New York"}},
            {"@type": "State", "name": "New York"},
        ],
    },
    "dscr-rental-property-loans-ny-nj-fl": {
        "slug": "dscr-rental-property-loans-ny-nj-fl",
        "path": "/guides/dscr-rental-property-loans-ny-nj-fl",
        "nav_label": "DSCR rental property loans",
        "hub_blurb": (
            "DSCR loans in NY, NJ, and FL that look mainly at the property's rental cash flow "
            "rather than personal tax returns."
        ),
        "title": "DSCR Rental Property Loans in NY, NJ & FL | HomeWorth",
        "description": (
            "How DSCR rental property loans work in New York, New Jersey, and Florida: "
            "qualifying on rental cash flow, a typical DSCR calculation, and 1–4 unit "
            "investment scenarios."
        ),
        "h1": "DSCR rental property loans in New York, New Jersey, and Florida",
        "eyebrow": "DSCR · NY, NJ & FL",
        "kicker": "Qualify mainly on the rent, not on personal tax-return income",
        "answer": (
            [
                "A DSCR rental property loan is an investment-property mortgage that qualifies "
                "mainly on the property's rental cash flow rather than on the borrower's personal "
                "tax returns. A typical debt-service coverage ratio divides monthly rent by the "
                "monthly housing payment, and 1–4 unit rentals in New York, New Jersey, and Florida "
                "are common scenarios when the occupancy and lease picture fit the program. "
                "Brooklyn files can also start on the ",
                a("Brooklyn DSCR loans", "/brooklyn/dscr-loans"),
                " hub. Programs, ratios, rates, and eligibility vary by borrower and property.",
            ]
        ),
        "glance": {
            "place": "New York, New Jersey, and Florida investment properties where licensed",
            "angle": "Rental cash-flow qualification, not personal tax-return income",
            "property": "1–4 unit investment properties and eligible rentals",
        },
        "sections": [
            {
                "h2": "What does DSCR mean on a rental loan?",
                "body": [
                    (
                        "DSCR stands for debt-service coverage ratio. On these loans, the ratio "
                        "compares the property's rent with the proposed housing payment. The "
                        "review is about whether the rental income covers that payment under "
                        "the program's rules, not about fitting the investor into a W-2 "
                        "debt-to-income box."
                    ),
                ],
            },
            {
                "h2": "How is a typical DSCR calculated?",
                "body": [
                    (
                        "A common illustration is monthly rent divided by the monthly PITIA "
                        "payment: principal, interest, taxes, insurance, and association dues "
                        "when they apply. If rent is $3,000 and PITIA is $2,500, the ratio is "
                        "1.20. That example is arithmetic only. It is not a quote, a minimum "
                        "ratio, or a statement that any file will meet a program."
                    ),
                    (
                        "Programs differ on whether they use gross rent, a lease, a market-rent "
                        "schedule, or a vacancy factor. Some programs look for a ratio at or "
                        "above 1.00; others use a different threshold. The ratio used on a "
                        "given file is set by the program, not by this guide."
                    ),
                ],
            },
            {
                "h2": "Which properties are typical DSCR scenarios?",
                "body": [
                    (
                        "Eligible scenarios often include 1–4 unit investment properties: a "
                        "single-family rental, a two- to four-family house, or a condo or "
                        "townhouse held as a rental, where the program accepts that property "
                        "type. Owner-occupied homes are a different occupancy and usually a "
                        "different loan path."
                    ),
                    (
                        [
                            "In New York, that can mean a Brooklyn 2–4 family, including ",
                            a("Park Slope", "/brooklyn/park-slope-dscr-loans"),
                            ", or a ",
                            a("Queens", "/markets/queens-ny"),
                            " rental. "
                            "In New Jersey, a Jersey City or Bergen County investment condo or "
                            "house in ",
                            a("Northern New Jersey", "/markets/northern-new-jersey"),
                            ". In Florida, a Miami rental in ",
                            a("South Florida", "/markets/south-florida"),
                            " or an Orlando or Tampa Bay rental in ",
                            a("Central Florida", "/markets/central-florida"),
                            ". Local "
                            "market pages cover housing stock; this guide stays on the DSCR math "
                            "and documentation.",
                        ]
                    ),
                ],
            },
            {
                "h2": "Does a DSCR loan ignore the borrower entirely?",
                "body": [
                    (
                        "No. Personal tax returns may not be the income method, but credit, "
                        "reserves, entity documents, appraisal or other valuation, title, "
                        "insurance, and property condition still matter. A DSCR loan is not "
                        "a no-documentation loan."
                    ),
                ],
            },
        ],
        "table": {
            "caption": "Illustrative DSCR comparison, not a quote or program minimum",
            "headers": ["Item", "Example figure", "Role in the ratio"],
            "rows": [
                ["Monthly rent", "$3,000", "Numerator in a simple rent ÷ PITIA illustration"],
                ["Monthly PITIA", "$2,500", "Principal, interest, taxes, insurance, and dues"],
                ["Illustrative DSCR", "1.20", "$3,000 ÷ $2,500; programs set their own tests"],
                ["Occupancy", "Investment / rental", "DSCR programs are written for rental property"],
                ["Income documents", "Lease, rent roll, or market rent", "Personal tax returns are often not the income method"],
            ],
        },
        "faqs": [
            {
                "q": "How do DSCR rental property loans work in NY, NJ, and FL?",
                "a": (
                    "They are investment-property mortgages that qualify mainly on the "
                    "property's rental cash flow rather than on personal tax returns. Credit, "
                    "reserves, valuation, and property eligibility still apply. Programs vary "
                    "by state, property type, and file."
                ),
            },
            {
                "q": "What is a typical DSCR calculation?",
                "a": (
                    "A common illustration divides monthly rent by the monthly PITIA payment. "
                    "Rent of $3,000 and PITIA of $2,500 produce a 1.20 ratio. That is an "
                    "example of the math, not a required ratio or a loan offer."
                ),
            },
            {
                "q": "Can a DSCR loan be used on a 1–4 unit rental?",
                "a": (
                    "Many DSCR programs are written for 1–4 unit investment properties, "
                    "including single-family rentals and 2–4 family houses, where the program "
                    "accepts that property type. Condo, townhouse, and lease rules still apply."
                ),
            },
            {
                "q": "Do DSCR loans use personal tax returns to qualify?",
                "a": (
                    "The income method is usually the property's rent, not the borrower's "
                    "personal tax-return income. Other parts of the file, including credit "
                    "and reserves, are still reviewed."
                ),
            },
            {
                "q": "Is a DSCR loan the same as an investment-property HELOC?",
                "a": (
                    [
                        "No. A DSCR loan is typically a first-lien investment mortgage qualified "
                        "on rent. An ",
                        a("investment-property HELOC", "/brooklyn/investment-property-heloc"),
                        " is usually a second-lien line "
                        "behind an existing mortgage. The two products answer different questions. "
                        "Vacant or rented equity lines are covered in the ",
                        a("investment property HELOC", "/guides/investment-property-heloc-vacant-or-rented"),
                        " guide.",
                    ]
                ),
            },
        ],
        "related_guides": [
            "investment-property-heloc-vacant-or-rented",
            "bank-statement-non-qm-mortgages-ny-nj-fl",
            "heloc-vs-cash-out-refinance-brooklyn",
        ],
        "related_markets": [
            "/brooklyn/dscr-loans",
            "/brooklyn/park-slope-dscr-loans",
            "/markets/northern-new-jersey",
            "/markets/south-florida",
            "/markets/central-florida",
        ],
        "cta_copy": (
            "Open HomeWorth with the rental address, or call to talk through rent, PITIA, "
            "unit count, and whether a DSCR first mortgage or another structure is the question."
        ),
        "start_source": "guide-dscr",
        "service_type": "DSCR rental property loan",
        "area_served": [
            {"@type": "State", "name": "New York"},
            {"@type": "State", "name": "New Jersey"},
            {"@type": "State", "name": "Florida"},
        ],
    },
    "bank-statement-non-qm-mortgages-ny-nj-fl": {
        "slug": "bank-statement-non-qm-mortgages-ny-nj-fl",
        "path": "/guides/bank-statement-non-qm-mortgages-ny-nj-fl",
        "nav_label": "Bank statement & Non-QM mortgages",
        "hub_blurb": (
            "12- or 24-month bank-statement and Non-QM mortgages for self-employed borrowers "
            "in NY, NJ, and FL whose tax returns do not show full cash flow."
        ),
        "title": "Bank Statement & Non-QM Mortgages in NY, NJ & FL | HomeWorth",
        "description": (
            "How bank-statement and Non-QM mortgages work for self-employed borrowers in "
            "New York, New Jersey, and Florida, including 12- or 24-month statements and "
            "expense factors."
        ),
        "h1": "Bank statement and Non-QM mortgages for self-employed borrowers",
        "eyebrow": "Bank statement · Non-QM · NY, NJ & FL",
        "kicker": "Read deposits when tax returns understate cash flow",
        "answer": (
            [
                "Bank-statement and Non-QM mortgages are alternative-documentation loans for "
                "self-employed borrowers whose tax returns do not show full cash flow. A typical "
                "review uses 12 or 24 months of personal or business bank statements, then applies "
                "an expense factor to business deposits to estimate qualifying income. Brooklyn "
                "files can also start on the ",
                a("self-employed mortgages", "/brooklyn/self-employed-mortgages"),
                " hub. Programs, expense factors, rates, and eligibility vary by borrower and property in New York, "
                "New Jersey, and Florida.",
            ]
        ),
        "glance": {
            "place": "New York, New Jersey, and Florida where licensed",
            "angle": "Bank-statement or Non-QM income review for self-employed borrowers",
            "property": "Primary residences and eligible purchase or refinance files",
        },
        "sections": [
            {
                "h2": "What is a bank-statement mortgage?",
                "body": [
                    (
                        "A bank-statement mortgage is a Non-QM loan that uses deposit history "
                        "instead of, or in addition to, tax-return income. Self-employed "
                        "borrowers often write off expenses that reduce taxable income. The "
                        "statement review looks at cash moving through personal or business "
                        "accounts over a set period."
                    ),
                ],
            },
            {
                "h2": "Do programs use 12-month or 24-month statements?",
                "body": [
                    (
                        "Many programs ask for 12 or 24 months of personal or business bank "
                        "statements. A longer history can show more of the deposit pattern. "
                        "Which period applies depends on the program and the file. Statements "
                        "are usually reviewed for recurring deposits, large transfers, and "
                        "whether the account matches the business being described."
                    ),
                ],
            },
            {
                "h2": "How do expense factors work?",
                "body": [
                    (
                        "On business-statement programs, an expense factor is a percentage "
                        "applied to eligible deposits to estimate business costs. If a program "
                        "uses a 50 percent expense factor, $20,000 of eligible monthly deposits "
                        "might be read as $10,000 of income before other adjustments. That "
                        "example is arithmetic only."
                    ),
                    (
                        "Some programs allow a CPA or tax-preparer letter to support a "
                        "different expense factor. Personal-statement programs may treat "
                        "deposits differently from business-statement programs. The factor, "
                        "the eligible deposits, and any letter requirement are set by the "
                        "program."
                    ),
                ],
            },
            {
                "h2": "Who uses Non-QM financing?",
                "body": [
                    (
                        "Non-QM, or non-qualified mortgage, financing is used by borrowers "
                        "whose files do not fit a standard agency or W-2 box. That includes "
                        "self-employed owners, borrowers with uneven income, and some "
                        "investors. Non-QM does not mean no underwriting. Credit, assets, "
                        "occupancy, appraisal, and property rules still apply."
                    ),
                    (
                        [
                            a("Borough Park", "/brooklyn/borough-park-self-employed-mortgage"),
                            " and Midwood owners, ",
                            a("Queens self-employed and 1099 Non-QM mortgages", "/markets/queens-ny"),
                            ", ",
                            a("Nassau County", "/markets/nassau-county-long-island-ny"),
                            " households, and self-employed buyers in ",
                            a("Northern New Jersey", "/markets/northern-new-jersey"),
                            " or Florida "
                            "may ask about this path when tax returns understate cash flow. Local "
                            "pages cover the housing; this guide covers the documentation.",
                        ]
                    ),
                ],
            },
        ],
        "table": {
            "caption": "Bank-statement review pieces that commonly appear on Non-QM files",
            "headers": ["Piece", "Typical treatment", "What varies"],
            "rows": [
                ["Statement period", "12 or 24 months", "Program and file history"],
                ["Account type", "Personal, business, or both", "How the borrower is paid"],
                ["Expense factor", "A percentage of eligible business deposits", "Program default or a supported letter"],
                ["Income result", "Estimated qualifying income from deposits", "Other debts, occupancy, and program caps"],
                ["Who uses it", "Self-employed and other Non-QM files", "Whether a standard W-2 path already fits"],
            ],
        },
        "faqs": [
            {
                "q": "How do bank-statement mortgages work for self-employed borrowers?",
                "a": (
                    "They use 12 or 24 months of personal or business bank statements to "
                    "read cash flow when tax returns do not show the full picture. Eligible "
                    "deposits, expense factors, credit, and property rules still apply."
                ),
            },
            {
                "q": "What is an expense factor on a business bank-statement loan?",
                "a": (
                    "It is a percentage applied to eligible business deposits to estimate "
                    "expenses and remaining income. Some programs use a standard factor; "
                    "some allow a CPA letter to support a different factor. The factor is "
                    "set by the program."
                ),
            },
            {
                "q": "Are 12-month bank statements enough, or are 24 months required?",
                "a": (
                    "Programs use either 12 or 24 months, depending on the product and the "
                    "file. A 24-month history can show a longer deposit pattern. The required "
                    "period is a program rule, not a single national standard."
                ),
            },
            {
                "q": "Who typically uses Non-QM mortgages in NY, NJ, and FL?",
                "a": (
                    "Self-employed borrowers, owners with write-offs that reduce taxable "
                    "income, and other files that do not fit a standard W-2 or agency path. "
                    "Licensing, occupancy, and property eligibility still depend on the state "
                    "and the program."
                ),
            },
            {
                "q": "Is a bank-statement mortgage the same as a self-employed HELOC?",
                "a": (
                    [
                        "No. A bank-statement mortgage is usually a first-lien purchase or "
                        "refinance loan. A ",
                        a("self-employed HELOC", "/guides/self-employed-heloc-brooklyn-ny"),
                        " is typically a second-lien line "
                        "that can leave an existing first mortgage in place. Documentation can "
                        "overlap; the lien position does not.",
                    ]
                ),
            },
        ],
        "related_guides": [
            "self-employed-heloc-brooklyn-ny",
            "dscr-rental-property-loans-ny-nj-fl",
            "heloc-vs-cash-out-refinance-brooklyn",
        ],
        "related_markets": [
            "/brooklyn/self-employed-mortgages",
            "/brooklyn/borough-park-self-employed-mortgage",
            "/markets/queens-ny",
            "/markets/nassau-county-long-island-ny",
            "/markets/northern-new-jersey",
        ],
        "cta_copy": (
            "Open HomeWorth with the property address, or call to talk through 12- versus "
            "24-month statements, personal versus business accounts, and occupancy."
        ),
        "start_source": "guide-bank-statement",
        "service_type": "Bank-statement and Non-QM mortgage",
        "area_served": [
            {"@type": "State", "name": "New York"},
            {"@type": "State", "name": "New Jersey"},
            {"@type": "State", "name": "Florida"},
        ],
    },
    "heloc-vs-cash-out-refinance-brooklyn": {
        "slug": "heloc-vs-cash-out-refinance-brooklyn",
        "path": "/guides/heloc-vs-cash-out-refinance-brooklyn",
        "nav_label": "HELOC vs. cash-out refinance",
        "hub_blurb": (
            "Side-by-side comparison of a revolving HELOC and a cash-out refinance for "
            "Brooklyn owners who want equity without automatically giving up a low first-mortgage rate."
        ),
        "title": "HELOC vs Cash-Out Refinance in Brooklyn | HomeWorth",
        "description": (
            "Compare a HELOC and a cash-out refinance in Brooklyn: revolving line versus "
            "lump sum, keeping a low first-mortgage rate, and rate-lock math."
        ),
        "h1": "HELOC vs. cash-out refinance: tapping equity without giving up a low first-mortgage rate",
        "eyebrow": "HELOC vs. cash-out · Brooklyn",
        "kicker": "Second-lien line versus replacing the first mortgage",
        "answer": (
            [
                "A ",
                a("Brooklyn HELOC", "/brooklyn/heloc"),
                " is typically a revolving second lien that can leave an existing first "
                "mortgage and its rate in place, while a cash-out refinance replaces the first "
                "mortgage with a new loan and a new rate. Brooklyn owners who already hold a low "
                "first-lien rate often compare the two because the cash need, the payment, and "
                "the rate they would give up are different questions. Programs, rates, and "
                "eligibility vary by borrower and property.",
            ]
        ),
        "glance": {
            "place": "Brooklyn owners, with related New York files where licensed",
            "angle": "Keep the first-mortgage rate versus replace the first loan",
            "property": "Owner-occupied and eligible investment 1–4 family homes",
        },
        "sections": [
            {
                "h2": "What is the core difference between a HELOC and a cash-out refinance?",
                "body": [
                    (
                        "A HELOC usually sits in second position. The first mortgage stays. "
                        "The owner draws what is needed, up to the approved line, and may "
                        "repay and draw again during the draw period where the program allows "
                        "it. A cash-out refinance pays off the first mortgage and replaces it "
                        "with a larger first loan, disbursing the difference as a lump sum."
                    ),
                ],
            },
            {
                "h2": "How does rate-lock math work when the first mortgage rate is low?",
                "body": [
                    (
                        "If the current first mortgage rate is lower than the rate available "
                        "on a new first loan, replacing the whole balance can raise the cost "
                        "of the existing debt, not only the cost of the cash taken out. A "
                        "simple illustration: a $400,000 first mortgage at a lower rate, plus "
                        "a $80,000 cash need. A HELOC prices the $80,000 as a separate line. "
                        "A cash-out refinance prices the full new balance, which might be "
                        "about $480,000 plus costs, at the new first-lien rate."
                    ),
                    (
                        "That illustration is not a quote. Closing costs, remaining term, "
                        "points, mortgage insurance, and whether the new loan is fixed or "
                        "adjustable all change the comparison. The useful question is the "
                        "blended cost of keeping the old first lien versus rewriting it."
                    ),
                ],
            },
            {
                "h2": "When is a revolving line different from a lump sum?",
                "body": [
                    (
                        "A revolving line fits staged work: a roof this season, a kitchen "
                        "later, or reserves that may not all be needed on day one. Interest "
                        "is typically charged on the drawn balance. A cash-out refinance "
                        "delivers a lump sum at closing and starts interest on the full new "
                        "first-mortgage balance."
                    ),
                ],
            },
            {
                "h2": "When might a cash-out refinance still be the structure under review?",
                "body": [
                    (
                        "A cash-out refinance can be the structure under review when the "
                        "owner wants one loan, when the current first-lien rate is not worth "
                        "preserving, or when a second lien is not available for that property "
                        "or occupancy. It is a different product, not a fallback that is "
                        "automatically better or worse."
                    ),
                    (
                        [
                            a("Bedford-Stuyvesant", "/brooklyn/bed-stuy-brownstone-heloc"),
                            " owners comparing the two products can also read "
                            "the Bed-Stuy brownstone guide. ",
                            a("Crown Heights", "/brooklyn/crown-heights-heloc"),
                            " and Brooklyn HELOC "
                            "pages stay focused on leaving the first mortgage in place. Related ",
                            a("Queens cash-out HELOC options", "/markets/queens-ny"),
                            " cover the same keep-or-replace question on Flushing, Astoria, and "
                            "other Queens houses.",
                        ]
                    ),
                ],
            },
        ],
        "table": {
            "caption": "HELOC versus cash-out refinance, side by side",
            "headers": ["Question", "HELOC", "Cash-out refinance"],
            "rows": [
                ["What happens to the first mortgage?", "Usually stays in place", "Paid off and replaced"],
                ["How cash is received", "Revolving draws up to the line", "Lump sum at closing"],
                ["Rate on existing first-lien debt", "Existing first-mortgage rate can remain", "New first-lien rate applies to the new balance"],
                ["Typical lien position", "Second lien", "New first lien"],
                ["Payment during early years", "Often interest-only on the drawn amount, where offered", "Usually amortizing on the full new loan"],
                ["Best fit to review", "Staged cash need while keeping a low first-lien rate", "One new loan when replacing the first mortgage is acceptable"],
            ],
        },
        "faqs": [
            {
                "q": "Should a Brooklyn owner use a HELOC or a cash-out refinance?",
                "a": (
                    "It depends on the cash need, the current first-mortgage rate, remaining "
                    "term, occupancy, and eligibility. A HELOC can leave the first mortgage "
                    "in place. A cash-out refinance replaces it. Neither product is assumed "
                    "to fit every file."
                ),
            },
            {
                "q": "Can I tap equity in Brooklyn without giving up a low first-mortgage rate?",
                "a": (
                    "A second-lien HELOC is the structure usually reviewed for that goal, "
                    "where combined loan-to-value, credit, occupancy, and property type meet "
                    "program rules. A cash-out refinance would replace the first-lien rate."
                ),
            },
            {
                "q": "How does rate-lock math differ between a HELOC and a cash-out refinance?",
                "a": (
                    "A HELOC prices the drawn equity as a separate line. A cash-out refinance "
                    "prices the entire new first-mortgage balance at the new rate. If the "
                    "existing first-lien rate is lower, rewriting the whole loan can cost "
                    "more than borrowing only the extra cash."
                ),
            },
            {
                "q": "Is a HELOC a lump sum like a cash-out refinance?",
                "a": (
                    "Usually no. A HELOC is a revolving line: draw, repay, and draw again "
                    "during the draw period where the program allows it. A cash-out refinance "
                    "disburses a lump sum when the new first loan closes."
                ),
            },
            {
                "q": "Do HELOC versus cash-out comparisons change for investment property?",
                "a": (
                    [
                        "Yes. Occupancy, reserves, and program rules can differ on a rental. "
                        "An ",
                        a("investment-property HELOC", "/brooklyn/investment-property-heloc"),
                        " and a ",
                        a("DSCR", "/guides/dscr-rental-property-loans-ny-nj-fl"),
                        " cash-out or purchase loan are "
                        "separate reviews. See the ",
                        a("investment property HELOC", "/guides/investment-property-heloc-vacant-or-rented"),
                        " guide for rented "
                        "or vacant homes.",
                    ]
                ),
            },
        ],
        "related_guides": [
            "self-employed-heloc-brooklyn-ny",
            "investment-property-heloc-vacant-or-rented",
            "dscr-rental-property-loans-ny-nj-fl",
        ],
        "related_markets": [
            "/brooklyn/heloc",
            "/brooklyn/crown-heights-heloc",
            "/brooklyn/bed-stuy-brownstone-heloc",
            "/brooklyn/east-flatbush-home-equity",
            "/markets/queens-ny",
        ],
        "cta_copy": (
            "Open HomeWorth with the Brooklyn address, or call to compare keeping the first "
            "mortgage against replacing it for the cash amount under review."
        ),
        "start_source": "guide-heloc-vs-cashout",
        "service_type": "HELOC versus cash-out refinance comparison",
        "area_served": [
            {"@type": "City", "name": "Brooklyn", "containedInPlace": {"@type": "State", "name": "New York"}},
            {"@type": "State", "name": "New York"},
        ],
    },
    "investment-property-heloc-vacant-or-rented": {
        "slug": "investment-property-heloc-vacant-or-rented",
        "path": "/guides/investment-property-heloc-vacant-or-rented",
        "nav_label": "Investment property HELOC",
        "hub_blurb": (
            "Non-owner-occupied and investment property HELOCs on rented or vacant homes "
            "in New York, New Jersey, and Florida, without automatically replacing the "
            "investor first mortgage."
        ),
        "title": "Non-Owner-Occupied Investment Property HELOC | NY, NJ & FL | HomeWorth",
        "description": (
            "How a non-owner-occupied HELOC and investment property HELOC can work on rented "
            "or vacant homes in New York, New Jersey, and Florida, including 1–4 unit rentals, "
            "lines up to $750,000 where eligible, and virtual or automated appraisal options."
        ),
        "h1": "Non-owner-occupied and investment property HELOCs on vacant or rented homes",
        "eyebrow": "Investment property HELOC",
        "kicker": "Non-owner-occupied HELOC · rented or vacant · NY, NJ, and Florida",
        "answer": (
            [
                "A non-owner-occupied HELOC, also searched as a HELOC on a non-owner-occupied "
                "or investment property, is a home equity line reviewed on a house, condo, or "
                "1–4 family building the borrower does not occupy as a primary residence, "
                "including homes that are rented or vacant in New York, New Jersey, and Florida. "
                "Where eligible, the line can sit behind an existing investor first mortgage so "
                "equity is accessed without automatically replacing that first loan. Florida "
                "investment property HELOCs and investor HELOC files may be reviewed where licensed. "
                "Brooklyn and NYC rental files can also start on the ",
                a("investment-property HELOC", "/brooklyn/investment-property-heloc"),
                " hub. Occupancy, "
                "lease status, reserves, valuation, and eligibility vary by borrower and property.",
            ]
        ),
        "glance": {
            "place": "Investment properties in NY, NJ, and FL where licensed",
            "angle": "Second-lien equity on rented or vacant investment homes",
            "property": "Investor-held 1–4 family homes, condos, and townhouses",
        },
        "sections": [
            {
                "h2": "Can a HELOC be opened on a rented investment property?",
                "body": [
                    (
                        "Some HELOC programs accept investment occupancy, where eligible. The "
                        "review looks at the lease or rent, remaining equity, the existing "
                        "first mortgage, credit, and reserves. A rented 2–4 family in Brooklyn "
                        "or a leased condo in Jersey City is a different file from a primary "
                        "residence, even when the street address looks similar."
                    ),
                ],
            },
            {
                "h2": "What if the investment property is vacant?",
                "body": [
                    (
                        "Vacancy changes the file. There may be no current lease, insurance "
                        "may be written as vacant, and some programs limit or decline vacant "
                        "investment properties. Other programs may review a vacant home if "
                        "value, condition, and the rest of the file meet their rules. Vacancy "
                        "is disclosed up front; it is not treated as a rented unit."
                    ),
                ],
            },
            {
                "h2": "How is an investment HELOC different from a DSCR loan?",
                "body": [
                    (
                        [
                            "A ",
                            a("DSCR rental property loan", "/guides/dscr-rental-property-loans-ny-nj-fl"),
                            " is typically a first-lien investment mortgage qualified "
                            "mainly on rent. An investment HELOC is usually a second lien behind "
                            "a first mortgage that is already in place. Investors who want cash "
                            "without replacing the first loan look at the HELOC. Investors who "
                            "are buying or replacing the first mortgage look at DSCR or another "
                            "investor first-lien product.",
                        ]
                    ),
                ],
            },
            {
                "h2": "What is a non-owner-occupied HELOC?",
                "body": [
                    (
                        "A non-owner-occupied HELOC is a home equity line on a property the "
                        "borrower does not occupy as a primary residence. That includes rented "
                        "1–4 unit homes, vacant investment houses, and investor-held condos or "
                        "townhouses. Occupancy is stated on the application. Primary-residence "
                        "HELOC rules should not be assumed on a non-owner-occupied file."
                    ),
                    (
                        "Where eligible, revolving lines up to $750,000 may be available, and "
                        "some programs may use a virtual or automated appraisal instead of an "
                        "in-person visit. Those figures and valuation options are program "
                        "ceilings and options, not amounts or methods every investor receives. "
                        "Lease status, vacancy, remaining equity, credit, and reserves still "
                        "sit on the review."
                    ),
                ],
            },
            {
                "h2": "Can I get a HELOC on an investment property in Florida?",
                "body": [
                    (
                        [
                            "A Florida investment property HELOC, sometimes searched as an "
                            "investor HELOC in Florida, may be reviewed on an eligible rented "
                            "or vacant 1–4 unit home, condo, or townhouse. ",
                            a("South Florida", "/markets/south-florida"),
                            " files often involve condo associations, wind or flood insurance, "
                            "and investor concentration. ",
                            a("Central Florida", "/markets/central-florida"),
                            " files more often involve single-family rentals, vacancy, and "
                            "lease type. Occupancy and building rules come before a line amount.",
                        ]
                    ),
                    (
                        "Zalman Chayo is licensed in New York, New Jersey, and Florida through "
                        "Meadowbrook Financial Mortgage Bankers Corp. Florida licensing and "
                        "program rules still apply to each property. A Florida investor HELOC "
                        "is typically a second lien behind an existing investor first mortgage, "
                        "where the program accepts non-owner occupancy. Availability is not the "
                        "same on every county, condo, or vacant file."
                    ),
                ],
            },
            {
                "h2": "Which markets commonly raise this question?",
                "body": [
                    (
                        [
                            a("Williamsburg", "/brooklyn/williamsburg-investment-property-heloc"),
                            " and other Brooklyn investors, ",
                            a("Queens", "/markets/queens-ny"),
                            " 1–4 family owners, ",
                            a("Northern New Jersey", "/markets/northern-new-jersey"),
                            " condo and house investors, and Florida owners "
                            "holding a rental or a vacant second home all ask how to reach equity. ",
                            a("South Florida", "/markets/south-florida"),
                            " and ",
                            a("Central Florida", "/markets/central-florida"),
                            " pages cover local housing. This "
                            "guide stays on occupancy, vacancy, and lien position.",
                        ]
                    ),
                ],
            },
        ],
        "table": {
            "caption": "Investment-property equity paths, compared at a high level",
            "headers": ["Situation", "Structure often reviewed", "What the file still needs"],
            "rows": [
                ["Rented 1–4 family, first mortgage kept", "Investment-property HELOC where eligible", "Lease or rent, equity, credit, reserves"],
                ["Vacant investment home", "HELOC only if the program accepts vacancy", "Vacancy disclosure, insurance, condition, value"],
                ["Purchase or replace the investor first loan", "DSCR or another investor first mortgage", "Rent, PITIA, appraisal, occupancy"],
                ["Primary residence equity", "Owner-occupied HELOC path", "Owner occupancy, not investor rules"],
                ["Florida non-owner-occupied rental or vacant home", "Investor HELOC where licensed and eligible", "Occupancy, insurance, association rules, equity"],
            ],
        },
        "faqs": [
            {
                "q": "Can I get a HELOC on a rented investment property?",
                "a": (
                    "Some programs allow investment-property HELOCs on rented homes, where "
                    "eligible. Lease status, equity, credit, reserves, and the existing first "
                    "mortgage are part of the review. Not every HELOC program accepts "
                    "investment occupancy."
                ),
            },
            {
                "q": "Can a vacant investment home qualify for a HELOC?",
                "a": (
                    "Vacancy is a separate occupancy fact. Some programs limit or decline "
                    "vacant investment properties. Others may review them when value, "
                    "condition, insurance, and the rest of the file meet program rules."
                ),
            },
            {
                "q": "Does an investment-property HELOC replace the investor first mortgage?",
                "a": (
                    "Usually no. It is typically a second lien, so the existing investor "
                    "first mortgage can remain if combined loan-to-value and program rules "
                    "are met. Replacing the first loan is a different product."
                ),
            },
            {
                "q": "Is an investment HELOC the same as a DSCR rental loan?",
                "a": (
                    "No. A DSCR loan is usually a first-lien mortgage qualified on rental "
                    "cash flow. An investment HELOC is usually a second-lien line. Investors "
                    "use them for different goals."
                ),
            },
            {
                "q": "Are investment-property HELOCs available in New York, New Jersey, and Florida?",
                "a": (
                    "They may be reviewed where the advisor is licensed and the program "
                    "accepts the property, occupancy, and state. Availability is not the "
                    "same in every county or on every condo or 1–4 family file."
                ),
            },
            {
                "q": "What is a non-owner-occupied HELOC?",
                "a": (
                    "A non-owner-occupied HELOC is a home equity line on a property the "
                    "borrower does not live in as a primary residence, including rented or "
                    "vacant investment homes. It is usually a second lien. Occupancy, lease "
                    "or vacancy, equity, credit, and reserves are part of the review. Not "
                    "every HELOC program accepts non-owner occupancy."
                ),
            },
            {
                "q": "Can I get a HELOC on an investment property in Florida?",
                "a": (
                    "A HELOC on an investment property in Florida may be reviewed where the "
                    "program accepts non-owner occupancy and the property is eligible. "
                    "Zalman Chayo is licensed in New York, New Jersey, and Florida through "
                    "Meadowbrook Financial Mortgage Bankers Corp. Condo rules, insurance, "
                    "vacancy, and combined loan-to-value still apply."
                ),
            },
            {
                "q": "How does an investor HELOC in Florida differ from a primary-residence HELOC?",
                "a": (
                    "An investor HELOC in Florida is reviewed as non-owner-occupied or "
                    "second-home occupancy, not as a primary residence. Where eligible, "
                    "revolving lines up to $750,000 and virtual or automated appraisal "
                    "options may be available. The approved line depends on value, liens, "
                    "credit, and the property. Vacant or rented status is disclosed up front."
                ),
            },
        ],
        "related_guides": [
            "dscr-rental-property-loans-ny-nj-fl",
            "heloc-vs-cash-out-refinance-brooklyn",
            "self-employed-heloc-brooklyn-ny",
        ],
        "related_markets": [
            "/brooklyn/investment-property-heloc",
            "/brooklyn/williamsburg-investment-property-heloc",
            "/markets/south-florida",
            "/markets/central-florida",
            "/markets/northern-new-jersey",
        ],
        "cta_copy": (
            "Open HomeWorth with the investment-property address, or call to talk through "
            "non-owner-occupied, rented, or vacant status, including Florida investor files, "
            "and whether the first mortgage should stay."
        ),
        "start_source": "guide-investment-heloc",
        "service_type": "Investment property home equity line of credit",
        "area_served": [
            {"@type": "State", "name": "New York"},
            {"@type": "State", "name": "New Jersey"},
            {"@type": "State", "name": "Florida"},
        ],
    },
}


def guide_by_slug(slug: str) -> dict | None:
    return GUIDES.get(slug)


def guide_paths() -> list[str]:
    return [GUIDES_HUB["path"], *[guide["path"] for guide in GUIDES.values()]]
