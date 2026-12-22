"""Homeowner email suppression and List-Unsubscribe headers."""
from __future__ import annotations

from typing import Any

from ..config import base_url
from ..store import (
    clear_homeowner_suppression,
    get_homeowner_by_id,
    get_homeowner_record,
    suppress_homeowner_email,
)

UNSUBSCRIBE_REASONS = {"unsubscribed", "bounce", "complaint"}


def unsubscribe_url(homeowner: dict) -> str:
    token = str((homeowner or {}).get("token") or "").strip()
    return f"{base_url()}/unsubscribe/{token}"


def homeowner_mail_headers(homeowner: dict) -> dict[str, str]:
    url = unsubscribe_url(homeowner)
    return {
        "List-Unsubscribe": f"<{url}>",
        "List-Unsubscribe-Post": "List-Unsubscribe=One-Click",
    }


def is_suppressed(homeowner: dict | None) -> bool:
    return bool(homeowner and homeowner.get("email_suppressed"))


def suppression_skip(homeowner: dict) -> dict[str, Any]:
    return {
        "ok": True,
        "skipped": True,
        "reason": "suppressed",
        "suppressed_reason": homeowner.get("suppressed_reason") or "unsubscribed",
        "homeowner_id": homeowner.get("id"),
        "token": homeowner.get("token"),
        "email": homeowner.get("email"),
    }


def suppress_by_token(token: str, reason: str = "unsubscribed") -> dict[str, Any] | None:
    rows = suppress_homeowner_email(token=token, reason=reason)
    return rows[0] if rows else None


def suppress_by_email(email: str, reason: str) -> list[dict[str, Any]]:
    return suppress_homeowner_email(email=email, reason=reason)


def resubscribe(*, token: str | None = None, homeowner_id: int | None = None) -> dict[str, Any] | None:
    return clear_homeowner_suppression(token=token, homeowner_id=homeowner_id)


def lookup_homeowner(*, token: str | None = None, homeowner_id: int | None = None) -> dict[str, Any] | None:
    if homeowner_id:
        return get_homeowner_by_id(int(homeowner_id))
    if token:
        return get_homeowner_record(token)
    return None
