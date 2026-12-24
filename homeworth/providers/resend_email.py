"""Resend HTTP email sender. Tests inject ``http_post`` so no network is used."""
from __future__ import annotations

import html as html_lib
import re
from typing import Any, Callable

import httpx

from ..config import from_email, homeowner_from_email, mailbox_address, reply_to, resend_api_key

RESEND_URL = "https://api.resend.com/emails"
HttpPost = Callable[..., Any]
_TAG_RE = re.compile(r"(?is)<(script|style).*?>.*?</\1>")
_BLOCK_RE = re.compile(r"(?i)<br\s*/?>")
_CLOSE_BLOCK_RE = re.compile(r"(?i)</(p|div|h[1-6]|tr|li|table|section)>")
_ANY_TAG_RE = re.compile(r"(?s)<[^>]+>")
_SPACE_RE = re.compile(r"[ \t]+\n")
_BLANK_RE = re.compile(r"\n{3,}")


def html_to_text(html: str) -> str:
    """Readable plain-text fallback derived from an HTML body."""
    text = _TAG_RE.sub(" ", html or "")
    text = _BLOCK_RE.sub("\n", text)
    text = _CLOSE_BLOCK_RE.sub("\n", text)
    text = _ANY_TAG_RE.sub(" ", text)
    text = html_lib.unescape(text)
    text = _SPACE_RE.sub("\n", text)
    lines = [" ".join(line.split()) for line in text.splitlines()]
    cleaned = "\n".join(line for line in lines if line)
    return _BLANK_RE.sub("\n\n", cleaned).strip()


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
    plain = (text or "").strip() or html_to_text(html) or (subject or "").strip() or "HomeWorth"
    payload: dict[str, Any] = {
        "from": sender,
        "to": [to],
        "subject": subject,
        "html": html,
        "text": plain,
    }
    reply = reply_to(homeowner_facing=homeowner_facing)
    sender_mailbox = mailbox_address(sender).lower()
    reply_mailbox = mailbox_address(reply).lower()
    if reply and reply_mailbox and reply_mailbox != sender_mailbox:
        payload["reply_to"] = reply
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
