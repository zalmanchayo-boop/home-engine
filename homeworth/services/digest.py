"""Monthly digest sending. Never calls RentCast."""
from __future__ import annotations

from datetime import date, datetime, timezone

from ..config import base_url
from ..providers.resend_email import send_email
from ..seed import full_address, full_name
from ..store import (
    get_homeowner_by_id,
    last_digest_send,
    list_homeowners,
    month_key,
    record_digest_send,
)
from .valuation import comps_for_homeowner


def _month_label(year_month: str) -> str:
    year, month = year_month.split("-")
    return date(int(year), int(month), 1).strftime("%B %Y")


def render_digest_html(homeowner: dict, *, year_month: str | None = None) -> str:
    ym = year_month or month_key()
    from ..pages import email_inner

    href = f"{base_url()}/d/{homeowner['token']}?src=email"
    html = email_inner(
        homeowner,
        href,
        _month_label(ym),
        asset_base=base_url(),
        sales=comps_for_homeowner(homeowner, allow_sample=True),
    )
    return (
        "<!doctype html><html><body style=\"margin:0;background:#f9f7f1;\">"
        + html
        + "</body></html>"
    )


def send_monthly_digest(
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
    if not homeowner.get("opted_in_at"):
        return {
            "ok": True,
            "skipped": True,
            "reason": "not_opted_in",
            "homeowner_id": homeowner["id"],
            "token": homeowner["token"],
        }
    ym = year_month or month_key()
    existing = last_digest_send(homeowner["token"], ym)
    if existing and not dry_run and not force:
        return {
            "ok": True,
            "skipped": True,
            "reason": "already_sent",
            "homeowner_id": homeowner["id"],
            "token": homeowner["token"],
            "month": ym,
        }
    html = render_digest_html(homeowner, year_month=ym)
    subject = f"Your { _month_label(ym) } HomeWorth estimate is ready"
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
        "dashboard_url": f"{base_url()}/d/{homeowner['token']}?src=email",
        "rentcast_calls": 0,
    }
    if dry_run:
        record_digest_send(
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
            text=f"See your { _month_label(ym) } home value: {preview['dashboard_url']}",
            http_post=http_post,
        )
    except Exception as exc:
        record_digest_send(
            homeowner_id=homeowner["id"],
            token=homeowner["token"],
            email=homeowner["email"],
            year_month=ym,
            status="error",
            dry_run=False,
            detail=str(exc)[:240],
        )
        return {"ok": False, "error": str(exc), "homeowner_id": homeowner["id"], "token": homeowner["token"]}
    record_digest_send(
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


def send_due_digests(
    month_key_value: str | None = None,
    dry_run: bool = False,
    *,
    http_post=None,
) -> dict:
    ym = month_key_value or month_key()
    results = []
    for homeowner in list_homeowners():
        results.append(
            send_monthly_digest(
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
