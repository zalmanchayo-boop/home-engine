"""Loan-officer instant alerts and daily/weekly recap emails.

Dashboard responses never wait on Resend. Recaps skip empty days and never
double-send the same period.
"""
from __future__ import annotations

import threading
from datetime import date, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from ..config import (
    base_url,
    instant_alert_cooldown_minutes,
    lo_alerts_disabled,
    lo_alerts_sync,
    resend_api_key,
)
from ..fmt import money
from ..pages import esc
from ..providers.resend_email import send_email
from ..seed import full_address, full_name, is_demo_homeowner
from ..store import (
    cache_snapshot,
    canonical_intent,
    default_loan_officer,
    get_homeowner_by_id,
    get_homeowner_record,
    get_loan_officer,
    last_instant_alert,
    list_engagement_between,
    list_homeowners_for_officer,
    list_loan_officers,
    recap_already_sent,
    record_lo_notification,
)
from .loan_officers import alert_recipient_for_officer, first_name, officer_for_homeowner

ET = ZoneInfo("America/New_York")
_ALERT_LOCK = threading.Lock()
BYPASS_COOLDOWN = {"ask_advisor", "expert_opinion_requested", "homeowner_message", "checkin_actionable"}
ALERT_ACTIONS = {
    "dashboard_open",
    "tune_value",
    "expert_opinion_requested",
    "ask_advisor",
    "refi_tap",
    "cashout_tap",
    "purchasing_tap",
    "homeowner_message",
    "checkin_actionable",
}
ACTION_RANK = {
    "homeowner_message": 70,
    "ask_advisor": 60,
    "checkin_actionable": 55,
    "expert_opinion_requested": 50,
    "cashout_tap": 40,
    "refi_tap": 35,
    "purchasing_tap": 30,
    "tune_value": 20,
    "dashboard_open": 10,
}
ACTION_LABELS = {
    "dashboard_open": "Checked value",
    "tune_value": "Tuned value",
    "expert_opinion_requested": "Asked for an expert opinion",
    "ask_advisor": "Asked their loan officer",
    "refi_tap": "Tapped Refi",
    "cashout_tap": "Tapped Cash-Out",
    "purchasing_tap": "Looked at buying",
    "homeowner_message": "Sent a note",
    "checkin_actionable": "Shared what is on their mind",
}
HEADLINES = {
    "dashboard_open": "{name} is looking at the value of their home right now.",
    "tune_value": "{name} just tuned their home value.",
    "expert_opinion_requested": "{name} asked for an expert opinion on their home value.",
    "ask_advisor": "{name} asked to talk with you.",
    "refi_tap": "{name} is looking at refinancing.",
    "cashout_tap": "{name} tapped Cash-Out on their home report.",
    "purchasing_tap": "{name} is looking at buying another home.",
    "homeowner_message": "{name} sent you a note from their home report.",
    "checkin_actionable": "{name} shared what is on their mind.",
}
SUBJECTS = {
    "dashboard_open": "{name} is looking at their home value",
    "tune_value": "{name} tuned their home value",
    "expert_opinion_requested": "{name} asked for an expert opinion on their home value",
    "ask_advisor": "{name} asked to talk with you",
    "refi_tap": "{name} tapped Refi on their home report",
    "cashout_tap": "{name} tapped Cash-Out on their home report",
    "purchasing_tap": "{name} looked at buying another home",
    "homeowner_message": "{name} sent a HomeWorth note",
    "checkin_actionable": "{name} checked in on their home report",
}
CHECKIN_ALERT_LABELS = {
    "lower_payment": "Lower my payment",
    "tap_equity": "Tap equity / HELOC",
    "thinking_moving": "Thinking of moving",
    "buy_another": "Buy another property",
}


def alert_action(event_type: str, intent: str | None = None) -> str | None:
    if event_type in {"dashboard_open", "email_preview_click"}:
        return "dashboard_open"
    if event_type == "homeowner_message":
        return "homeowner_message"
    if event_type == "checkin" and intent and intent != "checking_in":
        return "checkin_actionable"
    mapped = canonical_intent(event_type, intent)
    if mapped in ALERT_ACTIONS:
        return mapped
    if event_type == "tile_tap":
        return "purchasing_tap"
    if event_type == "refi_tap":
        return "refi_tap"
    return None


def _now_et() -> datetime:
    return datetime.now(ET)


def parse_day(value: str | None) -> date:
    if not value:
        return _now_et().date()
    return date.fromisoformat(value)


def day_bounds(day: date) -> tuple[float, float]:
    start = datetime(day.year, day.month, day.day, tzinfo=ET)
    end = start + timedelta(days=1)
    return start.timestamp(), end.timestamp()


def iso_week_key(day: date) -> str:
    year, week, _weekday = day.isocalendar()
    return f"{year:04d}-W{week:02d}"


def week_bounds(week_ending: date | None = None) -> tuple[date, date, str]:
    day = week_ending or _now_et().date()
    start = day - timedelta(days=day.weekday())
    end = start + timedelta(days=6)
    return start, end, iso_week_key(day)


def week_range_ts(start: date, end: date) -> tuple[float, float]:
    start_ts, _ = day_bounds(start)
    _, end_ts = day_bounds(end)
    return start_ts, end_ts


def _cached_estimate(homeowner: dict, *, allow_sample: bool = False) -> str:
    snapshot = cache_snapshot([homeowner["property_key"]])
    row = snapshot.get(homeowner["property_key"]) or {}
    if row.get("cached") and row.get("value") is not None:
        return money(row["value"])
    if allow_sample:
        try:
            from providers.demo import DemoProvider

            sample = DemoProvider().estimate_value(
                property_key=homeowner["property_key"],
                address=homeowner.get("address"),
            )
            if sample is not None:
                return money(sample.value)
        except Exception:
            pass
    return "Not pulled yet"


def _admin_profile_url(homeowner: dict) -> str:
    return f"{base_url()}/admin/homeworth?homeowner_id={homeowner['id']}"


def _mail_shell(title: str, inner: str) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
</head>
<body style="margin:0;background:#f9f7f1;color:#212c33;font-family:Georgia,'Times New Roman',serif;">
  <table role="presentation" width="100%" style="width:100%;background:#f9f7f1;border-collapse:collapse;">
    <tr><td style="padding:24px 16px;">
      <table role="presentation" width="100%" style="max-width:560px;margin:0 auto;background:#ffffff;border:1px solid #e2ddd2;border-radius:18px;border-collapse:separate;">
        <tr><td style="background:#2d3a50;padding:18px 22px;border-radius:18px 18px 0 0;">
          <div style="font-family:Georgia,serif;font-size:26px;color:#f9f7f1;">HomeWorth</div>
          <div style="margin-top:4px;font-family:system-ui,sans-serif;font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:#d8b579;">Loan officer update</div>
        </td></tr>
        <tr><td style="padding:22px 22px 8px;font-family:system-ui,-apple-system,sans-serif;">
          {inner}
        </td></tr>
        <tr><td style="padding:8px 22px 20px;font-family:system-ui,sans-serif;font-size:12px;color:#465660;">
          HomeWorth activity for your assigned clients.
        </td></tr>
      </table>
    </td></tr>
  </table>
</body>
</html>"""


def _dashboard_url(homeowner: dict) -> str:
    token = homeowner.get("token") or ""
    return f"{base_url()}/d/{token}" if token else base_url()


def render_instant_html(
    *,
    officer: dict,
    homeowner: dict,
    action: str,
    estimate: str | None = None,
    extra: dict | None = None,
) -> str:
    extra = extra or {}
    name = full_name(homeowner)
    headline = HEADLINES.get(action, HEADLINES["dashboard_open"]).format(name=name)
    tapped = ACTION_LABELS.get(action, "Checked value")
    if action == "checkin_actionable":
        tapped = CHECKIN_ALERT_LABELS.get(str(extra.get("intent") or ""), tapped)
    phone = homeowner.get("phone") or ""
    contact = homeowner.get("email") or ""
    if phone:
        contact = f"{contact} · {phone}" if contact else phone
    estimate = estimate if estimate is not None else _cached_estimate(homeowner)
    topic = str(extra.get("topic") or "").strip()
    note = str(extra.get("note") or "").strip()
    dashboard_url = str(extra.get("dashboard_url") or _dashboard_url(homeowner))
    extra_html = ""
    if topic:
        extra_html += f'<p style="margin:0 0 4px;font-size:14px;color:#465660;">Topic: <b style="color:#2d3a50;">{esc(topic)}</b></p>'
    if note:
        extra_html += (
            f'<p style="margin:12px 0 4px;font-size:13px;letter-spacing:.12em;text-transform:uppercase;color:#9f8451;font-weight:700;">Their note</p>'
            f'<p style="margin:0 0 12px;font-size:16px;color:#2d3a50;">{esc(note)}</p>'
        )
    extra_html += f'<p style="margin:0 0 18px;font-size:14px;color:#465660;"><a href="{esc(dashboard_url)}" style="color:#055AC0;">{esc(dashboard_url)}</a></p>'
    inner = f"""
          <p style="margin:0 0 10px;font-size:15px;color:#465660;">Hey {esc(first_name(officer.get("name") or ""))} —</p>
          <h1 style="margin:0 0 14px;font-family:Georgia,serif;font-weight:400;font-size:28px;line-height:1.15;color:#2d3a50;">{esc(headline)}</h1>
          <p style="margin:0 0 6px;font-size:16px;color:#2d3a50;"><b>{esc(name)}</b></p>
          <p style="margin:0 0 4px;font-size:14px;color:#465660;">{esc(full_address(homeowner))}</p>
          <p style="margin:0 0 4px;font-size:14px;color:#465660;">Estimate: <b style="color:#2d3a50;">{esc(estimate)}</b></p>
          <p style="margin:0 0 4px;font-size:14px;color:#465660;">Tapped: <b style="color:#2d3a50;">{esc(tapped)}</b></p>
          <p style="margin:0 0 4px;font-size:14px;color:#465660;">{esc(contact)}</p>
          {extra_html}
          <a href="{esc(_admin_profile_url(homeowner))}" style="display:inline-block;background:#055AC0;color:#f9f7f1;text-decoration:none;font-weight:700;font-size:15px;padding:12px 18px;border-radius:999px;">Open profile</a>
    """
    return _mail_shell(SUBJECTS.get(action, SUBJECTS["dashboard_open"]).format(name=name), inner)


def instant_subject(homeowner: dict, action: str) -> str:
    return SUBJECTS.get(action, SUBJECTS["dashboard_open"]).format(name=full_name(homeowner))


def instant_text(officer: dict, homeowner: dict, action: str, extra: dict | None = None) -> str:
    extra = extra or {}
    name = full_name(homeowner)
    headline = HEADLINES.get(action, HEADLINES["dashboard_open"]).format(name=name)
    tapped = ACTION_LABELS.get(action, "Checked value")
    if action == "checkin_actionable":
        tapped = CHECKIN_ALERT_LABELS.get(str(extra.get("intent") or ""), tapped)
    lines = [
        f"Hey {first_name(officer.get('name') or '')} — {headline}",
        full_address(homeowner),
        f"Estimate: {_cached_estimate(homeowner)}",
        f"Tapped: {tapped}",
        f"{homeowner.get('email') or ''}",
    ]
    if extra.get("topic"):
        lines.append(f"Topic: {extra['topic']}")
    if extra.get("note"):
        lines.append(f"Note: {extra['note']}")
    lines.append(str(extra.get("dashboard_url") or _dashboard_url(homeowner)))
    lines.append(_admin_profile_url(homeowner))
    return "\n".join(lines)


def _activity_rows(loan_officer_id: int, start_ts: float, end_ts: float) -> list[dict[str, Any]]:
    homeowners = {row["token"]: row for row in list_homeowners_for_officer(loan_officer_id)}
    grouped: dict[str, dict[str, Any]] = {}
    for event in list_engagement_between(start_ts, end_ts):
        homeowner = homeowners.get(event["token"])
        if homeowner is None or is_demo_homeowner(homeowner):
            continue
        action = alert_action(event["event_type"], event.get("intent"))
        bucket = grouped.setdefault(
            homeowner["token"],
            {
                "homeowner": homeowner,
                "clicks": 0,
                "actions": [],
                "top_action": "dashboard_open",
                "top_rank": 0,
            },
        )
        bucket["clicks"] += 1
        if action and action not in bucket["actions"]:
            bucket["actions"].append(action)
        rank = ACTION_RANK.get(action or "", 0)
        if rank > bucket["top_rank"]:
            bucket["top_rank"] = rank
            bucket["top_action"] = action or bucket["top_action"]
    rows = list(grouped.values())
    rows.sort(key=lambda row: (-row["clicks"], full_name(row["homeowner"])))
    return rows


def _plain_actions(actions: list[str]) -> str:
    labels = [ACTION_LABELS[action] for action in actions if action in ACTION_LABELS]
    return ", ".join(labels) if labels else "Checked value"


def render_daily_html(*, officer: dict, day: date, rows: list[dict[str, Any]]) -> str:
    count = len(rows)
    noun = "client" if count == 1 else "clients"
    items = []
    for row in rows:
        homeowner = row["homeowner"]
        items.append(
            f"""<tr>
              <td style="padding:12px 0;border-bottom:1px solid #e2ddd2;">
                <div style="font-size:16px;color:#2d3a50;"><b>{esc(full_name(homeowner))}</b></div>
                <div style="font-size:13px;color:#465660;">{esc(full_address(homeowner))}</div>
                <div style="margin-top:4px;font-size:13px;color:#465660;">{esc(row["clicks"])} clicks · {esc(_plain_actions(row["actions"]))}</div>
              </td>
            </tr>"""
        )
    inner = f"""
          <p style="margin:0 0 8px;font-size:13px;letter-spacing:.12em;text-transform:uppercase;color:#9f8451;font-weight:700;">{esc(day.strftime("%A, %B %-d"))}</p>
          <h1 style="margin:0 0 16px;font-family:Georgia,serif;font-weight:400;font-size:28px;line-height:1.15;color:#2d3a50;">{count} {noun} checked in today</h1>
          <table role="presentation" width="100%" style="width:100%;border-collapse:collapse;">{''.join(items)}</table>
    """
    return _mail_shell(f"HomeWorth daily recap: {count} {noun} checked in today", inner)


def render_weekly_html(*, officer: dict, start: date, end: date, rows: list[dict[str, Any]]) -> str:
    count = len(rows)
    clicks = sum(row["clicks"] for row in rows)
    noun = "client" if count == 1 else "clients"
    items = []
    for row in rows:
        homeowner = row["homeowner"]
        top = ACTION_LABELS.get(row["top_action"], "Checked value")
        items.append(
            f"""<tr>
              <td style="padding:12px 0;border-bottom:1px solid #e2ddd2;">
                <div style="font-size:16px;color:#2d3a50;"><b>{esc(full_name(homeowner))}</b></div>
                <div style="font-size:13px;color:#465660;">{esc(full_address(homeowner))}</div>
                <div style="margin-top:4px;font-size:13px;color:#465660;">{esc(row["clicks"])} clicks · Top interest: {esc(top)}</div>
              </td>
            </tr>"""
        )
    inner = f"""
          <p style="margin:0 0 8px;font-size:13px;letter-spacing:.12em;text-transform:uppercase;color:#9f8451;font-weight:700;">{esc(start.strftime("%b %-d"))} – {esc(end.strftime("%b %-d"))}</p>
          <h1 style="margin:0 0 10px;font-family:Georgia,serif;font-weight:400;font-size:28px;line-height:1.15;color:#2d3a50;"><b>{count} {noun}</b> checked their home value this week — <b>{clicks} total clicks</b></h1>
          <p style="margin:0 0 16px;font-size:14px;color:#465660;">Use this as your call list, most active first.</p>
          <table role="presentation" width="100%" style="width:100%;border-collapse:collapse;">{''.join(items)}</table>
    """
    return _mail_shell(f"HomeWorth weekly recap: {count} {noun} looked this week", inner)


def _send_or_preview(
    *,
    officer: dict,
    subject: str,
    html: str,
    text: str,
    dry_run: bool,
    http_post=None,
) -> dict[str, Any]:
    recipient = alert_recipient_for_officer(officer)
    preview = {
        "ok": True,
        "dry_run": dry_run,
        "to": recipient,
        "subject": subject,
        "html": html,
        "text": text,
    }
    if dry_run:
        return preview
    if not resend_api_key() and http_post is None:
        preview["ok"] = False
        preview["error"] = "RESEND_API_KEY is not configured"
        return preview
    sent = send_email(to=recipient, subject=subject, html=html, text=text, http_post=http_post)
    preview["provider_id"] = sent.get("id")
    return preview


def maybe_send_instant_alert(
    homeowner: dict,
    event_type: str,
    intent: str | None = None,
    *,
    http_post=None,
    force: bool = False,
    extra: dict | None = None,
) -> dict[str, Any]:
    try:
        if lo_alerts_disabled() and not force:
            return {"ok": True, "skipped": True, "reason": "disabled"}
        action = alert_action(event_type, intent)
        if not action:
            return {"ok": True, "skipped": True, "reason": "not_alert_action"}
        record = homeowner
        if homeowner.get("id"):
            record = get_homeowner_by_id(int(homeowner["id"])) or homeowner
        elif homeowner.get("token"):
            record = get_homeowner_record(homeowner["token"]) or homeowner
        if not record.get("id"):
            return {"ok": True, "skipped": True, "reason": "unknown_homeowner"}
        if is_demo_homeowner(record) or is_demo_homeowner(homeowner):
            return {"ok": True, "skipped": True, "reason": "demo_profile"}
        officer = officer_for_homeowner(record)
        if not officer.get("id"):
            return {"ok": True, "skipped": True, "reason": "no_loan_officer"}
        if not officer.get("instant_alerts_enabled") and not force:
            return {"ok": True, "skipped": True, "reason": "alerts_disabled"}
        with _ALERT_LOCK:
            if action not in BYPASS_COOLDOWN and not force:
                last = last_instant_alert(int(officer["id"]), int(record["id"]))
                cooldown = instant_alert_cooldown_minutes() * 60
                if last and cooldown and (datetime.now().timestamp() - float(last["ts"])) < cooldown:
                    record_lo_notification(
                        loan_officer_id=int(officer["id"]),
                        homeowner_id=int(record["id"]),
                        kind="instant",
                        action=action,
                        status="skipped",
                        detail="cooldown",
                    )
                    return {"ok": True, "skipped": True, "reason": "cooldown", "action": action}
            stored = get_loan_officer(int(officer["id"])) or officer
            payload = dict(extra or {})
            if action == "checkin_actionable" and intent:
                payload.setdefault("intent", intent)
            if action == "homeowner_message" and intent and not payload.get("topic"):
                payload["topic"] = intent
            payload.setdefault("dashboard_url", _dashboard_url(record))
            subject = instant_subject(record, action)
            html = render_instant_html(officer=stored, homeowner=record, action=action, extra=payload)
            text = instant_text(stored, record, action, extra=payload)
            try:
                sent = _send_or_preview(
                    officer=stored,
                    subject=subject,
                    html=html,
                    text=text,
                    dry_run=False,
                    http_post=http_post,
                )
            except Exception as exc:
                record_lo_notification(
                    loan_officer_id=int(officer["id"]),
                    homeowner_id=int(record["id"]),
                    kind="instant",
                    action=action,
                    status="error",
                    detail=str(exc)[:240],
                )
                return {"ok": False, "error": str(exc), "action": action}
            if not sent.get("ok"):
                record_lo_notification(
                    loan_officer_id=int(officer["id"]),
                    homeowner_id=int(record["id"]),
                    kind="instant",
                    action=action,
                    status="error",
                    detail=str(sent.get("error") or "send_failed")[:240],
                )
                return sent
            record_lo_notification(
                loan_officer_id=int(officer["id"]),
                homeowner_id=int(record["id"]),
                kind="instant",
                action=action,
                status="sent",
                provider_id=sent.get("provider_id"),
            )
            sent["action"] = action
            sent["homeowner_id"] = record["id"]
            sent["loan_officer_id"] = officer["id"]
            return sent
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def schedule_instant_alert(
    homeowner: dict,
    event_type: str,
    intent: str | None = None,
    extra: dict | None = None,
) -> None:
    if is_demo_homeowner(homeowner):
        return

    def _run() -> None:
        maybe_send_instant_alert(homeowner, event_type, intent, extra=extra)

    try:
        if lo_alerts_sync():
            _run()
            return
        thread = threading.Thread(target=_run, daemon=True, name="hw-lo-alert")
        thread.start()
    except Exception:
        return


def _preview_homeowner() -> dict[str, Any]:
    from ..seed import by_scenario
    from ..store import get_homeowner_record as _record

    sample = by_scenario("high_equity_low_rate")
    return _record(sample["token"]) or sample


def preview_email(kind: str) -> dict[str, Any]:
    from ..config import lo_alert_email

    officer = default_loan_officer() or {
        "id": 1,
        "name": "Zalman Chayo",
        "email": lo_alert_email(),
    }
    homeowner = _preview_homeowner()
    if kind == "instant":
        html = render_instant_html(
            officer=officer,
            homeowner=homeowner,
            action="dashboard_open",
            estimate=_cached_estimate(homeowner, allow_sample=True),
        )
        return {
            "kind": "instant",
            "subject": instant_subject(homeowner, "dashboard_open"),
            "html": html,
        }
    today = _now_et().date()
    if kind == "daily":
        start_ts, end_ts = day_bounds(today)
        rows = _activity_rows(int(officer["id"]), start_ts, end_ts) if officer.get("id") else []
        if not rows:
            rows = [
                {
                    "homeowner": homeowner,
                    "clicks": 4,
                    "actions": ["dashboard_open", "tune_value", "cashout_tap"],
                    "top_action": "cashout_tap",
                }
            ]
            other = get_homeowner_record("daniel-hancock-91c2")
            if other:
                rows.append(
                    {
                        "homeowner": other,
                        "clicks": 2,
                        "actions": ["dashboard_open", "refi_tap"],
                        "top_action": "refi_tap",
                    }
                )
        html = render_daily_html(officer=officer, day=today, rows=rows)
        noun = "client" if len(rows) == 1 else "clients"
        return {
            "kind": "daily",
            "subject": f"HomeWorth daily recap: {len(rows)} {noun} checked in today",
            "html": html,
        }
    if kind == "weekly":
        start, end, _week = week_bounds(today)
        start_ts, end_ts = week_range_ts(start, end)
        rows = _activity_rows(int(officer["id"]), start_ts, end_ts) if officer.get("id") else []
        if not rows:
            rows = [
                {
                    "homeowner": homeowner,
                    "clicks": 7,
                    "actions": ["dashboard_open", "tune_value", "cashout_tap"],
                    "top_action": "cashout_tap",
                }
            ]
            other = get_homeowner_record("priya-79th-44e7")
            if other:
                rows.append(
                    {
                        "homeowner": other,
                        "clicks": 3,
                        "actions": ["dashboard_open", "refi_tap"],
                        "top_action": "refi_tap",
                    }
                )
        html = render_weekly_html(officer=officer, start=start, end=end, rows=rows)
        noun = "client" if len(rows) == 1 else "clients"
        return {
            "kind": "weekly",
            "subject": f"HomeWorth weekly recap: {len(rows)} {noun} looked this week",
            "html": html,
        }
    raise ValueError("kind must be instant, daily, or weekly")


def send_daily_recaps(
    *,
    dry_run: bool = False,
    day: str | date | None = None,
    loan_officer_id: int | None = None,
    http_post=None,
) -> dict[str, Any]:
    target = day if isinstance(day, date) else parse_day(day)
    start_ts, end_ts = day_bounds(target)
    period_key = target.isoformat()
    officers = list_loan_officers()
    if loan_officer_id:
        officers = [row for row in officers if int(row["id"]) == int(loan_officer_id)]
    results = []
    for officer in officers:
        if not officer.get("daily_recap_enabled"):
            results.append({"ok": True, "skipped": True, "reason": "disabled", "loan_officer_id": officer["id"]})
            continue
        if not dry_run and recap_already_sent(officer["id"], "daily", period_key):
            results.append({"ok": True, "skipped": True, "reason": "already_sent", "loan_officer_id": officer["id"]})
            continue
        rows = _activity_rows(officer["id"], start_ts, end_ts)
        if not rows:
            results.append({"ok": True, "skipped": True, "reason": "no_activity", "loan_officer_id": officer["id"]})
            continue
        noun = "client" if len(rows) == 1 else "clients"
        subject = f"HomeWorth daily recap: {len(rows)} {noun} checked in today"
        html = render_daily_html(officer=officer, day=target, rows=rows)
        text_lines = [subject, ""]
        for row in rows:
            homeowner = row["homeowner"]
            text_lines.append(
                f"{full_name(homeowner)} · {full_address(homeowner)} · {row['clicks']} clicks · {_plain_actions(row['actions'])}"
            )
        try:
            sent = _send_or_preview(
                officer=officer,
                subject=subject,
                html=html,
                text="\n".join(text_lines),
                dry_run=dry_run,
                http_post=http_post,
            )
        except Exception as exc:
            record_lo_notification(
                loan_officer_id=officer["id"],
                homeowner_id=None,
                kind="daily",
                period_key=period_key,
                status="error",
                dry_run=dry_run,
                detail=str(exc)[:240],
            )
            results.append({"ok": False, "error": str(exc), "loan_officer_id": officer["id"]})
            continue
        record_lo_notification(
            loan_officer_id=officer["id"],
            homeowner_id=None,
            kind="daily",
            period_key=period_key,
            status="preview" if dry_run else ("sent" if sent.get("ok") else "error"),
            dry_run=dry_run,
            provider_id=sent.get("provider_id"),
            detail=None if sent.get("ok") else sent.get("error"),
        )
        sent.update(
            {
                "loan_officer_id": officer["id"],
                "date": period_key,
                "clients": len(rows),
                "rows": [
                    {
                        "name": full_name(row["homeowner"]),
                        "clicks": row["clicks"],
                        "actions": _plain_actions(row["actions"]),
                    }
                    for row in rows
                ],
            }
        )
        results.append(sent)
    sent_count = sum(1 for row in results if row.get("ok") and not row.get("skipped") and not dry_run)
    skipped = sum(1 for row in results if row.get("skipped"))
    failed = sum(1 for row in results if not row.get("ok"))
    return {
        "ok": failed == 0,
        "dry_run": dry_run,
        "date": period_key,
        "sent": sent_count,
        "skipped": skipped,
        "failed": failed,
        "results": results,
    }


def send_weekly_recaps(
    *,
    dry_run: bool = False,
    week_ending: str | date | None = None,
    loan_officer_id: int | None = None,
    http_post=None,
) -> dict[str, Any]:
    ending = week_ending if isinstance(week_ending, date) else (parse_day(week_ending) if week_ending else None)
    start, end, period_key = week_bounds(ending)
    start_ts, end_ts = week_range_ts(start, end)
    officers = list_loan_officers()
    if loan_officer_id:
        officers = [row for row in officers if int(row["id"]) == int(loan_officer_id)]
    results = []
    for officer in officers:
        if not officer.get("weekly_recap_enabled"):
            results.append({"ok": True, "skipped": True, "reason": "disabled", "loan_officer_id": officer["id"]})
            continue
        if not dry_run and recap_already_sent(officer["id"], "weekly", period_key):
            results.append({"ok": True, "skipped": True, "reason": "already_sent", "loan_officer_id": officer["id"]})
            continue
        rows = _activity_rows(officer["id"], start_ts, end_ts)
        if not rows:
            results.append({"ok": True, "skipped": True, "reason": "no_activity", "loan_officer_id": officer["id"]})
            continue
        noun = "client" if len(rows) == 1 else "clients"
        clicks = sum(row["clicks"] for row in rows)
        subject = f"HomeWorth weekly recap: {len(rows)} {noun} looked this week"
        html = render_weekly_html(officer=officer, start=start, end=end, rows=rows)
        text_lines = [subject, f"{len(rows)} clients · {clicks} total clicks", ""]
        for row in rows:
            homeowner = row["homeowner"]
            top = ACTION_LABELS.get(row["top_action"], "Checked value")
            text_lines.append(f"{full_name(homeowner)} · {row['clicks']} clicks · {top}")
        try:
            sent = _send_or_preview(
                officer=officer,
                subject=subject,
                html=html,
                text="\n".join(text_lines),
                dry_run=dry_run,
                http_post=http_post,
            )
        except Exception as exc:
            record_lo_notification(
                loan_officer_id=officer["id"],
                homeowner_id=None,
                kind="weekly",
                period_key=period_key,
                status="error",
                dry_run=dry_run,
                detail=str(exc)[:240],
            )
            results.append({"ok": False, "error": str(exc), "loan_officer_id": officer["id"]})
            continue
        record_lo_notification(
            loan_officer_id=officer["id"],
            homeowner_id=None,
            kind="weekly",
            period_key=period_key,
            status="preview" if dry_run else ("sent" if sent.get("ok") else "error"),
            dry_run=dry_run,
            provider_id=sent.get("provider_id"),
            detail=None if sent.get("ok") else sent.get("error"),
        )
        sent.update(
            {
                "loan_officer_id": officer["id"],
                "week": period_key,
                "clients": len(rows),
                "clicks": clicks,
                "rows": [
                    {
                        "name": full_name(row["homeowner"]),
                        "clicks": row["clicks"],
                        "top_interest": ACTION_LABELS.get(row["top_action"], "Checked value"),
                    }
                    for row in rows
                ],
            }
        )
        results.append(sent)
    sent_count = sum(1 for row in results if row.get("ok") and not row.get("skipped") and not dry_run)
    skipped = sum(1 for row in results if row.get("skipped"))
    failed = sum(1 for row in results if not row.get("ok"))
    return {
        "ok": failed == 0,
        "dry_run": dry_run,
        "week": period_key,
        "week_start": start.isoformat(),
        "week_ending": end.isoformat(),
        "sent": sent_count,
        "skipped": skipped,
        "failed": failed,
        "results": results,
    }
