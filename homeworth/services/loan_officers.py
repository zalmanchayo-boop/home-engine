"""Resolve the loan officer assigned to a homeowner."""
from __future__ import annotations

import re
from typing import Any

from ..brand import BRAND
from ..config import LEGACY_LO_CONTACT_EMAIL, PREVIOUS_LO_ALERT_EMAIL, lo_alert_email
from ..store import (
    default_loan_officer,
    get_loan_officer,
    get_loan_officer_by_email,
    list_loan_officers,
    save_loan_officer,
)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
DISPLAY_NAME_FIXES = {
    "zalmanchayo": "Zalman Chayo",
}


def phone_tel(display: str) -> str:
    digits = re.sub(r"\D", "", display or "")
    if len(digits) == 10:
        return "+1" + digits
    if digits:
        return "+" + digits
    return ""


def first_name(name: str) -> str:
    parts = (name or "").strip().split()
    if not parts:
        return "there"
    token = parts[0]
    repaired = DISPLAY_NAME_FIXES.get(re.sub(r"[^a-z]", "", token.lower()))
    if repaired:
        return repaired.split()[0]
    return token


def payload_loan_officer_name(payload: dict) -> str:
    return str(
        payload.get("lo_name")
        or payload.get("loan_officer_name")
        or payload.get("loanOfficerName")
        or ""
    ).strip()


def payload_loan_officer_email(payload: dict) -> str:
    return str(
        payload.get("loan_officer_email")
        or payload.get("loanOfficerEmail")
        or payload.get("lo_email")
        or ""
    ).strip().lower()


def repair_display_name(name: str) -> str:
    compact = re.sub(r"[^a-z]", "", (name or "").lower())
    return DISPLAY_NAME_FIXES.get(compact) or (name or "").strip()


def repair_loan_officer_display_names() -> int:
    """Fix handle-derived names such as Zalmanchayo on startup."""
    updated = 0
    for officer in list_loan_officers():
        repaired = repair_display_name(officer.get("name") or "")
        if repaired and repaired != officer.get("name"):
            save_loan_officer({**officer, "name": repaired})
            updated += 1
    return updated


def upsert_loan_officer(payload: dict, existing: dict | None = None) -> dict[str, Any] | None:
    """Create or update a loan officer. A non-empty display name always wins."""
    raw_id = payload.get("loan_officer_id", payload.get("loanOfficerId", payload.get("id")))
    email = payload_loan_officer_email(payload)
    if not email and payload.get("id") not in (None, "") and payload.get("email"):
        email = str(payload.get("email") or "").strip().lower()
    officer = existing
    if raw_id not in (None, ""):
        officer = get_loan_officer(int(raw_id))
        if officer is None:
            raise ValueError("Unknown loan_officer_id")
        email = email or str(officer.get("email") or "").strip().lower()
    elif email:
        if not EMAIL_RE.match(email):
            raise ValueError("A valid loan_officer_email is required")
        officer = get_loan_officer_by_email(email)
    elif officer is None:
        return None

    name = payload_loan_officer_name(payload)
    if officer is None:
        local = email.split("@")[0].replace(".", " ").replace("_", " ").title()
        officer = save_loan_officer(
            {
                "name": repair_display_name(name or local),
                "email": email,
                "phone": payload.get("loan_officer_phone") or payload.get("loanOfficerPhone") or "",
                "nmls": payload.get("loan_officer_nmls") or payload.get("loanOfficerNmls") or "",
                "company": payload.get("loan_officer_company")
                or payload.get("loanOfficerCompany")
                or BRAND["lender"]["legal_name"],
            }
        )
        return officer

    updates = dict(officer)
    if name:
        updates["name"] = repair_display_name(name)
    phone = payload.get("loan_officer_phone", payload.get("loanOfficerPhone"))
    nmls = payload.get("loan_officer_nmls", payload.get("loanOfficerNmls"))
    company = payload.get("loan_officer_company", payload.get("loanOfficerCompany"))
    if phone not in (None, ""):
        updates["phone"] = phone
    if nmls not in (None, ""):
        updates["nmls"] = nmls
    if company not in (None, ""):
        updates["company"] = company
    if email and email != str(officer.get("email") or "").strip().lower():
        if not EMAIL_RE.match(email):
            raise ValueError("A valid loan_officer_email is required")
        updates["email"] = email
    if updates != officer:
        return save_loan_officer(updates)
    return officer


def resolve_loan_officer_id(payload: dict, existing: dict | None = None) -> int | None:
    raw_id = payload.get("loan_officer_id", payload.get("loanOfficerId"))
    email = payload_loan_officer_email(payload)
    name = payload_loan_officer_name(payload)

    if raw_id not in (None, ""):
        officer = upsert_loan_officer(payload)
        return int(officer["id"]) if officer else None

    if email:
        officer = upsert_loan_officer(payload)
        return int(officer["id"]) if officer else None

    current = None
    if existing and existing.get("loan_officer_id"):
        current = get_loan_officer(int(existing["loan_officer_id"]))
    if current is None:
        current = default_loan_officer()
    if current and name:
        current = upsert_loan_officer({**payload, "loan_officer_id": current["id"], "lo_name": name})
    return int(current["id"]) if current else None


def officer_for_homeowner(homeowner: dict | None) -> dict[str, Any]:
    officer = None
    if homeowner and homeowner.get("loan_officer_id"):
        officer = get_loan_officer(int(homeowner["loan_officer_id"]))
    if officer is None:
        officer = default_loan_officer()
    brand = BRAND["advisor"]
    lender = BRAND["lender"]
    name = repair_display_name((officer or {}).get("name") or brand["name"])
    phone = str((officer.get("phone") if officer else None) or "").strip() or brand["phone_display"]
    nmls = (officer.get("nmls") if officer else None) or brand["nmls"]
    company = (officer.get("company") if officer else None) or lender["legal_name"]
    email = str((officer or {}).get("email") or "").strip() or LEGACY_LO_CONTACT_EMAIL
    return {
        "id": (officer or {}).get("id"),
        "name": name,
        "first_name": first_name(name),
        "role": brand["role"],
        "nmls": nmls,
        "phone_display": phone,
        "phone_tel": phone_tel(phone) or brand["phone_tel"],
        "email": email,
        "company": company,
        "company_nmls": lender["nmls"],
        "equal_housing": lender["equal_housing"],
        "instant_alerts_enabled": bool((officer or {}).get("instant_alerts_enabled", True)),
        "daily_recap_enabled": bool((officer or {}).get("daily_recap_enabled", True)),
        "weekly_recap_enabled": bool((officer or {}).get("weekly_recap_enabled", True)),
    }


def alert_recipient_for_officer(officer: dict[str, Any] | None) -> str:
    """Inbox for LO instant alerts and recaps. Never silently falls back to the work mailbox."""
    configured = lo_alert_email()
    email = str((officer or {}).get("email") or "").strip()
    lowered = email.lower()
    default = default_loan_officer()
    is_default = bool(
        default
        and (officer or {}).get("id")
        and int(officer["id"]) == int(default["id"])
    )
    remappable = {
        "",
        LEGACY_LO_CONTACT_EMAIL.lower(),
        configured.lower(),
        PREVIOUS_LO_ALERT_EMAIL.lower(),
        "zalman@wecanlendit.com",
    }
    if is_default or lowered in remappable:
        if is_default and email and lowered not in remappable:
            return email
        return configured
    return email


def advisor_lines_for(officer: dict[str, Any] | None = None) -> list[str]:
    profile = officer or officer_for_homeowner(None)
    return [
        profile["name"],
        f"{profile['role']}, NMLS #{profile['nmls']}",
        profile["company"],
        f"NMLS #{profile['company_nmls']}",
        profile["equal_housing"],
    ]
