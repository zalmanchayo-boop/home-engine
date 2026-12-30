"""Five-touch introductory opt-in emails. Never send after the homeowner opts in."""
from __future__ import annotations

from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo

from ..config import base_url
from ..pages import intro_email_inner
from ..providers.resend_email import send_email
from ..seed import full_name, is_demo_homeowner

from ..store import (
    get_homeowner_by_id,
    intro_touch_sent,
    last_intro_sent_at,
    last_intro_touch,
    list_homeowners,
    record_intro_send,
)
from .email_text import intro_plain_text
from .suppression import homeowner_mail_headers, is_suppressed, suppression_skip, unsubscribe_url

ET = ZoneInfo("America/New_York")

TOUCHES = {
    1: {
        "subject": "See your home's value",
        "headline": "See your home's value",
        "line": "A private HomeWorth estimate, ready when you are.",
    },
    2: {
        "subject": "Takes 30 seconds",
        "headline": "See your home's value",
        "line": "Enter your balance and rate, or drop your latest statement.",
    },
    3: {
        "subject": "See how much equity you've built",
        "headline": "See your home's value",
        "line": "See how much equity you've built.",
    },
    4: {
        "subject": "See what homes near you just sold for",
        "headline": "See your home's value",
        "line": "See what homes near you just sold for.",
    },
    5: {
        "subject": "Want me to keep your home estimate updated?",
        "headline": "See your home's value",
        "line": "Want me to keep your home estimate updated?",
    },
}


def start_href(homeowner: dict) -> str:
    return f"{base_url()}/start/{homeowner['token']}"


def render_intro_html(homeowner: dict, touch_number: int) -> str:
    touch = TOUCHES[int(touch_number)]
    inner = intro_email_inner(
        homeowner,
        start_href(homeowner),
        touch,
        unsubscribe_href=unsubscribe_url(homeowner),
    )
    return (
        "<!doctype html><html><body style=\"margin:0;background:#f9f7f1;\">"
        + inner
        + "</body></html>"
    )


def preview_intro(homeowner: dict, touch_number: int) -> dict[str, Any]:
    touch_number = int(touch_number)
    if touch_number not in TOUCHES:
        raise ValueError("touch_number must be 1 through 5")
    touch = TOUCHES[touch_number]
    return {
        "ok": True,
        "touch_number": touch_number,
        "subject": touch["subject"],
        "html": render_intro_html(homeowner, touch_number),
        "text": intro_plain_text(
            homeowner,
            subject=touch["subject"],
            line=touch["line"],
            start_url=start_href(homeowner),
            unsubscribe_href=unsubscribe_url(homeowner),
        ),
        "start_url": start_href(homeowner),
        "email": homeowner.get("email"),
        "name": full_name(homeowner),
    }


def next_touch_number(homeowner: dict) -> int | None:
    if homeowner.get("opted_in_at"):
        return None
    last = last_intro_touch(int(homeowner["id"]))
    nxt = last + 1
    return nxt if nxt <= 5 else None


def send_intro_touch(
    homeowner_id: int,
    *,
    touch_number: int | None = None,
    dry_run: bool = False,
    http_post=None,
) -> dict[str, Any]:
    homeowner = get_homeowner_by_id(int(homeowner_id))
    if homeowner is None:
        return {"ok": False, "error": "not_found"}
    if is_demo_homeowner(homeowner) and not dry_run:
        return {
            "ok": True,
            "skipped": True,
            "reason": "demo_profile",
            "homeowner_id": homeowner["id"],
        }
    if is_suppressed(homeowner):
        skipped = suppression_skip(homeowner)
        if not dry_run:
            record_intro_send(
                homeowner_id=homeowner["id"],
                token=homeowner["token"],
                email=homeowner["email"],
                touch_number=int(touch_number or last_intro_touch(homeowner["id"]) or 1),
                status="skipped",
                dry_run=False,
                detail="suppressed",
            )
        return skipped
    if homeowner.get("opted_in_at"):
        return {
            "ok": True,
            "skipped": True,
            "reason": "already_opted_in",
            "homeowner_id": homeowner["id"],
        }
    touch = int(touch_number) if touch_number else next_touch_number(homeowner)
    if not touch:
        return {
            "ok": True,
            "skipped": True,
            "reason": "sequence_complete",
            "homeowner_id": homeowner["id"],
        }
    if touch not in TOUCHES:
        return {"ok": False, "error": "invalid_touch"}
    if not dry_run and intro_touch_sent(homeowner["id"], touch):
        return {
            "ok": True,
            "skipped": True,
            "reason": "already_sent",
            "homeowner_id": homeowner["id"],
            "touch_number": touch,
        }
    preview = preview_intro(homeowner, touch)
    result = {
        **preview,
        "dry_run": dry_run,
        "homeowner_id": homeowner["id"],
        "token": homeowner["token"],
        "rentcast_calls": 0,
    }
    if dry_run:
        record_intro_send(
            homeowner_id=homeowner["id"],
            token=homeowner["token"],
            email=homeowner["email"],
            touch_number=touch,
            status="preview",
            dry_run=True,
        )
        return result
    try:
        sent = send_email(
            to=homeowner["email"],
            subject=preview["subject"],
            html=preview["html"],
            text=preview["text"],
            headers=homeowner_mail_headers(homeowner),
            http_post=http_post,
            homeowner_facing=True,
        )

        record_intro_send(
            homeowner_id=homeowner["id"],
            token=homeowner["token"],
            email=homeowner["email"],
            touch_number=touch,
            status="sent",
            dry_run=False,
            provider_id=sent.get("id"),
        )
        result["provider_id"] = sent.get("id")
        result["sent"] = True
        return result
    except Exception as exc:
        record_intro_send(
            homeowner_id=homeowner["id"],
            token=homeowner["token"],
            email=homeowner["email"],
            touch_number=touch,
            status="error",
            dry_run=False,
            detail=str(exc)[:240],
        )
        return {"ok": False, "error": str(exc)[:240], "homeowner_id": homeowner["id"], "touch_number": touch}


def _et_date(when: datetime | None = None):
    current = when or datetime.now(ET)
    if current.tzinfo is None:
        current = current.replace(tzinfo=ET)
    return current.astimezone(ET).date()


def send_due_intro_sequence(
    *,
    dry_run: bool = False,
    http_post=None,
    when: datetime | None = None,
) -> dict:
    """Send at most one due intro touch per waiting homeowner per ET day."""
    today = _et_date(when)
    results = []
    for homeowner in list_homeowners():
        if homeowner.get("opted_in_at"):
            continue
        if is_suppressed(homeowner):
            results.append(suppression_skip(homeowner))
            continue
        last_ts = last_intro_sent_at(int(homeowner["id"]))
        if last_ts:
            last_day = datetime.fromtimestamp(last_ts, ET).date()
            if last_day >= today:
                results.append(
                    {
                        "ok": True,
                        "skipped": True,
                        "reason": "already_sent_today",
                        "homeowner_id": homeowner["id"],
                    }
                )
                continue
        results.append(
            send_intro_touch(homeowner["id"], dry_run=dry_run, http_post=http_post)
        )
    sent = sum(1 for row in results if row.get("ok") and not row.get("skipped") and not dry_run)
    skipped = sum(1 for row in results if row.get("skipped"))
    failed = sum(1 for row in results if not row.get("ok"))
    return {
        "ok": failed == 0,
        "dry_run": dry_run,
        "sent": sent,
        "skipped": skipped,
        "failed": failed,
        "rentcast_calls": 0,
        "results": results,
    }
