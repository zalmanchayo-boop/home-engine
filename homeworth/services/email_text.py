"""Plain-text helpers for HomeWorth emails."""
from __future__ import annotations

from ..seed import full_address
from .loan_officers import officer_for_homeowner


def greeting_name(homeowner: dict) -> str:
    return str((homeowner or {}).get("first_name") or "").strip() or "there"


def advisor_signature(homeowner: dict | None = None) -> str:
    advisor = officer_for_homeowner(homeowner)
    company = str(advisor.get("company") or "").strip()
    return "\n".join(
        [
            advisor["name"],
            f"{advisor['role']}, NMLS #{advisor['nmls']}",
            f"{company} NMLS #{advisor['company_nmls']}",
            advisor["equal_housing"],
        ]
    )


def digest_plain_text(
    homeowner: dict,
    *,
    month_label: str,
    dashboard_url: str,
    unsubscribe_href: str,
) -> str:
    """Click-to-reveal monthly digest text. Never includes value or equity figures."""
    address = full_address(homeowner)
    lines = [
        f"Hi {greeting_name(homeowner)},",
        "",
        f"Your {month_label} home value estimate is ready.",
        f"Your home report has been updated for {address}.",
        "Open it to see this month's figures.",
        "",
        "See your value:",
        dashboard_url,
        "",
        advisor_signature(homeowner),
        "",
        f"Unsubscribe: {unsubscribe_href}",
    ]
    return "\n".join(lines)


def market_pulse_plain_text(
    homeowner: dict,
    *,
    zip_code: str,
    month_label: str,
    dashboard_url: str,
    unsubscribe_href: str,
    temperature_label: str = "",
) -> str:
    zip_code = str(zip_code or homeowner.get("zip") or "ZIP")
    headline = temperature_label.strip() or f"{zip_code} market update"
    lines = [
        f"Hi {greeting_name(homeowner)},",
        "",
        f"{headline} for {month_label}.",
        f"Open the {zip_code} report for the local snapshot.",
        "",
        f"See {zip_code} report:",
        dashboard_url,
        "",
        advisor_signature(homeowner),
        "",
        f"Unsubscribe: {unsubscribe_href}",
    ]
    return "\n".join(lines)


def intro_plain_text(
    homeowner: dict,
    *,
    subject: str,
    line: str,
    start_url: str,
    unsubscribe_href: str,
) -> str:
    lines = [
        f"Hi {greeting_name(homeowner)},",
        "",
        subject,
        line,
        "",
        "See your home's value:",
        start_url,
        "",
        advisor_signature(homeowner),
        "",
        f"Unsubscribe: {unsubscribe_href}",
    ]
    return "\n".join(lines)
