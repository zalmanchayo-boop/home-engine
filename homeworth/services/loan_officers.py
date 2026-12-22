"""Resolve the loan officer assigned to a homeowner."""
from __future__ import annotations

import re
from typing import Any

from ..brand import BRAND
from ..store import (
    default_loan_officer,
    get_loan_officer,
    get_loan_officer_by_email,
    save_loan_officer,
)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def phone_tel(display: str) -> str:
    digits = re.sub(r"\D", "", display or "")
    if len(digits) == 10:
        return "+1" + digits
    if digits:
        return "+" + digits
    return ""


def first_name(name: str) -> str:
    parts = (name or "").strip().split()
    return parts[0] if parts else "there"


def resolve_loan_officer_id(payload: dict, existing: dict | None = None) -> int | None:
    raw_id = payload.get("loan_officer_id", payload.get("loanOfficerId"))
    if raw_id not in (None, ""):
        officer = get_loan_officer(int(raw_id))
        if officer is None:
            raise ValueError("Unknown loan_officer_id")
        return int(officer["id"])

    email = str(
        payload.get("loan_officer_email")
        or payload.get("loanOfficerEmail")
        or payload.get("lo_email")
        or ""
    ).strip().lower()
    if email:
        if not EMAIL_RE.match(email):
            raise ValueError("A valid loan_officer_email is required")
        officer = get_loan_officer_by_email(email)
        if officer is None:
            local = email.split("@")[0].replace(".", " ").replace("_", " ").title()
            officer = save_loan_officer(
                {
                    "name": str(payload.get("loan_officer_name") or local),
                    "email": email,
                    "phone": payload.get("loan_officer_phone") or "",
                    "nmls": payload.get("loan_officer_nmls") or "",
                    "company": payload.get("loan_officer_company") or BRAND["lender"]["legal_name"],
                }
            )
        return int(officer["id"])

    if existing and existing.get("loan_officer_id"):
        return int(existing["loan_officer_id"])
    officer = default_loan_officer()
    return int(officer["id"]) if officer else None


def officer_for_homeowner(homeowner: dict | None) -> dict[str, Any]:
    officer = None
    if homeowner and homeowner.get("loan_officer_id"):
        officer = get_loan_officer(int(homeowner["loan_officer_id"]))
    if officer is None:
        officer = default_loan_officer()
    brand = BRAND["advisor"]
    lender = BRAND["lender"]
    name = (officer or {}).get("name") or brand["name"]
    phone = (officer.get("phone") if officer else None) or (brand["phone_display"] if not officer else "")
    nmls = (officer.get("nmls") if officer else None) or brand["nmls"]
    company = (officer.get("company") if officer else None) or lender["legal_name"]
    return {
        "id": (officer or {}).get("id"),
        "name": name,
        "first_name": first_name(name),
        "role": brand["role"],
        "nmls": nmls,
        "phone_display": phone,
        "phone_tel": phone_tel(phone) or (brand["phone_tel"] if not officer else ""),
        "email": (officer or {}).get("email") or "",
        "company": company,
        "company_nmls": lender["nmls"],
        "equal_housing": lender["equal_housing"],
        "instant_alerts_enabled": bool((officer or {}).get("instant_alerts_enabled", True)),
        "daily_recap_enabled": bool((officer or {}).get("daily_recap_enabled", True)),
        "weekly_recap_enabled": bool((officer or {}).get("weekly_recap_enabled", True)),
    }


def advisor_lines_for(officer: dict[str, Any] | None = None) -> list[str]:
    profile = officer or officer_for_homeowner(None)
    return [
        profile["name"],
        f"{profile['role']}, NMLS #{profile['nmls']}",
        profile["company"],
        f"NMLS #{profile['company_nmls']}",
        profile["equal_housing"],
    ]
