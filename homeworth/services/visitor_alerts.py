"""Real-visitor interaction emails for myhomeequitynow.com.

These fire only after a browser session reports a genuine interaction.
Crawlers, empty User-Agents, and plain page loads never send mail.
Seeded demo names are never used as the visitor identity.
"""
from __future__ import annotations

import re
import threading
from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo

from ..config import (
    lo_alert_email,
    lo_alerts_disabled,
    lo_alerts_sync,
    resend_api_key,
    visitor_alert_cooldown_minutes,
)
from ..pages import esc
from ..providers.resend_email import send_email
from ..seed import get_homeowner, is_demo_homeowner
from ..store import last_visitor_alert, record_visitor_alert

ET = ZoneInfo("America/New_York")
_ALERT_LOCK = threading.Lock()
SESSION_RE = re.compile(r"^[A-Za-z0-9._:-]{8,80}$")
TOKEN_RE = re.compile(r"^/d/([a-z0-9-]{8,64})(?:/)?$")

BOT_TOKEN_RE = re.compile(r"(?:^|[^a-z])(bot|crawler|spider)(?:[^a-z]|$)")
BOT_MARKERS = (
    "googlebot",
    "bingbot",
    "slurp",
    "bingpreview",
    "facebookexternalhit",
    "facebot",
    "ia_archiver",
    "linkedinbot",
    "embedly",
    "quora link preview",
    "pinterest",
    "redditbot",
    "applebot",
    "semrush",
    "ahrefs",
    "mj12bot",
    "dotbot",
    "petalbot",
    "bytespider",
    "gptbot",
    "chatgpt",
    "claudebot",
    "anthropic",
    "ccbot",
    "google-inspectiontool",
    "googleother",
    "apis-google",
    "mediapartners-google",
    "adsbot",
    "duckduckbot",
    "yandex",
    "baiduspider",
    "sogou",
    "exabot",
    "seznambot",
    "amazonbot",
    "diffbot",
    "youbot",
    "perplexity",
    "meta-externalagent",
    "headlesschrome",
    "phantomjs",
    "puppeteer",
    "playwright",
    "selenium",
    "python-requests",
    "python-urllib",
    "aiohttp",
    "httpx",
    "scrapy",
    "curl/",
    "wget/",
    "go-http-client",
    "java/",
    "okhttp",
    "apache-httpclient",
    "libwww",
    "node-fetch",
    "axios/",
    "undici",
    "postman",
    "insomnia",
    "testclient",
    "http.rb",
    "fasthttp",
)

NON_INTERACTIVE_ACTIONS = {
    "",
    "page_load",
    "page_view",
    "pageload",
    "view",
    "load",
    "ping",
    "heartbeat",
    "impression",
}

ACTION_LABELS = {
    "homepage_tab_buy": "Clicked Buy a home",
    "homepage_tab_equity": "Clicked Tap my equity",
    "entered_address": "Entered a property address",
    "ran_calculator": "Used the homepage calculator",
    "find_real_rate": "Clicked Find your real rate",
    "verify_buying_power": "Clicked Verify my buying power",
    "tap_equity": "Clicked Tap Into Home Equity",
    "verify_borrow": "Clicked Verify how much I can borrow",
    "start_address": "Started /start and entered an address",
    "start_upload": "Started /start and uploaded a statement",
    "start_continue": "Continued the /start flow",
    "book_call": "Clicked Book a call",
    "phone_click": "Clicked the phone number",
    "email_click": "Clicked the email address",
    "contact_cta": "Clicked a contact button",
    "dashboard_control": "Used a dashboard control",
    "seo_control": "Used a control on a guide, market, or neighborhood page",
    "hub_control": "Used a control on the demo hub",
    "unlock_contact": "Entered contact details to unlock more lookups",
    "request_call": "Requested a call",
    "submit_verification": "Submitted verification details",
}

DEMO_NAMES = ("Rachel Klein", "Daniel Okonkwo", "Priya Shah")


def is_bot_user_agent(user_agent: str | None) -> bool:
    ua = (user_agent or "").strip()
    if not ua:
        return True
    lowered = ua.lower()
    if lowered in {"-", "null", "undefined", "unknown", "none"}:
        return True
    if BOT_TOKEN_RE.search(lowered):
        return True
    return any(marker in lowered for marker in BOT_MARKERS)


def action_label(action: str) -> str:
    key = (action or "").strip()
    return ACTION_LABELS.get(key, key.replace("_", " ").strip() or "Interacted with the site")


def _clean(value: Any, limit: int = 180) -> str:
    text = " ".join(str(value or "").split())
    for name in DEMO_NAMES:
        text = text.replace(name, "").strip(" ·,")
    return text[:limit]


def _now_et() -> datetime:
    return datetime.now(ET)


def _format_et(when: datetime | None = None) -> str:
    stamp = when or _now_et()
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=ET)
    else:
        stamp = stamp.astimezone(ET)
    return stamp.strftime("%A, %B %-d, %Y · %-I:%M %p ET")


def _dashboard_token(path: str) -> str | None:
    match = TOKEN_RE.fullmatch((path or "").split("?", 1)[0])
    return match.group(1) if match else None


def display_path(path: str) -> str:
    raw = (path or "/").strip() or "/"
    token = _dashboard_token(raw)
    if not token:
        return raw[:180]
    homeowner = get_homeowner(token)
    if homeowner and is_demo_homeowner(homeowner):
        return "/d/demo-dashboard"
    if homeowner:
        return "/d/registered-homeowner"
    return "/d/"


def registered_homeowner_dashboard(path: str) -> bool:
    token = _dashboard_token(path)
    if not token:
        return False
    homeowner = get_homeowner(token)
    return bool(homeowner) and not is_demo_homeowner(homeowner)


def _input_lines(payload: dict[str, Any]) -> list[tuple[str, str]]:
    rows: list[tuple[str, str]] = []
    mapping = (
        ("address", "Property address"),
        ("price", "Price"),
        ("downPct", "Down payment %"),
        ("down_payment", "Down payment"),
        ("value", "Estimated value"),
        ("balance", "Mortgage balance"),
        ("equity", "Equity estimate"),
        ("income", "Income"),
        ("name", "Name"),
        ("email", "Email"),
        ("phone", "Phone"),
    )
    sources = [payload]
    for key in ("inputs", "contact"):
        nested = payload.get(key)
        if isinstance(nested, dict):
            sources.append(nested)
    seen: set[str] = set()
    for source in sources:
        for key, label in mapping:
            if key in seen:
                continue
            value = _clean(source.get(key), 160)
            if value:
                rows.append((label, value))
                seen.add(key)
    return rows


def visitor_subject(action: str, path: str) -> str:
    label = action_label(action)
    page = display_path(path)
    return f"HomeWorth visitor interaction: {label} · {page}"


def render_visitor_html(payload: dict[str, Any]) -> str:
    action = str(payload.get("action") or "")
    path = display_path(str(payload.get("path") or "/"))
    label = action_label(action)
    referrer = _clean(payload.get("referrer"), 240) or "Direct / unknown"
    when = _format_et()
    rows = [
        ("Page / path", path),
        ("Action", label),
        ("Referrer / source", referrer),
        ("Time", when),
    ]
    rows.extend(_input_lines(payload))
    items = "".join(
        f'<p style="margin:0 0 8px;font-size:15px;color:#2d3a50;"><b>{esc(title)}:</b> {esc(value)}</p>'
        for title, value in rows
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(visitor_subject(action, str(payload.get("path") or "/")))}</title>
</head>
<body style="margin:0;background:#f9f7f1;color:#212c33;font-family:Georgia,'Times New Roman',serif;">
  <table role="presentation" width="100%" style="width:100%;background:#f9f7f1;border-collapse:collapse;">
    <tr><td style="padding:24px 16px;">
      <table role="presentation" width="100%" style="max-width:560px;margin:0 auto;background:#ffffff;border:1px solid #e2ddd2;border-radius:18px;border-collapse:separate;">
        <tr><td style="background:#2d3a50;padding:18px 22px;border-radius:18px 18px 0 0;">
          <div style="font-family:Georgia,serif;font-size:26px;color:#f9f7f1;">HomeWorth</div>
          <div style="margin-top:4px;font-family:system-ui,sans-serif;font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:#d8b579;">Visitor interaction</div>
        </td></tr>
        <tr><td style="padding:22px 22px 8px;font-family:system-ui,-apple-system,sans-serif;">
          <h1 style="margin:0 0 14px;font-family:Georgia,serif;font-weight:400;font-size:26px;line-height:1.2;color:#2d3a50;">A visitor interacted with myhomeequitynow.com</h1>
          <p style="margin:0 0 16px;font-size:14px;color:#465660;">This is a real browser session, not a seeded demo profile.</p>
          {items}
        </td></tr>
        <tr><td style="padding:8px 22px 20px;font-family:system-ui,sans-serif;font-size:12px;color:#465660;">
          HomeWorth visitor notification. Demo sample names are never used for these alerts.
        </td></tr>
      </table>
    </td></tr>
  </table>
</body>
</html>"""


def visitor_text(payload: dict[str, Any]) -> str:
    action = str(payload.get("action") or "")
    path = display_path(str(payload.get("path") or "/"))
    lines = [
        "A visitor interacted with myhomeequitynow.com",
        "This is a real browser session, not a seeded demo profile.",
        f"Page / path: {path}",
        f"Action: {action_label(action)}",
        f"Referrer / source: {_clean(payload.get('referrer'), 240) or 'Direct / unknown'}",
        f"Time: {_format_et()}",
    ]
    for title, value in _input_lines(payload):
        lines.append(f"{title}: {value}")
    return "\n".join(lines)


def maybe_send_visitor_alert(
    payload: dict[str, Any],
    *,
    user_agent: str | None = None,
    http_post=None,
    force: bool = False,
) -> dict[str, Any]:
    try:
        if lo_alerts_disabled() and not force:
            return {"ok": True, "skipped": True, "reason": "disabled"}
        if str(payload.get("website") or payload.get("honeypot") or "").strip():
            return {"ok": True, "skipped": True, "reason": "honeypot"}
        if payload.get("interactive") not in (True, 1, "1", "true", "yes"):
            return {"ok": True, "skipped": True, "reason": "not_interactive"}
        action = str(payload.get("action") or "").strip()
        if action.lower() in NON_INTERACTIVE_ACTIONS:
            return {"ok": True, "skipped": True, "reason": "not_interactive"}
        session_id = str(payload.get("sessionId") or payload.get("session_id") or "").strip()
        if not SESSION_RE.fullmatch(session_id):
            return {"ok": True, "skipped": True, "reason": "missing_session"}
        if is_bot_user_agent(user_agent):
            return {"ok": True, "skipped": True, "reason": "bot"}
        path = str(payload.get("path") or "/").strip() or "/"
        if registered_homeowner_dashboard(path):
            return {"ok": True, "skipped": True, "reason": "registered_homeowner"}
        with _ALERT_LOCK:
            if not force:
                last = last_visitor_alert(session_id)
                cooldown = visitor_alert_cooldown_minutes() * 60
                if last and cooldown and (datetime.now().timestamp() - float(last["ts"])) < cooldown:
                    record_visitor_alert(
                        session_id=session_id,
                        path=display_path(path),
                        action=action,
                        status="skipped",
                        detail="cooldown",
                    )
                    return {"ok": True, "skipped": True, "reason": "cooldown", "action": action}
            recipient = lo_alert_email()
            subject = visitor_subject(action, path)
            html = render_visitor_html(payload)
            text = visitor_text(payload)
            for name in DEMO_NAMES:
                if name in subject or name in html or name in text:
                    subject = subject.replace(name, "visitor")
                    html = html.replace(name, "visitor")
                    text = text.replace(name, "visitor")
            if not resend_api_key() and http_post is None:
                record_visitor_alert(
                    session_id=session_id,
                    path=display_path(path),
                    action=action,
                    status="error",
                    detail="RESEND_API_KEY is not configured",
                )
                return {"ok": False, "error": "RESEND_API_KEY is not configured"}
            try:
                sent = send_email(
                    to=recipient,
                    subject=subject,
                    html=html,
                    text=text,
                    http_post=http_post,
                )
            except Exception as exc:
                record_visitor_alert(
                    session_id=session_id,
                    path=display_path(path),
                    action=action,
                    status="error",
                    detail=str(exc)[:240],
                )
                return {"ok": False, "error": str(exc), "action": action}
            record_visitor_alert(
                session_id=session_id,
                path=display_path(path),
                action=action,
                status="sent",
                provider_id=sent.get("id"),
            )
            return {
                "ok": True,
                "to": recipient,
                "subject": subject,
                "action": action,
                "session_id": session_id,
                "provider_id": sent.get("id"),
            }
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def schedule_visitor_alert(payload: dict[str, Any], *, user_agent: str | None = None) -> None:
    def _run() -> None:
        maybe_send_visitor_alert(payload, user_agent=user_agent)

    try:
        if lo_alerts_sync():
            _run()
            return
        thread = threading.Thread(target=_run, daemon=True, name="hw-visitor-alert")
        thread.start()
    except Exception:
        return
