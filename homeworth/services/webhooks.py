"""Resend bounce and complaint webhooks. Optional Svix signature checks."""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time
from typing import Any, Mapping

from ..config import resend_webhook_secret
from ..store import record_email_webhook
from .suppression import suppress_by_email

HANDLED_EVENTS = {"email.bounced": "bounce", "email.complained": "complaint"}
TIMESTAMP_TOLERANCE_SECONDS = 300


def _header(headers: Mapping[str, str], name: str) -> str:
    if hasattr(headers, "get"):
        value = headers.get(name) or headers.get(name.lower()) or headers.get(name.title())
        if value:
            return str(value)
    lowered = {str(key).lower(): str(value) for key, value in dict(headers).items()}
    return lowered.get(name.lower(), "")


def _svix_secret_bytes(secret: str) -> bytes:
    raw = (secret or "").strip()
    if raw.startswith("whsec_"):
        raw = raw[6:]
    try:
        return base64.b64decode(raw)
    except Exception:
        return raw.encode("utf-8")


def verify_svix_signature(payload: bytes, headers: Mapping[str, str], secret: str) -> bool:
    msg_id = _header(headers, "svix-id")
    timestamp = _header(headers, "svix-timestamp")
    signature = _header(headers, "svix-signature")
    if not (msg_id and timestamp and signature and secret):
        return False
    try:
        ts = int(timestamp)
    except (TypeError, ValueError):
        return False
    if abs(time.time() - ts) > TIMESTAMP_TOLERANCE_SECONDS:
        return False
    signed = f"{msg_id}.{timestamp}.".encode("utf-8") + payload
    expected = base64.b64encode(
        hmac.new(_svix_secret_bytes(secret), signed, hashlib.sha256).digest()
    ).decode("ascii")
    for part in signature.split():
        if "," not in part:
            continue
        version, value = part.split(",", 1)
        if version == "v1" and hmac.compare_digest(value, expected):
            return True
    return False


def _emails_from_payload(data: dict[str, Any]) -> list[str]:
    found: list[str] = []
    raw = data.get("to") or data.get("email") or data.get("recipient")
    values = raw if isinstance(raw, list) else [raw]
    for item in values:
        text = str(item or "").strip()
        if "<" in text and ">" in text:
            text = text[text.rfind("<") + 1 : text.rfind(">")].strip()
        if "@" in text:
            found.append(text.lower())
    return found


def parse_webhook_event(payload: bytes) -> dict[str, Any]:
    try:
        event = json.loads(payload.decode("utf-8") if isinstance(payload, (bytes, bytearray)) else payload)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("invalid_json") from exc
    if not isinstance(event, dict):
        raise ValueError("invalid_json")
    event_type = str(event.get("type") or "").strip()
    if not event_type:
        raise ValueError("missing_type")
    data = event.get("data")
    if data is None:
        data = {}
    if not isinstance(data, dict):
        raise ValueError("invalid_data")
    return {"type": event_type, "data": data, "created_at": event.get("created_at")}


def handle_resend_webhook(payload: bytes, headers: Mapping[str, str]) -> tuple[int, dict[str, Any]]:
    secret = resend_webhook_secret()
    if secret:
        if not verify_svix_signature(payload, headers, secret):
            return 401, {"ok": False, "error": "invalid_signature"}
    try:
        event = parse_webhook_event(payload)
    except ValueError as exc:
        return 400, {"ok": False, "error": str(exc)}

    event_type = event["type"]
    data = event["data"]
    emails = _emails_from_payload(data)
    provider_id = str(data.get("email_id") or data.get("id") or "") or None
    reason = HANDLED_EVENTS.get(event_type)
    suppressed: list[dict[str, Any]] = []
    if reason:
        if not emails:
            record_email_webhook(
                event_type=event_type,
                provider_id=provider_id,
                detail="missing_recipient",
            )
            return 400, {"ok": False, "error": "missing_recipient"}
        for email in emails:
            rows = suppress_by_email(email, reason)
            suppressed.extend(rows)
            record_email_webhook(
                event_type=event_type,
                email=email,
                provider_id=provider_id,
                detail=f"suppressed:{len(rows)}",
            )
    else:
        record_email_webhook(
            event_type=event_type,
            email=emails[0] if emails else None,
            provider_id=provider_id,
            detail="ignored",
        )
    return 200, {
        "ok": True,
        "type": event_type,
        "handled": bool(reason),
        "emails": emails,
        "suppressed": len(suppressed),
    }
