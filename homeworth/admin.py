"""HomeWorth admin panel and Bigin JSON API."""
from __future__ import annotations

import hmac
from datetime import datetime
from typing import Any, Optional

from fastapi import APIRouter, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse

from .config import admin_token, auto_scheduler_enabled, base_url, dev_admin, rentcast_configured, rentcast_monthly_budget
from .fmt import money
from .pages import document, esc
from .seed import full_address, full_name
from .services.cron import cron_status, run_job
from .services.digest import send_due_digests, send_monthly_digest
from .services.market_pulse import send_due_market_pulses, send_market_pulse
from .services.homeowners import import_homeowners_csv, upsert_homeowner
from .services.intro import preview_intro, send_intro_touch
from .services.lo_alerts import preview_email, send_daily_recaps, send_weekly_recaps
from .services.loan_officers import officer_for_homeowner, upsert_loan_officer
from .services.optin import upsert_prospect
from .services.suppression import resubscribe
from .services.webhooks import handle_resend_webhook
from .services.dashboard import CHECKIN_INTENTS, upgrade_labels
from .store import (
    api_usage_summary,
    cache_snapshot,
    engagement_score,
    get_homeowner_record,
    get_pmi_pref,
    get_referral,
    get_value_tune,
    last_digest_send,
    last_intro_touch,
    latest_checkin,
    latest_homeowner_message,
    list_export_events,
    list_homeowners,
    list_loan_officers,
    mark_events_synced,
    month_key,
)

router = APIRouter()
COOKIE = "hw_admin"


def _setup_payload() -> dict[str, Any]:
    return {
        "error": "admin_token_unset",
        "message": "Set HOMEWORTH_ADMIN_TOKEN to enable HomeWorth admin, or HOMEWORTH_DEV_ADMIN=1 for local development.",
    }


def _provided_token(request: Request) -> str:
    header = request.headers.get("authorization") or ""
    if header.lower().startswith("bearer "):
        return header[7:].strip()
    alt = (request.headers.get("x-admin-token") or "").strip()
    if alt:
        return alt
    query = (request.query_params.get("token") or request.query_params.get("admin_token") or "").strip()
    if query:
        return query
    return (request.cookies.get(COOKIE) or "").strip()


def admin_allowed(request: Request) -> tuple[bool, Optional[JSONResponse]]:
    expected = admin_token()
    if not expected:
        if dev_admin():
            return True, None
        return False, JSONResponse(_setup_payload(), status_code=401)
    provided = _provided_token(request)
    if provided and hmac.compare_digest(provided, expected):
        return True, None
    return False, JSONResponse({"error": "unauthorized", "message": "Admin token required."}, status_code=401)


def _html_gate(request: Request):
    ok, denied = admin_allowed(request)
    if ok:
        return None
    expected = admin_token()
    if not expected:
        body = f"""<main class="wrap narrow">
  <p class="eyebrow">HomeWorth Admin</p>
  <h1>Admin is locked</h1>
  <p class="lede">{esc(_setup_payload()["message"])}</p>
</main>"""
        return HTMLResponse(document("HomeWorth Admin", body), status_code=401)
    body = f"""<main class="wrap narrow">
  <p class="eyebrow">HomeWorth Admin</p>
  <h1>Sign in</h1>
  <p class="lede">Enter the HomeWorth admin token to manage homeowners and monthly sends.</p>
  <form class="admin-form" method="post" action="/admin/homeworth/login">
    <label>Admin token <input type="password" name="token" required></label>
    <button class="btn" type="submit">Open admin</button>
  </form>
</main>"""
    return HTMLResponse(document("HomeWorth Admin", body), status_code=401)


def _parse_since(value: str | None) -> float | None:
    if not value:
        return None
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        return datetime.fromisoformat(text).timestamp()
    except ValueError:
        try:
            return float(text)
        except ValueError:
            return None


def _admin_rows() -> list[dict[str, Any]]:
    homeowners = list_homeowners()
    snapshot = cache_snapshot([row["property_key"] for row in homeowners])
    ym = month_key()
    rows = []
    for homeowner in homeowners:
        cache = snapshot.get(homeowner["property_key"]) or {}
        sent = last_digest_send(homeowner["token"])
        score = engagement_score(homeowner["token"])
        rows.append(
            {
                "homeowner": homeowner,
                "cached": bool(cache.get("cached")),
                "value": cache.get("value"),
                "source": cache.get("source"),
                "last_sent": sent["ts"] if sent else None,
                "last_sent_month": sent["year_month"] if sent else None,
                "score": score,
                "dashboard": f"/d/{homeowner['token']}",
                "email_preview": f"/digest-demo/email/{homeowner['token']}",
                "month": ym,
            }
        )
    return rows


def _lo_options(selected_id=None) -> str:
    options = []
    for officer in list_loan_officers():
        selected = " selected" if selected_id and int(selected_id) == int(officer["id"]) else ""
        options.append(
            f'<option value="{esc(officer["id"])}"{selected}>{esc(officer["name"])} · {esc(officer["email"])}</option>'
        )
    return "".join(options)


def _lo_alerts_card() -> str:
    officers = list_loan_officers()
    rows = []
    for officer in officers:
        flags = []
        if officer.get("instant_alerts_enabled"):
            flags.append("Instant")
        if officer.get("daily_recap_enabled"):
            flags.append("Daily")
        if officer.get("weekly_recap_enabled"):
            flags.append("Weekly")
        rows.append(
            f"""<article class="card admin-card">
  <p class="who">{esc(officer["name"])}</p>
  <p class="fine">{esc(officer["email"])}</p>
  <p class="fine">{esc(officer.get("phone") or "")} · NMLS #{esc(officer.get("nmls") or "")}</p>
  <p class="fine">{esc(officer.get("company") or "")}</p>
  <p class="fine">Alerts: {esc(", ".join(flags) or "Off")}</p>
  <form class="admin-form" method="post" action="/admin/homeworth/loan-officers">
    <input type="hidden" name="loan_officer_id" value="{esc(officer["id"])}">
    <label>Display name <input name="lo_name" value="{esc(officer["name"])}" required></label>
    <label>Phone <input name="loan_officer_phone" value="{esc(officer.get("phone") or "")}"></label>
    <label>NMLS <input name="loan_officer_nmls" value="{esc(officer.get("nmls") or "")}"></label>
    <button class="btn secondary" type="submit">Save loan officer</button>
  </form>
</article>"""
        )
    return f"""<section class="panel">
    <h2>Loan Officer Alerts &amp; Recaps</h2>
    <p class="fine">Instant emails go to the assigned loan officer. Daily and weekly recaps stay simple: who looked, and how many times they clicked.</p>
    <div class="cards admin-cards">{''.join(rows) or '<p class="fine">No loan officers yet.</p>'}</div>
    <div class="actions" style="margin:12px 0;">
      <a class="btn secondary" href="/admin/homeworth/lo-email-preview/instant">Preview instant email</a>
      <a class="btn secondary" href="/admin/homeworth/lo-email-preview/daily">Preview daily recap</a>
      <a class="btn secondary" href="/admin/homeworth/lo-email-preview/weekly">Preview weekly recap</a>
    </div>
    <form class="admin-form" method="post" action="/admin/homeworth/lo-recaps/daily">
      <label class="check-row"><input type="checkbox" name="dry_run" value="1" checked> Dry run daily recap</label>
      <button class="btn" type="submit">Daily recap</button>
    </form>
    <form class="admin-form" method="post" action="/admin/homeworth/lo-recaps/weekly">
      <label class="check-row"><input type="checkbox" name="dry_run" value="1" checked> Dry run weekly recap</label>
      <button class="btn" type="submit">Weekly recap</button>
    </form>
  </section>"""


def _cron_card() -> str:
    status = cron_status()
    last_bits = []
    labels = {
        "intro_sequence": "Intro sequence",
        "monthly_digest": "Monthly digest",
        "market_pulse": "ZIP market pulse",
        "lo_daily": "LO daily recap",
        "lo_weekly": "LO weekly recap",
    }
    for job, label in labels.items():
        row = (status.get("jobs") or {}).get(job)
        if row and row.get("finished_at"):
            when = datetime.fromtimestamp(row["finished_at"]).strftime("%b %d, %I:%M %p")
            last_bits.append(
                f"<div><b>{esc(when)}</b><span>{esc(label)} · {esc(row.get('status') or '')} · {esc(row.get('period_key') or '')}</span></div>"
            )
        else:
            last_bits.append(f"<div><b>Not yet</b><span>{esc(label)}</span></div>")
    recent_rows = []
    for row in status.get("recent") or []:
        when = datetime.fromtimestamp(row["started_at"]).strftime("%b %d, %I:%M %p") if row.get("started_at") else ""
        recent_rows.append(
            f"<tr><td>{esc(when)}</td><td>{esc(row.get('job'))}</td><td>{esc(row.get('period_key'))}</td>"
            f"<td>{esc(row.get('status'))}{' · dry run' if row.get('dry_run') else ''}</td></tr>"
        )
    scheduler = "On" if auto_scheduler_enabled() else "Off"
    table = (
        "<table class=\"grid\"><thead><tr><th>When</th><th>Job</th><th>Period</th><th>Status</th></tr></thead>"
        f"<tbody>{''.join(recent_rows) or '<tr><td colspan=\"4\">No cron runs yet.</td></tr>'}</tbody></table>"
    )
    return f"""<section class="panel admin-usage">
    <h2>Automation</h2>
    <p class="fine">In-process scheduler: <b>{esc(scheduler)}</b>. Jobs stay idempotent by America/New_York period, so retries never double-send.</p>
    <div class="quad">{''.join(last_bits)}</div>
    {table}
    <form class="admin-form" method="post" action="/admin/homeworth/cron-run">
      <label>Job
        <select name="job">
          <option value="all">All jobs</option>
          <option value="intro_sequence">Intro sequence</option>
          <option value="monthly_digest">Monthly digest</option>
          <option value="market_pulse">ZIP market pulse</option>
          <option value="lo_daily">LO daily recap</option>
          <option value="lo_weekly">LO weekly recap</option>
        </select>
      </label>
      <label class="check-row"><input type="checkbox" name="dry_run" value="1" checked> Dry run</label>
      <button class="btn" type="submit">Run job</button>
    </form>
  </section>"""


def page_admin(message: str = "") -> str:
    usage = api_usage_summary()
    budget = rentcast_monthly_budget()
    rows = _admin_rows()
    cards = []
    for row in rows:
        homeowner = row["homeowner"]
        value = money(row["value"]) if row["cached"] and row["value"] is not None else "Not yet pulled"
        sent = (
            datetime.fromtimestamp(row["last_sent"]).strftime("%b %d, %Y")
            if row["last_sent"]
            else "Not sent"
        )
        officer = officer_for_homeowner(homeowner)
        flags = row["score"]["events"]
        tune = get_value_tune(homeowner["token"])
        checkin = latest_checkin(homeowner["token"])
        message = latest_homeowner_message(homeowner["token"])
        referral = get_referral(homeowner["token"])
        pays_pmi = get_pmi_pref(homeowner["token"])
        tune_line = "Not tuned"
        if tune and tune.get("vote") not in (None, "", "spot_on"):
            labels = upgrade_labels(tune.get("upgrades") or [])
            tune_line = money(tune.get("tuned_value") or row["value"] or 0)
            if labels:
                tune_line += " · " + ", ".join(labels)
        checkin_line = "None yet"
        if checkin:
            when = datetime.fromtimestamp(checkin["ts"]).strftime("%b %d, %I:%M %p")
            checkin_line = f"{CHECKIN_INTENTS.get(checkin['intent'], checkin['intent'])} · {when}"
        message_line = "None yet"
        if message:
            snippet = (message.get("note") or "")[:80]
            message_line = f"{message.get('topic') or 'General'} · {snippet}"
        referral_line = "—"
        if referral:
            referrer = get_homeowner_record(referral["referred_by_token"])
            referral_line = full_name(referrer) if referrer else referral["referred_by_token"]
        pmi_line = "Not answered"
        if pays_pmi is True:
            pmi_line = "Yes"
        elif pays_pmi is False:
            pmi_line = "No"
        chips = []
        labels = (
            ("opened", "Opened"),
            ("tuned_value", "Tuned value"),
            ("expert_opinion", "Expert opinion"),
            ("refi_tap", "Refi / cash-out"),
            ("cashout_tap", "Cash-out"),
            ("ask_zalman", "Ask Zalman"),
        )
        for key, label in labels:
            chips.append(
                f'<span class="chip{" on" if flags.get(key) else ""}">{esc(label)}</span>'
            )
        cards.append(
            f"""<article class="card admin-card">
  <p class="who">{esc(full_name(homeowner))}</p>
  <p class="fine">{esc(homeowner["email"])}</p>
  <p class="fine">{esc(full_address(homeowner))}</p>
  <p class="fine">Loan officer: <b>{esc(officer["name"])}</b></p>
  <p class="fine">Estimate: <b>{esc(value)}</b></p>
  <p class="fine">Opt-in: <b>{esc("Yes" if homeowner.get("opted_in_at") else "Waiting")}</b> · Intro touch {esc(last_intro_touch(homeowner["id"]))}/5</p>
  <p class="fine">Invite: <a href="/start/{esc(homeowner["token"])}">/start/{esc(homeowner["token"])}</a></p>
  <p class="fine">Last email: {esc(sent)}</p>
  <p class="fine">Email: <b>{esc("Suppressed · " + (homeowner.get("suppressed_reason") or "unsubscribed") if homeowner.get("email_suppressed") else "Subscribed")}</b></p>
  <p class="fine">Engagement score: <b>{esc(row["score"]["score"])}</b></p>
  <p class="fine">Tuned value: <b>{esc(tune_line)}</b></p>
  <p class="fine">Latest check-in: <b>{esc(checkin_line)}</b></p>
  <p class="fine">Latest note: <b>{esc(message_line)}</b></p>
  <p class="fine">Pays PMI: <b>{esc(pmi_line)}</b></p>
  <p class="fine">Referred by: <b>{esc(referral_line)}</b></p>
  <div class="chips">{''.join(chips)}</div>
  <div class="actions">
    <a class="btn secondary" href="{esc(row["dashboard"])}">Open dashboard</a>
    <form method="post" action="/admin/homeworth/send-one">
      <input type="hidden" name="homeowner_id" value="{esc(homeowner["id"])}">
      <label class="check-row"><input type="checkbox" name="dry_run" value="1" checked> Dry run</label>
      <button class="btn" type="submit">Send test email</button>
    </form>
    <form method="post" action="/admin/homeworth/assign-lo">
      <input type="hidden" name="email" value="{esc(homeowner["email"])}">
      <label>Assign loan officer
        <select name="loan_officer_id">{_lo_options(homeowner.get("loan_officer_id"))}</select>
      </label>
      <button class="btn secondary" type="submit">Save assignment</button>
    </form>
    <form method="post" action="/admin/homeworth/intro-send">
      <input type="hidden" name="homeowner_id" value="{esc(homeowner["id"])}">
      <label class="check-row"><input type="checkbox" name="dry_run" value="1" checked> Dry run</label>
      <button class="btn secondary" type="submit">Send next intro touch</button>
    </form>
    {f'''<form method="post" action="/admin/homeworth/resubscribe">
      <input type="hidden" name="homeowner_id" value="{esc(homeowner["id"])}">
      <button class="btn secondary" type="submit">Re-enable emails</button>
    </form>''' if homeowner.get("email_suppressed") else ""}
  </div>
</article>"""
        )
    notice = f'<p class="status">{esc(message)}</p>' if message else ""
    live = "RentCast live" if rentcast_configured() else "Sample valuations (RENTCAST_API_KEY unset)"
    body = f"""<header class="top">
  <a class="brand" href="/admin/homeworth"><span><b>HomeWorth</b><small>Admin · monthly equity reports</small></span></a>
  <nav><span class="pill on-dark">Admin</span><a href="/digest-demo">Demo hub</a></nav>
</header>
<main class="wrap">
  <p class="eyebrow">Phase 2</p>
  <h1>HomeWorth Admin</h1>
  <p class="lede">Add homeowners, send the monthly click-to-reveal email, and watch RentCast pulls. Emails never call the valuation API.</p>
  {notice}
  <section class="panel admin-usage">
    <h2>This month</h2>
    <p class="fine">{esc(live)}</p>
    <div class="quad">
      <div><b>{esc(usage["calls"])}</b><span>RentCast pulls</span></div>
      <div><b>{esc(budget)}</b><span>Monthly budget</span></div>
      <div><b>{esc(len(rows))}</b><span>Active homeowners</span></div>
      <div><b>{esc(month_key())}</b><span>Month</span></div>
    </div>
  </section>
  {_lo_alerts_card()}
  {_cron_card()}
  <section class="panel">
    <h2>Homeowners</h2>
    <div class="cards admin-cards">{''.join(cards) or '<p class="fine">No homeowners yet.</p>'}</div>
  </section>
  <section class="panel">
    <h2>Add a homeowner</h2>
    <form class="admin-form" method="post" action="/admin/homeworth/homeowners">
      <label>Name <input name="name" required></label>
      <label>Email <input type="email" name="email" required></label>
      <label>Street address <input name="address" required></label>
      <label>City <input name="city" required></label>
      <label>State <input name="state" maxlength="2" required></label>
      <label>ZIP <input name="zip" required></label>
      <label>Purchase price <input name="purchase_price" inputmode="decimal"></label>
      <label>Purchase date <input name="purchase_date" placeholder="YYYY-MM-DD"></label>
      <label>Mortgage balance <input name="mortgage_balance" inputmode="decimal"></label>
      <label>Rate <input name="rate" inputmode="decimal" placeholder="6.5"></label>
      <label>Monthly P&amp;I <input name="monthly_pi" inputmode="decimal"></label>
      <label>Escrow monthly <input name="escrow_monthly" inputmode="decimal"></label>
      <label>Phone <input name="phone"></label>
      <label>Loan officer
        <select name="loan_officer_id">{_lo_options()}</select>
      </label>
      <label>Or loan officer email <input type="email" name="loan_officer_email" placeholder="optional, creates if new"></label>
      <button class="btn" type="submit">Save homeowner</button>
    </form>
  </section>
  <section class="panel">
    <h2>Bulk CSV import</h2>
    <p class="fine">Columns: name, email, address, city, state, zip, purchase_price, mortgage_balance, rate, monthly_pi, escrow_monthly, phone, loan_officer_id, loan_officer_email.</p>
    <form class="admin-form" method="post" action="/admin/homeworth/import" enctype="multipart/form-data">
      <label>CSV file <input type="file" name="file" accept=".csv,text/csv" required></label>
      <button class="btn" type="submit">Import CSV</button>
    </form>
  </section>
  <section class="panel">
    <h2>Intro opt-in sequence</h2>
    <p class="fine">Add a contact, then send touch 1–5. Sending stops after they opt in. Public link: <a href="/start">/start</a></p>
    <div class="actions" style="margin:12px 0;">
      <a class="btn secondary" href="/admin/homeworth/intro-email-preview/1">Preview touch 1</a>
      <a class="btn secondary" href="/admin/homeworth/intro-email-preview/2">Preview touch 2</a>
      <a class="btn secondary" href="/admin/homeworth/intro-email-preview/3">Preview touch 3</a>
      <a class="btn secondary" href="/admin/homeworth/intro-email-preview/4">Preview touch 4</a>
      <a class="btn secondary" href="/admin/homeworth/intro-email-preview/5">Preview touch 5</a>
    </div>
    <form class="admin-form" method="post" action="/admin/homeworth/prospects">
      <label>Name <input name="name" required></label>
      <label>Email <input type="email" name="email" required></label>
      <label>Address <input name="address" placeholder="optional"></label>
      <label>City <input name="city"></label>
      <label>State <input name="state" maxlength="2"></label>
      <label>ZIP <input name="zip"></label>
      <label>Loan officer
        <select name="loan_officer_id">{_lo_options()}</select>
      </label>
      <button class="btn" type="submit">Add contact</button>
    </form>
    <form class="admin-form" method="post" action="/admin/homeworth/prospects/import" enctype="multipart/form-data">
      <label>CSV file <input type="file" name="file" accept=".csv,text/csv" required></label>
      <button class="btn" type="submit">Import contacts</button>
    </form>
  </section>
  <section class="panel">
    <h2>Monthly batch send</h2>
    <form class="admin-form" method="post" action="/admin/homeworth/send-batch">
      <label class="check-row"><input type="checkbox" name="dry_run" value="1" checked> Dry run (preview only, no email)</label>
      <button class="btn" type="submit">Send monthly batch</button>
    </form>
  </section>
</main>"""
    return document("HomeWorth Admin", body, scripts=("admin.js",))


@router.get("/admin/homeworth", response_class=HTMLResponse)
def admin_home(request: Request, message: str | None = None):
    blocked = _html_gate(request)
    if blocked:
        return blocked
    response = HTMLResponse(page_admin(message or ""))
    token = _provided_token(request)
    if token and admin_token():
        response.set_cookie(COOKIE, token, httponly=True, samesite="lax", max_age=86400 * 7)
    return response


@router.post("/admin/homeworth/login")
async def admin_login(request: Request, token: str = Form("")):
    expected = admin_token()
    if expected and token and hmac.compare_digest(token.strip(), expected):
        response = RedirectResponse("/admin/homeworth", status_code=303)
        response.set_cookie(COOKIE, token.strip(), httponly=True, samesite="lax", max_age=86400 * 7)
        return response
    if not expected and dev_admin():
        return RedirectResponse("/admin/homeworth", status_code=303)
    return HTMLResponse(page_admin("That admin token did not match."), status_code=401)


@router.post("/admin/homeworth/homeowners")
async def admin_add_homeowner(request: Request):
    blocked = _html_gate(request)
    if blocked:
        return blocked
    form = await request.form()
    try:
        saved = upsert_homeowner({key: form.get(key) for key in form.keys()})
        msg = f"Saved {full_name(saved)}. Dashboard: /d/{saved['token']}"
    except Exception as exc:
        msg = str(exc)
    return HTMLResponse(page_admin(msg))


@router.post("/admin/homeworth/import")
async def admin_import(request: Request, file: UploadFile = File(...)):
    blocked = _html_gate(request)
    if blocked:
        return blocked
    raw = (await file.read()).decode("utf-8", errors="replace")
    result = import_homeowners_csv(raw)
    msg = f"Imported {result['imported']} homeowners."
    if result["errors"]:
        msg += f" {len(result['errors'])} rows failed."
    return HTMLResponse(page_admin(msg))


@router.post("/admin/homeworth/resubscribe")
async def admin_resubscribe(request: Request, homeowner_id: int = Form(...)):
    blocked = _html_gate(request)
    if blocked:
        return blocked
    saved = resubscribe(homeowner_id=int(homeowner_id))
    msg = f"Re-enabled emails for {full_name(saved)}." if saved else "Homeowner not found."
    return HTMLResponse(page_admin(msg))


@router.post("/admin/homeworth/cron-run")
async def admin_cron_run(request: Request, job: str = Form("all"), dry_run: str | None = Form(None)):
    blocked = _html_gate(request)
    if blocked:
        return blocked
    result = run_job(job, dry_run=bool(dry_run))
    if result.get("skipped"):
        msg = f"{job} already ran for {result.get('period_key')}."
    elif result.get("ok") and dry_run:
        msg = f"Dry run ready for {job}."
    elif result.get("ok"):
        msg = f"Ran {job}."
    else:
        msg = result.get("error") or "Cron run failed."
    return HTMLResponse(page_admin(msg))


@router.post("/admin/homeworth/send-one")
async def admin_send_one(request: Request, homeowner_id: int = Form(...), dry_run: str | None = Form(None)):
    blocked = _html_gate(request)
    if blocked:
        return blocked
    result = send_monthly_digest(homeowner_id, dry_run=bool(dry_run))
    if result.get("skipped"):
        reason = result.get("reason") or "skipped"
        msg = "Email is suppressed for this homeowner." if reason == "suppressed" else "Already sent this month." if reason == "already_sent" else f"Send skipped: {reason}."
    elif result.get("ok") and dry_run:
        msg = f"Dry run ready for {result.get('email')}."
    elif result.get("ok"):
        msg = f"Sent to {result.get('email')}."
    else:
        msg = result.get("error") or "Send failed."
    return HTMLResponse(page_admin(msg))


@router.post("/admin/homeworth/send-batch")
async def admin_send_batch(request: Request, dry_run: str | None = Form(None)):
    blocked = _html_gate(request)
    if blocked:
        return blocked
    result = send_due_digests(month_key(), dry_run=bool(dry_run))
    msg = (
        f"Batch {month_key()}: sent {result['sent']}, skipped {result['skipped']}, "
        f"failed {result['failed']}. RentCast calls: 0."
    )
    return HTMLResponse(page_admin(msg))


@router.post("/admin/homeworth/loan-officers")
async def admin_edit_loan_officer(request: Request):
    blocked = _html_gate(request)
    if blocked:
        return blocked
    form = await request.form()
    try:
        officer = upsert_loan_officer(
            {
                "loan_officer_id": form.get("loan_officer_id"),
                "lo_name": form.get("lo_name") or form.get("loan_officer_name") or form.get("name"),
                "loan_officer_phone": form.get("loan_officer_phone") or form.get("phone"),
                "loan_officer_nmls": form.get("loan_officer_nmls") or form.get("nmls"),
            }
        )
        msg = f"Updated loan officer {officer['name']}." if officer else "Loan officer not found."
    except Exception as exc:
        msg = str(exc)
    return HTMLResponse(page_admin(msg))


@router.post("/api/homeworth/loan-officers/upsert")
async def api_upsert_loan_officer(request: Request):
    denied = _require_api(request)
    if denied:
        return denied
    try:
        body = await request.json()
    except Exception:
        body = {}
    if not isinstance(body, dict):
        return JSONResponse({"error": "invalid_body"}, status_code=400)
    try:
        officer = upsert_loan_officer(body)
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)
    if officer is None:
        return JSONResponse({"error": "loan_officer_id or loan_officer_email is required"}, status_code=400)
    return {"ok": True, "loan_officer": officer}


@router.post("/admin/homeworth/assign-lo")
async def admin_assign_lo(request: Request):
    blocked = _html_gate(request)
    if blocked:
        return blocked
    form = await request.form()
    try:
        saved = upsert_homeowner(
            {
                "email": form.get("email"),
                "loan_officer_id": form.get("loan_officer_id"),
                "loan_officer_email": form.get("loan_officer_email"),
                "lo_name": form.get("lo_name") or form.get("loan_officer_name"),
            }
        )
        officer = officer_for_homeowner(saved)
        msg = f"Assigned {full_name(saved)} to {officer['name']}."
    except Exception as exc:
        msg = str(exc)
    return HTMLResponse(page_admin(msg))


def _preview_homeowner() -> dict[str, Any]:
    rows = list_homeowners()
    if rows:
        waiting = next((row for row in rows if not row.get("opted_in_at")), None)
        return waiting or rows[0]
    return {
        "id": 0,
        "token": "preview-homeowner",
        "first_name": "Alex",
        "last_name": "Homeowner",
        "email": "alex.homeowner@example.com",
        "address": "",
        "city": "",
        "state": "",
        "zip": "",
        "loan_officer_id": None,
    }


@router.post("/admin/homeworth/prospects")
async def admin_add_prospect(request: Request):
    blocked = _html_gate(request)
    if blocked:
        return blocked
    form = await request.form()
    try:
        saved = upsert_prospect({key: form.get(key) for key in form.keys()})
        msg = f"Saved {full_name(saved)}. Invite: /start/{saved['token']}"
    except Exception as exc:
        msg = str(exc)
    return HTMLResponse(page_admin(msg))


@router.post("/admin/homeworth/prospects/import")
async def admin_import_prospects(request: Request, file: UploadFile = File(...)):
    blocked = _html_gate(request)
    if blocked:
        return blocked
    import csv
    import io

    raw = (await file.read()).decode("utf-8", errors="replace")
    reader = csv.DictReader(io.StringIO(raw))
    imported = 0
    errors = 0
    for row in reader:
        cleaned = {(key or "").strip().lower().replace(" ", "_"): (value or "").strip() for key, value in row.items()}
        try:
            upsert_prospect(cleaned)
            imported += 1
        except Exception:
            errors += 1
    msg = f"Imported {imported} contacts."
    if errors:
        msg += f" {errors} rows failed."
    return HTMLResponse(page_admin(msg))


@router.post("/admin/homeworth/intro-send")
async def admin_intro_send(request: Request, homeowner_id: int = Form(...), dry_run: str | None = Form(None)):
    blocked = _html_gate(request)
    if blocked:
        return blocked
    result = send_intro_touch(homeowner_id, dry_run=bool(dry_run))
    if result.get("skipped"):
        msg = f"Intro send skipped: {result.get('reason')}."
    elif result.get("ok") and dry_run:
        msg = f"Dry run ready for touch {result.get('touch_number')}."
    elif result.get("ok"):
        msg = f"Sent touch {result.get('touch_number')} to {result.get('email')}."
    else:
        msg = result.get("error") or "Send failed."
    return HTMLResponse(page_admin(msg))


@router.get("/admin/homeworth/intro-email-preview/{touch}", response_class=HTMLResponse)
def admin_intro_email_preview(touch: int, request: Request):
    blocked = _html_gate(request)
    if blocked:
        return blocked
    try:
        preview = preview_intro(_preview_homeowner(), int(touch))
    except ValueError:
        return HTMLResponse(page_admin("Unknown intro email preview."), status_code=404)
    from .pages import page_intro_preview

    return HTMLResponse(page_intro_preview(_preview_homeowner(), int(touch), preview["html"]))


@router.get("/admin/homeworth/lo-email-preview/{kind}", response_class=HTMLResponse)
def admin_lo_email_preview(kind: str, request: Request):
    blocked = _html_gate(request)
    if blocked:
        return blocked
    try:
        preview = preview_email(kind)
    except ValueError:
        return HTMLResponse(page_admin("Unknown email preview."), status_code=404)
    return HTMLResponse(preview["html"])


@router.post("/admin/homeworth/lo-recaps/daily")
async def admin_daily_recap(request: Request, dry_run: str | None = Form(None)):
    blocked = _html_gate(request)
    if blocked:
        return blocked
    result = send_daily_recaps(dry_run=bool(dry_run))
    msg = (
        f"Daily recap {result['date']}: sent {result['sent']}, skipped {result['skipped']}, "
        f"failed {result['failed']}."
    )
    return HTMLResponse(page_admin(msg))


@router.post("/admin/homeworth/lo-recaps/weekly")
async def admin_weekly_recap(request: Request, dry_run: str | None = Form(None)):
    blocked = _html_gate(request)
    if blocked:
        return blocked
    result = send_weekly_recaps(dry_run=bool(dry_run))
    msg = (
        f"Weekly recap {result['week']}: sent {result['sent']}, skipped {result['skipped']}, "
        f"failed {result['failed']}."
    )
    return HTMLResponse(page_admin(msg))


def _require_api(request: Request):
    ok, denied = admin_allowed(request)
    if not ok:
        return denied
    return None


@router.post("/api/homeworth/homeowners/upsert")
async def api_upsert(request: Request):
    denied = _require_api(request)
    if denied:
        return denied
    try:
        body = await request.json()
    except Exception:
        body = {}
    if not isinstance(body, dict):
        return JSONResponse({"error": "invalid_body"}, status_code=400)
    try:
        saved = upsert_homeowner(body)
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)
    return {
        "ok": True,
        "homeowner": saved,
        "dashboard_url": f"{base_url()}/d/{saved['token']}",
        "dashboard_path": f"/d/{saved['token']}",
    }


@router.get("/api/homeworth/events")
def api_events(request: Request, since: str | None = None, unsynced: int = 0):
    denied = _require_api(request)
    if denied:
        return denied
    events = list_export_events(since=_parse_since(since), unsynced_only=bool(unsynced), high_intent_only=True)
    homeowners = {row["token"]: row for row in list_homeowners()}
    out = []
    for event in events:
        homeowner = homeowners.get(event["token"]) or {}
        out.append(
            {
                **event,
                "email": homeowner.get("email"),
                "bigin_contact_id": homeowner.get("bigin_contact_id"),
                "name": full_name(homeowner) if homeowner else event["token"],
            }
        )
    return {"ok": True, "events": out}


@router.post("/api/homeworth/events/mark-synced")
async def api_mark_synced(request: Request):
    denied = _require_api(request)
    if denied:
        return denied
    try:
        body = await request.json()
    except Exception:
        body = {}
    ids = body.get("ids") or body.get("event_ids") or []
    try:
        clean = [int(item) for item in ids]
    except (TypeError, ValueError):
        return JSONResponse({"error": "invalid_ids"}, status_code=400)
    updated = mark_events_synced(clean)
    return {"ok": True, "updated": updated}


def _truthy(value) -> bool:
    if isinstance(value, bool):
        return value
    return str(value or "").strip().lower() in {"1", "true", "yes", "on"}


@router.post("/api/homeworth/lo-recaps/daily")
async def api_daily_recaps(request: Request):
    denied = _require_api(request)
    if denied:
        return denied
    try:
        body = await request.json()
    except Exception:
        body = {}
    if not isinstance(body, dict):
        body = {}
    loan_officer_id = body.get("loan_officer_id") or body.get("loanOfficerId")
    try:
        return send_daily_recaps(
            dry_run=_truthy(body.get("dry_run") if "dry_run" in body else body.get("dryRun")),
            day=body.get("date"),
            loan_officer_id=int(loan_officer_id) if loan_officer_id not in (None, "") else None,
        )
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)


@router.post("/api/homeworth/lo-recaps/weekly")
async def api_weekly_recaps(request: Request):
    denied = _require_api(request)
    if denied:
        return denied
    try:
        body = await request.json()
    except Exception:
        body = {}
    if not isinstance(body, dict):
        body = {}
    loan_officer_id = body.get("loan_officer_id") or body.get("loanOfficerId")
    try:
        return send_weekly_recaps(
            dry_run=_truthy(body.get("dry_run") if "dry_run" in body else body.get("dryRun")),
            week_ending=body.get("week_ending") or body.get("weekEnding"),
            loan_officer_id=int(loan_officer_id) if loan_officer_id not in (None, "") else None,
        )
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)


@router.post("/api/homeworth/intro/contacts")
async def api_intro_contacts(request: Request):
    denied = _require_api(request)
    if denied:
        return denied
    try:
        body = await request.json()
    except Exception:
        body = {}
    if isinstance(body, dict) and body.get("csv"):
        import csv
        import io

        reader = csv.DictReader(io.StringIO(str(body.get("csv"))))
        created = []
        errors = []
        for index, row in enumerate(reader, start=2):
            cleaned = {(key or "").strip().lower().replace(" ", "_"): (value or "").strip() for key, value in row.items()}
            try:
                saved = upsert_prospect(cleaned)
                created.append({"email": saved["email"], "token": saved["token"], "start_path": saved["start_path"]})
            except Exception as exc:
                errors.append({"row": index, "error": str(exc)})
        return {"ok": not errors, "imported": len(created), "contacts": created, "errors": errors}
    contacts = body.get("contacts") if isinstance(body, dict) else None
    if isinstance(contacts, list):
        created = []
        errors = []
        for item in contacts:
            try:
                saved = upsert_prospect(item if isinstance(item, dict) else {})
                created.append({"email": saved["email"], "token": saved["token"], "start_path": f"/start/{saved['token']}"})
            except Exception as exc:
                errors.append({"error": str(exc)})
        return {"ok": not errors, "imported": len(created), "contacts": created, "errors": errors}
    if not isinstance(body, dict):
        return JSONResponse({"error": "invalid_body"}, status_code=400)
    try:
        saved = upsert_prospect(body)
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)
    return {
        "ok": True,
        "homeowner": saved,
        "start_path": f"/start/{saved['token']}",
        "start_url": f"{base_url()}/start/{saved['token']}",
    }


@router.post("/api/homeworth/intro/send")
async def api_intro_send(request: Request):
    denied = _require_api(request)
    if denied:
        return denied
    try:
        body = await request.json()
    except Exception:
        body = {}
    if not isinstance(body, dict):
        body = {}
    homeowner_id = body.get("homeowner_id") or body.get("homeownerId")
    if not homeowner_id:
        email = str(body.get("email") or "").strip()
        from .store import get_homeowner_by_email

        found = get_homeowner_by_email(email) if email else None
        homeowner_id = found["id"] if found else None
    if not homeowner_id:
        return JSONResponse({"error": "homeowner_id_required"}, status_code=400)
    touch = body.get("touch_number") or body.get("touch")
    try:
        touch_number = int(touch) if touch not in (None, "") else None
    except (TypeError, ValueError):
        return JSONResponse({"error": "invalid_touch"}, status_code=400)
    return send_intro_touch(
        int(homeowner_id),
        touch_number=touch_number,
        dry_run=_truthy(body.get("dry_run") if "dry_run" in body else body.get("dryRun")),
    )


@router.post("/api/homeworth/digests/send")
async def api_send_digests(request: Request):
    denied = _require_api(request)
    if denied:
        return denied
    try:
        body = await request.json()
    except Exception:
        body = {}
    if not isinstance(body, dict):
        body = {}
    dry_run = bool(body.get("dry_run") or body.get("dryRun"))
    homeowner_id = body.get("homeowner_id") or body.get("homeownerId")
    month = body.get("month_key") or body.get("month") or month_key()
    if homeowner_id:
        result = send_monthly_digest(int(homeowner_id), dry_run=dry_run, year_month=month)
        return result
    return send_due_digests(month, dry_run=dry_run)


@router.post("/api/homeworth/market-pulse/send")
async def api_send_market_pulse(request: Request):
    denied = _require_api(request)
    if denied:
        return denied
    try:
        body = await request.json()
    except Exception:
        body = {}
    if not isinstance(body, dict):
        body = {}
    dry_run = bool(body.get("dry_run") or body.get("dryRun"))
    homeowner_id = body.get("homeowner_id") or body.get("homeownerId")
    month = body.get("month_key") or body.get("month") or month_key()
    if homeowner_id:
        return send_market_pulse(int(homeowner_id), dry_run=dry_run, year_month=month)
    return send_due_market_pulses(month, dry_run=dry_run)


@router.get("/api/homeworth/status")
def api_status(request: Request):
    denied = _require_api(request)
    if denied:
        return denied
    usage = api_usage_summary()
    return {
        "ok": True,
        "month": month_key(),
        "rentcastConfigured": rentcast_configured(),
        "usage": usage,
        "budget": rentcast_monthly_budget(),
        "homeowners": len(list_homeowners()),
        "scheduler": auto_scheduler_enabled(),
        "cron": cron_status(),
    }


@router.post("/api/homeworth/cron/run")
async def api_cron_run(request: Request):
    denied = _require_api(request)
    if denied:
        return denied
    try:
        body = await request.json()
    except Exception:
        body = {}
    if not isinstance(body, dict):
        body = {}
    job = str(body.get("job") or "all").strip() or "all"
    dry_run = _truthy(body.get("dry_run") if "dry_run" in body else body.get("dryRun"))
    result = run_job(job, dry_run=dry_run)
    if result.get("error") == "unknown_job":
        return JSONResponse(result, status_code=400)
    return result


@router.post("/api/homeworth/webhooks/resend")
async def api_resend_webhook(request: Request):
    payload = await request.body()
    status, body = handle_resend_webhook(payload, request.headers)
    return JSONResponse(body, status_code=status)
