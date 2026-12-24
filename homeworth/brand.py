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
        "ink": "#212c33",
        "ink_soft": "#465660",
        "navy": "#2d3a50",
        "navy_deep": "#0d1018",
        "paper": "#f9f7f1",
        "paper_deep": "#f1ede2",
        "band": "#f2eee6",
        "card": "#ffffff",
        "accent": "#055AC0",
        "accent_dark": "#2d3a50",
        "accent_soft": "#e7f0fb",
        "gold": "#d8b579",
        "gold_soft": "#e5cfa0",
        "gold_ink": "#9f8451",
        "sage": "#d8b579",
        "sage_soft": "#f6edd9",
        "line": "#e2ddd2",
        "line_strong": "#c0baad",
        "muted": "#465660",
        "warn": "#9f8451",
        "warn_soft": "#f6edd9",
        "bad": "#7a3b32",
        "cream": "#f9f7f1",
    },
    "fonts": {
        "display": "Instrument Serif",
        "sans": "Geist",
        "display_stack": '"Instrument Serif", Georgia, "Times New Roman", serif',
        "sans_stack": '"Geist", system-ui, -apple-system, sans-serif',
        "stylesheet": (
            "https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700"
            "&family=Instrument+Serif:ital@0;1&display=swap"
        ),
    },
    "advisor": {
        "name": "Zalman Chayo",
        "role": "Mortgage Loan Originator",
        "nmls": "1775411",
        "phone_display": "917-499-9599",
        "phone_tel": "+19174999599",
        "headshot_path": "/hw-static/zalman-headshot.jpg",
    },
    "lender": {
        "legal_name": "Meadowbrook Financial Mortgage Bankers Corp.",
        "nmls": "177308",
        "equal_housing": "Equal Housing Lender",
    },
    "compliance": {
        "body": "Estimates only. Not an appraisal or a commitment to lend.",
    },
    "ctas": (
        {"intent": "explore_heloc", "label": "Explore HELOC"},
        {"intent": "drop_pmi", "label": "Drop PMI"},
        {"intent": "check_refi", "label": "Check Refi"},
        {"intent": "ask_question", "label": "Ask Zalman"},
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


def cta_message(intent: str, first_name: str, advisor_first: str = "Zalman") -> str:
    advisor = (advisor_first or "Zalman").strip() or "Zalman"
    if intent == "call_advisor":
        return f"Calling {advisor}."
    if intent == "message_advisor":
        return f"Opening a message to {advisor}."
    return f"Saved. {advisor} will follow up."
