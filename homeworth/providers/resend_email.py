"""Resend HTTP email sender. Tests inject ``http_post`` so no network is used."""
from __future__ import annotations

from typing import Any, Callable, Optional

import httpx

from ..config import from_email, homeowner_from_email, reply_to, resend_api_key

RESEND_URL = "https://api.resend.com/emails"
HttpPost = Callable[..., Any]


def send_email(
    *,
    to: str,
    subject: str,
    html: str,
    text: str | None = None,
    headers: dict[str, str] | None = None,
    http_post: HttpPost | None = None,
    api_key: str | None = None,
    timeout: float = 20.0,
    from_addr: str | None = None,
    homeowner_facing: bool = False,
) -> dict:
    key = (api_key if api_key is not None else resend_api_key()).strip()
    if not key:
        raise RuntimeError("RESEND_API_KEY is not configured")
    sender = (from_addr or "").strip()
    if not sender:
        sender = homeowner_from_email() if homeowner_facing else from_email()
    payload = {
        "from": sender,
        "to": [to],
        "subject": subject,
        "html": html,
        "reply_to": reply_to(),
    }
    if text:
        payload["text"] = text
    if headers:
        payload["headers"] = {str(key): str(value) for key, value in headers.items() if key and value}
    poster = http_post or httpx.post
    response = poster(
        RESEND_URL,
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=timeout,
    )
    response.raise_for_status()
    body = response.json() if hasattr(response, "json") else {}
    if not isinstance(body, dict):
        body = {"id": None}
    return {"ok": True, "id": body.get("id"), "to": to}
