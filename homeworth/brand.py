"""Single swappable brand configuration for HomeWorth.

HomeWorth is its own consumer product. Personal and company compliance
details live only in ``advisor`` and ``lender`` and are rendered in the
loan-officer card and the compliance footer.
"""
from __future__ import annotations

BRAND: dict = {
    "product_name": "HomeWorth",
    "mark": "HW",
    "tagline": "Your home equity, updated each month.",
    "short_description": "A monthly estimate of home value, loan balance, and equity.",
    "colors": {
        "ink": "#1C1915",
        "ink_soft": "#3F3830",
        "paper": "#F3EEE6",
        "paper_deep": "#E6DDD0",
        "card": "#FCFAF6",
        "accent": "#C45C26",
        "accent_dark": "#8C3E16",
        "accent_soft": "#F6E4D6",
        "sage": "#245C49",
        "sage_soft": "#E4F0EA",
        "line": "#E3D8C8",
        "muted": "#6F665C",
        "warn": "#8A5A12",
        "warn_soft": "#F8EEDA",
        "bad": "#8C3A2F",
        "cream": "#FBF6EE",
    },
    "fonts": {
        "display": "Fraunces",
        "sans": "Outfit",
        "display_stack": '"Fraunces", "Iowan Old Style", Georgia, serif',
        "sans_stack": '"Outfit", "Avenir Next", "Segoe UI", sans-serif',
        "stylesheet": (
            "https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,460;9..144,560"
            "&family=Outfit:wght@400;500;600&display=swap"
        ),
    },
    "advisor": {
        "name": "Zalman Chayo",
        "role": "Mortgage Loan Originator",
        "nmls": "1775411",
        "phone_display": "917-499-9599",
        "phone_tel": "+19174999599",
    },
    "lender": {
        "legal_name": "Meadowbrook Financial Mortgage Bankers Corp.",
        "nmls": "177308",
        "equal_housing": "Equal Housing Lender",
    },
    "compliance": {
        "body": (
            "HomeWorth shows estimates and illustrations only. Home values, remaining balances, "
            "equity, payments, and scenarios are not appraisals, inspections, or commitments to lend. "
            "A lending decision requires a complete application. Rates and costs can change."
        ),
    },
    "ctas": (
        {"intent": "explore_heloc", "label": "Explore a HELOC"},
        {"intent": "check_refi", "label": "Check Refi Options"},
        {"intent": "ask_question", "label": "Ask Zalman a Question"},
    ),
}


def advisor_lines() -> list[str]:
    advisor = BRAND["advisor"]
    lender = BRAND["lender"]
    return [
        advisor["name"],
        f"{advisor['role']}, NMLS #{advisor['nmls']}",
        lender["legal_name"],
        f"NMLS #{lender['nmls']}",
        lender["equal_housing"],
    ]


def cta_message(intent: str, first_name: str) -> str:
    name = first_name or "this homeowner"
    messages = {
        "explore_heloc": f"Saved. This demo recorded that {name} wants to explore a HELOC. Nothing was emailed or texted.",
        "check_refi": f"Saved. This demo recorded that {name} wants to check refinance options. Nothing was emailed or texted.",
        "ask_question": f"Saved. This demo recorded a question for the loan officer from {name}. Nothing was emailed or texted.",
    }
    return messages.get(intent, "Saved. Nothing was emailed or texted.")
