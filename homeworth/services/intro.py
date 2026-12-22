"""Five-touch introductory opt-in emails. Never send after the homeowner opts in."""
from __future__ import annotations

from typing import Any

from ..config import base_url
from ..pages import intro_email_inner
from ..providers.resend_email import send_email
from ..seed import full_name
from ..store import (
    get_homeowner_by_id,
    intro_touch_sent,
    last_intro_touch,
    record_intro_send,
)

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
    inner = intro_email_inner(homeowner, start_href(homeowner), touch)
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
            http_post=http_post,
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
