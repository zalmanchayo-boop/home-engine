"""Mid-month ZIP market pulse emails. Cached market data only; never calls RentCast."""
from __future__ import annotations

from datetime import date, datetime, timezone

from ..config import base_url
from ..providers.resend_email import send_email
from ..seed import full_address, full_name, is_demo_homeowner
from ..store import (
    get_homeowner_by_id,
    last_market_pulse_send,
    list_homeowners,
    month_key,
    record_market_pulse_send,
)
from .email_text import market_pulse_plain_text
from .market import cached_zip_stats
from .suppression import homeowner_mail_headers, is_suppressed, suppression_skip, unsubscribe_url


def _month_label(year_month: str) -> str:
    year, month = year_month.split("-")
    return date(int(year), int(month), 1).strftime("%B %Y")


def pulse_subject(zip_code: str, temperature: dict | None) -> str:
    zip_code = str(zip_code or "").strip() or "ZIP"
    if temperature and temperature.get("label"):
        return f"{zip_code} market update: {temperature['label']} market this month"
    return f"{zip_code} market update this month"


def market_stats_for_homeowner(homeowner: dict) -> dict | None:
    return cached_zip_stats(homeowner.get("zip") or "", homeowner.get("property_key") or "")


def render_market_pulse_html(homeowner: dict, *, year_month: str | None = None) -> str | None:
    stats = market_stats_for_homeowner(homeowner)
    if not stats:
        return None
    from ..pages import market_pulse_email_inner

    ym = year_month or month_key()
    href = f"{base_url()}/d/{homeowner['token']}?src=market_email#market"
    inner = market_pulse_email_inner(
        homeowner,
        href,
        _month_label(ym),
        stats=stats,
        asset_base=base_url(),
        unsubscribe_href=unsubscribe_url(homeowner),
    )
    return (
        "<!doctype html><html><body style=\"margin:0;background:#f9f7f1;\">"
        + inner
        + "</body></html>"
    )


def render_market_pulse_text(homeowner: dict, *, year_month: str | None = None) -> str | None:
    stats = market_stats_for_homeowner(homeowner)
    if not stats:
        return None
    ym = year_month or month_key()
    zip_code = str(homeowner.get("zip") or stats.get("zip") or "")
    temperature = stats.get("temperature") or {}
    return market_pulse_plain_text(
        homeowner,
        zip_code=zip_code,
        month_label=_month_label(ym),
        dashboard_url=f"{base_url()}/d/{homeowner['token']}?src=market_email#market",
        unsubscribe_href=unsubscribe_url(homeowner),
        temperature_label=str(temperature.get("headline") or temperature.get("label") or ""),
    )


def send_market_pulse(
    homeowner_id: int,
    dry_run: bool = False,
    *,
    year_month: str | None = None,
    http_post=None,
    force: bool = False,
) -> dict:
    homeowner = get_homeowner_by_id(int(homeowner_id))
    if homeowner is None:
        return {"ok": False, "error": "not_found"}
    ym = year_month or month_key()
    if is_demo_homeowner(homeowner) and not dry_run:
        return {
            "ok": True,
            "skipped": True,
            "reason": "demo_profile",
            "homeowner_id": homeowner["id"],
            "token": homeowner["token"],
            "month": ym,
        }
    if is_suppressed(homeowner):
        skipped = suppression_skip(homeowner)
        skipped["month"] = ym
        if not dry_run:
            record_market_pulse_send(
                homeowner_id=homeowner["id"],
                token=homeowner["token"],
                email=homeowner["email"],
                year_month=ym,
                status="skipped",
                dry_run=False,
                detail="suppressed",
            )
        return skipped
    if not homeowner.get("opted_in_at"):
        return {
            "ok": True,
            "skipped": True,
            "reason": "not_opted_in",
            "homeowner_id": homeowner["id"],
            "token": homeowner["token"],
        }
    stats = market_stats_for_homeowner(homeowner)
    if not stats:
        return {
            "ok": True,
            "skipped": True,
            "reason": "no_cached_market",
            "homeowner_id": homeowner["id"],
            "token": homeowner["token"],
            "month": ym,
            "rentcast_calls": 0,
        }
    existing = last_market_pulse_send(homeowner["token"], ym)
    if existing and not dry_run and not force:
        return {
            "ok": True,
            "skipped": True,
            "reason": "already_sent",
            "homeowner_id": homeowner["id"],
            "token": homeowner["token"],
            "month": ym,
        }
    html = render_market_pulse_html(homeowner, year_month=ym)
    text = render_market_pulse_text(homeowner, year_month=ym) or ""
    temperature = stats.get("temperature") or {}
    zip_code = str(homeowner.get("zip") or stats.get("zip") or "")
    subject = pulse_subject(zip_code, temperature)
    dashboard_url = f"{base_url()}/d/{homeowner['token']}?src=market_email#market"
    preview = {
        "ok": True,
        "dry_run": dry_run,
        "homeowner_id": homeowner["id"],
        "token": homeowner["token"],
        "email": homeowner["email"],
        "name": full_name(homeowner),
        "address": full_address(homeowner),
        "month": ym,
        "subject": subject,
        "html": html,
        "text": text,
        "dashboard_url": dashboard_url,
        "unsubscribe_url": unsubscribe_url(homeowner),
        "temperature": temperature,
        "zip": zip_code,
        "rentcast_calls": 0,
    }
    if dry_run:
        record_market_pulse_send(
            homeowner_id=homeowner["id"],
            token=homeowner["token"],
            email=homeowner["email"],
            year_month=ym,
            status="preview",
            dry_run=True,
            detail="dry_run",
        )
        return preview
    try:
        sent = send_email(
            to=homeowner["email"],
            subject=subject,
            html=html,
            text=text,
            headers=homeowner_mail_headers(homeowner),
            http_post=http_post,
            homeowner_facing=True,
        )
    except Exception as exc:
        record_market_pulse_send(
            homeowner_id=homeowner["id"],
            token=homeowner["token"],
            email=homeowner["email"],
            year_month=ym,
            status="error",
            dry_run=False,
            detail=str(exc)[:240],
        )
        return {"ok": False, "error": str(exc), "homeowner_id": homeowner["id"], "token": homeowner["token"]}
    record_market_pulse_send(
        homeowner_id=homeowner["id"],
        token=homeowner["token"],
        email=homeowner["email"],
        year_month=ym,
        status="sent",
        dry_run=False,
        provider_id=sent.get("id"),
    )
    preview["provider_id"] = sent.get("id")
    preview["sent_at"] = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    return preview


def send_due_market_pulses(
    month_key_value: str | None = None,
    dry_run: bool = False,
    *,
    http_post=None,
) -> dict:
    ym = month_key_value or month_key()
    results = []
    for homeowner in list_homeowners():
        results.append(
            send_market_pulse(
                homeowner["id"],
                dry_run=dry_run,
                year_month=ym,
                http_post=http_post,
            )
        )
    sent = sum(1 for row in results if row.get("ok") and not row.get("skipped") and not dry_run)
    skipped = sum(1 for row in results if row.get("skipped"))
    failed = sum(1 for row in results if not row.get("ok"))
    return {
        "ok": failed == 0,
        "month": ym,
        "dry_run": dry_run,
        "sent": sent,
        "skipped": skipped,
        "failed": failed,
        "rentcast_calls": 0,
        "results": results,
    }
