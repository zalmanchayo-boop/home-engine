"""Homeowner opt-in: invite links, public start, statement confirmation."""
from __future__ import annotations

import time
from typing import Any

from ..seed import full_address
from ..store import get_homeowner_by_email, get_homeowner_record, save_homeowner, save_referral
from .homeowners import _slug_token, _split_name, upsert_homeowner
from .loan_officers import resolve_loan_officer_id
from .statement import parse_full_address


def upsert_prospect(payload: dict) -> dict[str, Any]:
    first, last = _split_name(payload)
    email = str(payload.get("email") or "").strip().lower()
    if not email or "@" not in email:
        raise ValueError("A valid email is required")
    existing = get_homeowner_by_email(email)
    token = str(payload.get("token") or (existing or {}).get("token") or _slug_token(first, last))
    address_bits = parse_full_address(str(payload.get("full_address") or payload.get("address_line") or ""))
    address = str(payload.get("address") or address_bits.get("address") or (existing or {}).get("address") or "").strip()
    city = str(payload.get("city") or address_bits.get("city") or (existing or {}).get("city") or "").strip()
    state = str(payload.get("state") or address_bits.get("state") or (existing or {}).get("state") or "").strip().upper()
    zip_code = str(payload.get("zip") or address_bits.get("zip") or (existing or {}).get("zip") or "").strip()
    record = {
        "id": (existing or {}).get("id"),
        "token": (existing or {}).get("token") or token,
        "property_key": (existing or {}).get("property_key") or f"hw-{token}",
        "first_name": first if payload.get("name") or payload.get("first_name") or not existing else existing["first_name"],
        "last_name": last if payload.get("name") or payload.get("last_name") or not existing else existing["last_name"],
        "email": email,
        "address": address,
        "city": city,
        "state": state,
        "zip": zip_code,
        "neighborhood": payload.get("neighborhood") or (existing or {}).get("neighborhood") or city,
        "beds": (existing or {}).get("beds") or 3,
        "baths": (existing or {}).get("baths") or 2,
        "sqft": (existing or {}).get("sqft") or 1500,
        "purchase_price": (existing or {}).get("purchase_price"),
        "purchase_date": (existing or {}).get("purchase_date"),
        "loan_amount": (existing or {}).get("loan_amount") or 0,
        "mortgage_balance": (existing or {}).get("mortgage_balance"),
        "rate": (existing or {}).get("rate") or 6.5,
        "term_years": (existing or {}).get("term_years") or 30,
        "first_payment": (existing or {}).get("first_payment"),
        "monthly_pi": (existing or {}).get("monthly_pi"),
        "remaining_months": (existing or {}).get("remaining_months"),
        "escrow_monthly": (existing or {}).get("escrow_monthly"),
        "opted_in_at": (existing or {}).get("opted_in_at"),
        "credit": (existing or {}).get("credit"),
        "scenario": (existing or {}).get("scenario") or "prospect",
        "scenario_title": (existing or {}).get("scenario_title") or "Homeowner invite",
        "dashboard_lead": (existing or {}).get("dashboard_lead") or "Your monthly home equity report.",
        "lat": (existing or {}).get("lat"),
        "lon": (existing or {}).get("lon"),
        "bigin_contact_id": payload.get("bigin_contact_id") or (existing or {}).get("bigin_contact_id"),
        "loan_officer_id": resolve_loan_officer_id(payload, existing),
        "phone": str(payload.get("phone") or (existing or {}).get("phone") or "").strip(),
    }
    if existing and existing.get("opted_in_at"):
        record["scenario"] = existing.get("scenario") or "imported"
    saved = save_homeowner(record)
    saved["start_path"] = f"/start/{saved['token']}"
    saved["dashboard_path"] = f"/d/{saved['token']}"
    return saved


def complete_optin(payload: dict, *, token: str | None = None) -> dict[str, Any]:
    existing = get_homeowner_record(token) if token else None
    email = str(payload.get("email") or (existing or {}).get("email") or "").strip().lower()
    if existing is None and email:
        existing = get_homeowner_by_email(email)
    address_line = str(payload.get("full_address") or payload.get("property_address") or "").strip()
    parsed = parse_full_address(address_line) if address_line else {}
    body = {
        "name": payload.get("name") or "",
        "first_name": payload.get("first_name") or (existing or {}).get("first_name"),
        "last_name": payload.get("last_name") or (existing or {}).get("last_name"),
        "email": email,
        "address": payload.get("address") or parsed.get("address") or (existing or {}).get("address"),
        "city": payload.get("city") or parsed.get("city") or (existing or {}).get("city"),
        "state": payload.get("state") or parsed.get("state") or (existing or {}).get("state"),
        "zip": payload.get("zip") or parsed.get("zip") or (existing or {}).get("zip"),
        "mortgage_balance": payload.get("mortgage_balance") or payload.get("balance"),
        "rate": payload.get("rate"),
        "monthly_pi": payload.get("monthly_pi") or payload.get("monthlyPi"),
        "escrow_monthly": payload.get("escrow_monthly") or payload.get("escrow"),
        "purchase_price": payload.get("purchase_price"),
        "purchase_date": payload.get("purchase_date"),
        "loan_officer_id": payload.get("loan_officer_id") or (existing or {}).get("loan_officer_id"),
        "token": (existing or {}).get("token") or token,
        "scenario": "optin",
        "opted_in_at": time.time(),
    }
    if existing:
        body["token"] = existing["token"]
        if not body.get("name") and not body.get("first_name"):
            body["first_name"] = existing["first_name"]
            body["last_name"] = existing["last_name"]
    saved = upsert_homeowner(body)
    saved["opted_in_at"] = saved.get("opted_in_at") or time.time()
    # upsert_homeowner already stamps opted_in_at for non-prospects; persist scenario.
    saved = save_homeowner({**saved, "scenario": "optin", "opted_in_at": time.time()})
    ref = str(payload.get("ref") or payload.get("referred_by") or "").strip()
    if ref and ref != saved["token"] and get_homeowner_record(ref):
        save_referral(saved["token"], ref)
        saved["referred_by"] = ref
    saved["dashboard_path"] = f"/d/{saved['token']}"
    saved["full_address"] = full_address(saved)
    return saved
