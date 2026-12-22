"""Create and update HomeWorth homeowners from admin forms, CSV, or Bigin."""
from __future__ import annotations

import csv
import io
import re
import secrets
import time
from datetime import date
from typing import Any

from ..seed import full_address
from ..store import (
    get_homeowner_by_bigin,
    get_homeowner_by_email,
    get_homeowner_record,
    save_homeowner,
)
from .loan_officers import resolve_loan_officer_id

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _slug_token(first: str, last: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", f"{first}-{last}".lower()).strip("-") or "home"
    token = f"{base[:40]}-{secrets.token_hex(2)}"
    if len(token) < 8:
        token = f"home-{secrets.token_hex(4)}"
    return token[:64]


def _split_name(payload: dict) -> tuple[str, str]:
    first = str(payload.get("first_name") or payload.get("firstName") or "").strip()
    last = str(payload.get("last_name") or payload.get("lastName") or "").strip()
    if first or last:
        return first or "Homeowner", last or "Owner"
    name = str(payload.get("name") or "").strip()
    if not name:
        return "Homeowner", "Owner"
    parts = name.split(None, 1)
    if len(parts) == 1:
        return parts[0], "Owner"
    return parts[0], parts[1]


def _as_float(value, default=None):
    if value in (None, ""):
        return default
    try:
        return float(str(value).replace(",", "").replace("$", ""))
    except (TypeError, ValueError):
        return default


def normalize_homeowner(payload: dict, existing: dict | None = None) -> dict[str, Any]:
    first, last = _split_name(payload)
    email = str(payload.get("email") or (existing or {}).get("email") or "").strip().lower()
    if not EMAIL_RE.match(email):
        raise ValueError("A valid email is required")
    address = str(
        payload.get("address")
        or payload.get("street")
        or payload.get("street_address")
        or (existing or {}).get("address")
        or ""
    ).strip()
    city = str(payload.get("city") or (existing or {}).get("city") or "").strip()
    state = str(payload.get("state") or (existing or {}).get("state") or "").strip().upper()
    zip_code = str(payload.get("zip") or payload.get("zip_code") or (existing or {}).get("zip") or "").strip()
    if not address or not city or not state or not zip_code:
        raise ValueError("Street address, city, state, and zip are required")

    purchase_price = _as_float(payload.get("purchase_price", payload.get("purchasePrice")), None)
    mortgage_balance = _as_float(
        payload.get("mortgage_balance", payload.get("mortgageBalance", payload.get("balance"))),
        None,
    )
    rate = _as_float(payload.get("rate") or payload.get("mortgage_rate"), None)
    monthly_pi = _as_float(
        payload.get("monthly_pi", payload.get("monthlyPi", payload.get("pi"))),
        None,
    )
    remaining_months = payload.get("remaining_months", payload.get("remainingMonths"))
    try:
        remaining_months = int(remaining_months) if remaining_months not in (None, "") else None
    except (TypeError, ValueError):
        remaining_months = None
    escrow_monthly = _as_float(
        payload.get("escrow_monthly", payload.get("escrowMonthly", payload.get("escrow"))),
        None,
    )
    today = date.today()
    purchase_date = str(payload.get("purchase_date") or payload.get("purchaseDate") or (existing or {}).get("purchase_date") or "").strip()
    if purchase_price is None:
        existing_price = (existing or {}).get("purchase_price")
        purchase_price = float(existing_price) if existing_price not in (None, "") else None
    if not purchase_date:
        purchase_date = None
    first_payment = str(payload.get("first_payment") or payload.get("firstPayment") or (existing or {}).get("first_payment") or "").strip()
    if not first_payment and purchase_date:
        year, month, _day = purchase_date.split("-")
        first_payment = f"{year}-{month}-01"
    if not first_payment:
        first_payment = None

    if rate is None:
        rate = float((existing or {}).get("rate") or 6.5)
    if monthly_pi is None:
        monthly_pi = (existing or {}).get("monthly_pi")
    if remaining_months is None:
        remaining_months = (existing or {}).get("remaining_months")
    if escrow_monthly is None:
        escrow_monthly = (existing or {}).get("escrow_monthly")
    loan_amount = _as_float(payload.get("loan_amount", payload.get("loanAmount")), None)
    if loan_amount is None:
        if (existing or {}).get("loan_amount"):
            loan_amount = float(existing["loan_amount"])
        elif mortgage_balance:
            loan_amount = mortgage_balance
        elif purchase_price:
            loan_amount = round(purchase_price * 0.8, 2)
        else:
            loan_amount = 0.0
    if mortgage_balance is None:
        mortgage_balance = (existing or {}).get("mortgage_balance")
    if remaining_months is None and monthly_pi and mortgage_balance and rate:
        from ..amort import remaining_term_months

        remaining_months = remaining_term_months(float(mortgage_balance), float(rate), float(monthly_pi))

    token = str(payload.get("token") or (existing or {}).get("token") or _slug_token(first, last))
    property_key = str(
        payload.get("property_key") or (existing or {}).get("property_key") or f"hw-{token}"
    )
    scenario = (existing or {}).get("scenario") or payload.get("scenario") or "imported"
    return {
        "id": (existing or {}).get("id"),
        "token": token,
        "property_key": property_key,
        "first_name": first if payload.get("name") or payload.get("first_name") or payload.get("firstName") or not existing else existing["first_name"],
        "last_name": last if payload.get("name") or payload.get("last_name") or payload.get("lastName") or not existing else existing["last_name"],
        "email": email,
        "address": address,
        "city": city,
        "state": state,
        "zip": zip_code,
        "neighborhood": payload.get("neighborhood") or (existing or {}).get("neighborhood") or city,
        "beds": _as_float(payload.get("beds"), (existing or {}).get("beds") or 3),
        "baths": _as_float(payload.get("baths"), (existing or {}).get("baths") or 2),
        "sqft": int(_as_float(payload.get("sqft"), (existing or {}).get("sqft") or 1500) or 1500),
        "purchase_price": purchase_price,
        "purchase_date": purchase_date,
        "loan_amount": loan_amount or 0,
        "mortgage_balance": mortgage_balance,
        "rate": rate,
        "term_years": int(payload.get("term_years") or (existing or {}).get("term_years") or 30),
        "first_payment": first_payment,
        "monthly_pi": monthly_pi,
        "remaining_months": remaining_months,
        "escrow_monthly": escrow_monthly,
        "opted_in_at": payload.get("opted_in_at", (existing or {}).get("opted_in_at")),
        "credit": payload.get("credit") or (existing or {}).get("credit"),
        "scenario": scenario,
        "scenario_title": (existing or {}).get("scenario_title") or "Homeowner report",
        "dashboard_lead": (existing or {}).get("dashboard_lead") or "Your monthly home equity report.",
        "lat": payload.get("lat", (existing or {}).get("lat")),
        "lon": payload.get("lon", (existing or {}).get("lon")),
        "bigin_contact_id": payload.get("bigin_contact_id")
        or payload.get("biginContactId")
        or (existing or {}).get("bigin_contact_id"),
        "loan_officer_id": resolve_loan_officer_id(payload, existing),
        "phone": str(payload.get("phone") or (existing or {}).get("phone") or "").strip(),
    }


def upsert_homeowner(payload: dict) -> dict[str, Any]:
    existing = None
    bigin_id = str(payload.get("bigin_contact_id") or payload.get("biginContactId") or "").strip()
    email = str(payload.get("email") or "").strip()
    token = str(payload.get("token") or "").strip()
    if bigin_id:
        existing = get_homeowner_by_bigin(bigin_id)
    if existing is None and email:
        existing = get_homeowner_by_email(email)
    if existing is None and token:
        existing = get_homeowner_record(token)
    record = normalize_homeowner(payload, existing)
    if existing:
        record["token"] = existing["token"]
        record["property_key"] = existing["property_key"]
        record["id"] = existing["id"]
        if existing.get("scenario") and existing["scenario"] != "imported":
            record["scenario"] = existing["scenario"]
            record["scenario_title"] = existing.get("scenario_title")
            record["dashboard_lead"] = existing.get("dashboard_lead")
            record["first_name"] = payload.get("first_name") or payload.get("firstName") or existing["first_name"]
            record["last_name"] = payload.get("last_name") or payload.get("lastName") or existing["last_name"]
            if payload.get("name") and not payload.get("first_name"):
                first, last = _split_name(payload)
                record["first_name"] = first
                record["last_name"] = last
    if existing and not (
        payload.get("address")
        or payload.get("street")
        or payload.get("street_address")
        or payload.get("city")
        or payload.get("name")
        or payload.get("first_name")
        or payload.get("firstName")
    ):
        # Assignment-only updates keep the stored property facts.
        record["first_name"] = existing["first_name"]
        record["last_name"] = existing["last_name"]
        record["address"] = existing["address"]
        record["city"] = existing["city"]
        record["state"] = existing["state"]
        record["zip"] = existing["zip"]
    if record.get("opted_in_at") in (None, "") and record.get("scenario") != "prospect":
        record["opted_in_at"] = (existing or {}).get("opted_in_at") or time.time()
    saved = save_homeowner(record)
    saved["dashboard_path"] = f"/d/{saved['token']}"
    saved["full_address"] = full_address(saved)
    saved["start_path"] = f"/start/{saved['token']}"
    return saved


def import_homeowners_csv(text: str) -> dict[str, Any]:
    reader = csv.DictReader(io.StringIO(text))
    created = []
    errors = []
    for index, row in enumerate(reader, start=2):
        cleaned = {(key or "").strip().lower().replace(" ", "_"): (value or "").strip() for key, value in row.items()}
        try:
            saved = upsert_homeowner(cleaned)
            created.append({"email": saved["email"], "token": saved["token"], "dashboard_path": saved["dashboard_path"]})
        except Exception as exc:
            errors.append({"row": index, "error": str(exc)})
    return {"ok": not errors, "imported": len(created), "homeowners": created, "errors": errors}
