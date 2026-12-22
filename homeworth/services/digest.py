"""Monthly digest sending. Never calls RentCast."""
from __future__ import annotations

from datetime import date, datetime, timezone

from ..amort import loan_pi, payments_made, walk_balance
from ..config import base_url
from ..fmt import money
from ..providers.resend_email import send_email
from ..seed import full_address, full_name
from ..store import (
    get_homeowner_by_id,
    last_digest_send,
    latest_cached_valuation,
    list_homeowners,
    month_key,
    record_digest_send,
)
from .suppression import homeowner_mail_headers, is_suppressed, suppression_skip, unsubscribe_url
from .valuation import comps_for_homeowner


def _month_label(year_month: str) -> str:
    year, month = year_month.split("-")
    return date(int(year), int(month), 1).strftime("%B %Y")


def _parse_date(value) -> date | None:
    text = str(value or "").strip()
    if not text:
        return None
    try:
        return date.fromisoformat(text[:10])
    except ValueError:
        return None


def illustrated_balance(homeowner: dict, *, as_of: date | None = None) -> float | None:
    stored = homeowner.get("mortgage_balance")
    try:
        if stored not in (None, "") and float(stored) > 0:
            return float(stored)
    except (TypeError, ValueError):
        pass
    original = float(homeowner.get("loan_amount") or 0)
    if original <= 0:
        return None
    rate = float(homeowner.get("rate") or 6.5)
    term_years = int(homeowner.get("term_years") or 30)
    first_payment = _parse_date(homeowner.get("first_payment"))
    as_of = as_of or date.today()
    made = payments_made(first_payment, as_of, term_years * 12) if first_payment else 0
    payment = loan_pi(original, rate, term_years, homeowner.get("credit"))
    if payment <= 0:
        return original
    history = walk_balance(original, rate, payment, made)
    return float(history.get("balance") or original)


def cached_email_teaser(homeowner: dict) -> dict | None:
    """Personalized teaser from SQLite cache only. Zero RentCast calls."""
    cached = latest_cached_valuation(homeowner.get("property_key") or "")
    if not cached or cached.get("value") in (None, ""):
        return None
    value = float(cached["value"])
    if value <= 0:
        return None
    balance = illustrated_balance(homeowner)
    equity = None
    equity_pct = None
    if balance is not None:
        equity = round(value - float(balance), 2)
        equity_pct = (equity / value) if value else 0
    if equity is not None and equity_pct is not None and equity_pct >= 0.35 and equity > 0:
        pct = int(round(equity_pct * 100))
        return {
            "kind": "equity",
            "kicker": "Illustrated equity",
            "headline": f"About {pct}% of this home is illustrated as equity",
            "detail": f"Estimated equity {money(equity)} · estimated value {money(value)}",
            "value": value,
            "equity": equity,
            "equity_pct": equity_pct,
            "year_month": cached.get("year_month"),
        }
    return {
        "kind": "value",
        "kicker": "Estimated home value",
        "headline": money(value),
        "detail": "A cached HomeWorth estimate. Open the report for the full picture.",
        "value": value,
        "equity": equity,
        "equity_pct": equity_pct,
        "year_month": cached.get("year_month"),
    }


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
        teaser=cached_email_teaser(homeowner),
        unsubscribe_href=unsubscribe_url(homeowner),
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
    if is_suppressed(homeowner):
        skipped = suppression_skip(homeowner)
        skipped["month"] = year_month or month_key()
        if not dry_run:
            record_digest_send(
                homeowner_id=homeowner["id"],
                token=homeowner["token"],
                email=homeowner["email"],
                year_month=skipped["month"],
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
        "unsubscribe_url": unsubscribe_url(homeowner),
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
            text=(
                f"See your { _month_label(ym) } home value: {preview['dashboard_url']}\n"
                f"Unsubscribe: {preview['unsubscribe_url']}"
            ),
            headers=homeowner_mail_headers(homeowner),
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
