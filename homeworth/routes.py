"""HomeWorth routes. Email previews never call the valuation provider."""
from __future__ import annotations

import json
import re
import time
from datetime import date

from fastapi import APIRouter, File, Form, Query, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response

import v1
from .brand import BRAND, cta_message
from .config import base_url
from .fmt import money, rate
from .geo_pages import (
    llms_txt,
    page_brooklyn_child,
    page_brooklyn_hub,
    robots_txt,
    sitemap_xml,
)
from .pages import page_dashboard, page_email, page_hub, page_not_found, page_start, page_unsubscribe
from .seo_pages import page_guide, page_guides_hub, page_market, page_markets_hub
from .services.suppression import resubscribe, suppress_by_token
from .report import assumptions_from_body, build_report
from .seed import HOMEOWNERS, full_address, full_name, get_homeowner
from .services.address_suggest import suggest_addresses
from .services.dashboard import (
    ACTIONABLE_CHECKINS,
    CHECKIN_INTENTS,
    checkin_confirmation,
    clean_note,
    clean_topic,
    decorate_report,
    merge_request_assumptions,
    normalize_upgrades,
    persisted_assumptions,
    topic_for_cta,
)
from .services.lo_alerts import schedule_instant_alert
from .services.visitor_alerts import schedule_visitor_alert
from .services.loan_officers import officer_for_homeowner
from .services.market import zip_pulse
from .services.optin import complete_optin
from .services.rates import dashboard_settings
from .services.statement import parse_statement_bytes
from .services.valuation import comps_for_homeowner, valuation_provider
from .store import (
    cache_snapshot,
    clear_value_tune,
    get_monthly_valuation,
    latest_checkin,
    list_engagement,
    list_homeowners,
    log_engagement,
    month_key,
    save_checkin,
    save_homeowner_message,
    save_pmi_pref,
    save_value_tune,
)
from .theme import render_css

router = APIRouter()
TOKEN_RE = re.compile(r"^[a-z0-9-]{8,64}$")
INTENTS = {item["intent"]: item["label"] for item in BRAND["ctas"]}
INTENTS.update(
    {
        "call_advisor": "Call Zalman",
        "message_advisor": "Message Zalman",
        "expert_review": "Expert value review",
        "ask_purchase": "Ask about buying",
        "ask_invest": "Ask about investing",
        "ask_rent_buy": "Ask about rent and buy",
        "ask_sell": "Ask about selling",
        "ask_refi": "Ask about this refinance",
        "ask_cashout": "Ask about cash out",
        "ask_market": "Ask about the local market",
    }
)
INTENT_DETAIL = {
    "explore_heloc": "HELOC",
    "drop_pmi": "PMI",
    "check_refi": "Refinance",
    "ask_question": "Question",
    "call_advisor": "Call",
    "message_advisor": "Message",
    "expert_review": "Expert value review",
    "ask_purchase": "Purchase a new home",
    "ask_invest": "Investment property",
    "ask_rent_buy": "Rent and buy another",
    "ask_sell": "Sell and pocket cash",
    "ask_refi": "Refinance card",
    "ask_cashout": "Cash out",
    "ask_market": "ZIP market",
}
VALUE_VOTES = {"too_low", "spot_on", "too_high", "custom"}
UI_EVENTS = {
    "tune_open",
    "expert_opinion",
    "tile_tap",
    "carousel_swipe",
    "graph_scrub",
    "calc_open",
    "refi_tap",
    "market_pulse",
}
STATIC_JS = {"dashboard.js", "hub.js", "admin.js", "start.js", "visitor.js"}


def _provider():
    return valuation_provider()


def _known(token: str):
    if not TOKEN_RE.fullmatch(token or ""):
        return None
    return get_homeowner(token)


def _month_label(when: date | None = None) -> str:
    when = when or date.today()
    return when.strftime("%B %Y")


def _load(token: str, assumptions=None):
    homeowner = _known(token)
    if homeowner is None:
        return None, None
    valuation = get_monthly_valuation(
        homeowner["property_key"],
        full_address(homeowner),
        _provider(),
    )
    if valuation is None:
        return homeowner, None
    if assumptions is None:
        assumptions = persisted_assumptions(token)
    report = build_report(
        homeowner,
        valuation,
        cache_hit=valuation.cache_hit,
        settings=dashboard_settings(v1.get_settings()),
        assumptions=assumptions,
    )
    comps = comps_for_homeowner(homeowner, allow_sample=True)
    report["comps"] = comps
    report["pulse"] = zip_pulse(homeowner, valuation, comps)
    report["binds"]["zipPulse"] = report["pulse"]["headline"]
    decorate_report(homeowner, report)
    report["binds"]["pmiHeadline"] = report["pmi_card"]["headline"]
    report["binds"]["pmiCopy"] = report["pmi_card"]["copy"]
    report["binds"]["tuneNote"] = (
        "Using your tuned value" if report["tune"]["active"] else ""
    )
    return homeowner, report


def _names() -> dict[str, str]:
    names = {homeowner["token"]: full_name(homeowner) for homeowner in HOMEOWNERS}
    for homeowner in list_homeowners():
        names[homeowner["token"]] = full_name(homeowner)
    return names


def _event_view(limit: int = 30) -> list[dict]:
    names = _names()
    rows = []
    for event in list_engagement(limit):
        payload = event.get("payload") or {}
        detail = payload.get("detail") if isinstance(payload, dict) else ""
        rows.append(
            {
                "id": event["id"],
                "ts": event["ts"],
                "tsLabel": time.strftime("%b %d, %I:%M %p", time.localtime(event["ts"])),
                "ts_label": time.strftime("%b %d, %I:%M %p", time.localtime(event["ts"])),
                "token": event["token"],
                "name": names.get(event["token"], event["token"]),
                "eventType": event["event_type"],
                "label": event["label"],
                "intent": event["intent"],
                "detail": detail or "",
            }
        )
    return rows


def _scenario_detail(report: dict) -> str:
    assumptions = report["assumptions"]
    return (
        f"Extra {money(assumptions['extra_monthly'])}"
        f" · draw {money(assumptions['draw'])}"
        f" · rate {rate(assumptions['compare_rate'])}"
        f" · down {assumptions['down_pct']:.0f}%"
    )


@router.get("/hw-static/homeworth.css")
def homeworth_css():
    return Response(render_css(), media_type="text/css")


@router.get("/hw-static/comps/{name}")
def homeworth_comp_photo(name: str):
    if not re.fullmatch(r"[a-z0-9._-]+\.jpg", name or ""):
        return JSONResponse({"error": "not_found"}, status_code=404)
    from pathlib import Path

    path = Path(__file__).resolve().parent / "static" / "comps" / name
    if not path.is_file():
        return JSONResponse({"error": "not_found"}, status_code=404)
    return Response(path.read_bytes(), media_type="image/jpeg")


@router.get("/hw-static/comp-cache/{name}")
def homeworth_cached_comp_photo(name: str):
    if not re.fullmatch(r"[a-f0-9]{24}\.jpg", name or ""):
        return JSONResponse({"error": "not_found"}, status_code=404)
    from .services.photos import cache_dir

    path = cache_dir() / name
    if not path.is_file():
        return JSONResponse({"error": "not_found"}, status_code=404)
    return Response(path.read_bytes(), media_type="image/jpeg")


@router.get("/hw-static/zalman-headshot.jpg")
def homeworth_headshot():
    from pathlib import Path

    path = Path(__file__).resolve().parent / "static" / "zalman-headshot.jpg"
    if not path.is_file():
        return JSONResponse({"error": "not_found"}, status_code=404)
    return Response(path.read_bytes(), media_type="image/jpeg")


@router.get("/hw-static/{name}")
def homeworth_js(name: str):
    if name not in STATIC_JS:
        return JSONResponse({"error": "not_found"}, status_code=404)
    from pathlib import Path

    path = Path(__file__).resolve().parent / "static" / name
    return Response(path.read_text(encoding="utf-8"), media_type="text/javascript")


@router.get("/digest-demo", response_class=HTMLResponse)
def digest_demo():
    month = _month_label()
    snapshot = cache_snapshot([homeowner["property_key"] for homeowner in HOMEOWNERS])
    return HTMLResponse(page_hub(HOMEOWNERS, snapshot, _event_view(), month))


@router.get("/digest-demo/email/{token}", response_class=HTMLResponse)
def email_preview(token: str, request: Request):
    homeowner = _known(token)
    if homeowner is None:
        return HTMLResponse(page_not_found(), status_code=404)
    base = str(request.base_url).rstrip("/")
    href = base + f"/d/{token}?src=email"
    sales = comps_for_homeowner(homeowner, allow_sample=True)
    return HTMLResponse(page_email(homeowner, href, _month_label(), asset_base=base, sales=sales))


def _unsubscribe_homeowner(token: str):
    if not TOKEN_RE.fullmatch(token or ""):
        return None
    from .store import get_homeowner_record

    return get_homeowner_record(token)


@router.get("/unsubscribe/{token}", response_class=HTMLResponse)
def unsubscribe_get(token: str):
    homeowner = _unsubscribe_homeowner(token)
    if homeowner is None:
        return HTMLResponse(page_not_found(), status_code=404)
    saved = homeowner if homeowner.get("email_suppressed") else (suppress_by_token(token, "unsubscribed") or homeowner)
    return HTMLResponse(page_unsubscribe(saved))


@router.post("/unsubscribe/{token}")
async def unsubscribe_post(token: str, request: Request):
    """RFC 8058 one-click unsubscribe. No CSRF or session; idempotent opt-out."""
    homeowner = _unsubscribe_homeowner(token)
    if homeowner is None:
        return JSONResponse({"error": "not_found"}, status_code=404)
    if not homeowner.get("email_suppressed"):
        suppress_by_token(token, "unsubscribed")
    # Consume the RFC 8058 body (`List-Unsubscribe=One-Click`) when present.
    await request.body()
    return JSONResponse({"ok": True, "unsubscribed": True})


@router.post("/unsubscribe/{token}/resubscribe", response_class=HTMLResponse)
def unsubscribe_resubscribe(token: str):
    homeowner = _unsubscribe_homeowner(token)
    if homeowner is None:
        return HTMLResponse(page_not_found(), status_code=404)
    reason = (homeowner.get("suppressed_reason") or "").strip()
    if homeowner.get("email_suppressed") and reason in {"bounce", "complaint"}:
        return HTMLResponse(page_unsubscribe(homeowner))
    saved = resubscribe(token=token) or homeowner
    return HTMLResponse(page_unsubscribe(saved, resubscribed=True))


@router.get("/start", response_class=HTMLResponse)
def start_public(request: Request):
    ref = str(request.query_params.get("ref") or "").strip()
    if ref and _known(ref) is None:
        ref = ""
    return HTMLResponse(page_start(ref=ref))


@router.get("/brooklyn", response_class=HTMLResponse)
def brooklyn_hub():
    return HTMLResponse(page_brooklyn_hub())


@router.get("/brooklyn/{slug}", response_class=HTMLResponse)
def brooklyn_neighborhood(slug: str):
    html = page_brooklyn_child(slug)
    if html is None:
        return HTMLResponse(page_not_found(), status_code=404)
    return HTMLResponse(html)


@router.get("/guides", response_class=HTMLResponse)
def guides_hub():
    return HTMLResponse(page_guides_hub())


@router.get("/guides/{slug}", response_class=HTMLResponse)
def guide_page(slug: str):
    html = page_guide(slug)
    if html is None:
        return HTMLResponse(page_not_found(), status_code=404)
    return HTMLResponse(html)


@router.get("/markets", response_class=HTMLResponse)
def markets_hub():
    return HTMLResponse(page_markets_hub())


@router.get("/markets/{slug}", response_class=HTMLResponse)
def market_page(slug: str):
    html = page_market(slug)
    if html is None:
        return HTMLResponse(page_not_found(), status_code=404)
    return HTMLResponse(html)


@router.get("/sitemap.xml")
def sitemap():
    return Response(sitemap_xml(), media_type="application/xml")


@router.get("/robots.txt")
def robots():
    return Response(robots_txt(), media_type="text/plain")


@router.get("/llms.txt")
def llms():
    return Response(llms_txt(), media_type="text/plain; charset=utf-8")


@router.get("/claim/{token}", response_class=HTMLResponse)
@router.get("/start/{token}", response_class=HTMLResponse)
def start_invite(token: str):
    homeowner = _known(token)
    if homeowner is None:
        return HTMLResponse(page_not_found(), status_code=404)
    if homeowner.get("opted_in_at") and homeowner.get("address"):
        return RedirectResponse(f"/d/{token}", status_code=303)
    return HTMLResponse(page_start(homeowner))


@router.get("/api/homeworth/address-suggest")
def address_suggest(request: Request, q: str = Query("", max_length=120)):
    client = ""
    forwarded = (request.headers.get("x-forwarded-for") or "").split(",")[0].strip()
    if forwarded:
        client = forwarded
    elif request.client:
        client = request.client.host or ""
    try:
        results = suggest_addresses(q, client_ip=client)
    except Exception:
        results = []
    return {"ok": True, "results": results}


@router.post("/api/hw/start/parse")
async def start_parse(file: UploadFile = File(...), token: str | None = Form(None)):
    raw = await file.read()
    try:
        parsed = parse_statement_bytes(
            raw,
            filename=file.filename or "",
            content_type=file.content_type or "",
        )
    finally:
        raw = b""
    if token:
        homeowner = _known(token)
        if homeowner:
            parsed.setdefault("email", homeowner.get("email"))
            parsed.setdefault("name", f"{homeowner.get('first_name', '')} {homeowner.get('last_name', '')}".strip())
    return parsed


@router.post("/api/homeworth/visitor-interaction")
async def visitor_interaction(request: Request):
    """Record a real browser interaction and email Zalman. Page loads never call this."""
    try:
        raw = (await request.body()).decode("utf-8", "ignore")
        body = json.loads(raw) if raw else {}
    except Exception:
        body = {}
    if not isinstance(body, dict):
        return JSONResponse({"error": "invalid_body"}, status_code=400)
    schedule_visitor_alert(body, user_agent=request.headers.get("user-agent", ""))
    return {"ok": True}


@router.post("/api/hw/start/complete")
async def start_complete(request: Request):
    try:
        body = await request.json()
    except Exception:
        body = {}
    if not isinstance(body, dict):
        return JSONResponse({"error": "invalid_body"}, status_code=400)
    token = str(body.get("token") or "").strip() or None
    try:
        saved = complete_optin(body, token=token)
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)
    try:
        get_monthly_valuation(
            saved["property_key"],
            saved.get("full_address") or "",
            _provider(),
        )
    except Exception:
        pass
    schedule_instant_alert(saved, "dashboard_open")
    return {
        "ok": True,
        "token": saved["token"],
        "dashboard_path": f"/d/{saved['token']}",
        "homeowner": {
            "email": saved["email"],
            "token": saved["token"],
            "opted_in_at": saved.get("opted_in_at"),
        },
    }


@router.get("/d/{token}", response_class=HTMLResponse)
def dashboard(token: str, src: str | None = None):
    homeowner = _known(token)
    if homeowner is not None and not homeowner.get("opted_in_at") and homeowner.get("scenario") == "prospect":
        return RedirectResponse(f"/start/{token}", status_code=303)
    homeowner, report = _load(token)
    if homeowner is None:
        return HTMLResponse(page_not_found(), status_code=404)
    if report is None:
        return HTMLResponse(page_not_found(), status_code=404)
    if src in {"email", "market_email"}:
        log_engagement(
            token=token,
            property_key=homeowner["property_key"],
            event_type="email_preview_click",
            payload={
                "detail": "Market email button" if src == "market_email" else "Monthly email button",
                "src": src,
            },
        )
    open_detail = "Direct open"
    if src == "email":
        open_detail = "Opened from the monthly email"
    elif src == "market_email":
        open_detail = "Opened from the ZIP market email"
    log_engagement(
        token=token,
        property_key=homeowner["property_key"],
        event_type="dashboard_open",
        payload={"detail": open_detail, "src": src or ""},
    )
    schedule_instant_alert(homeowner, "dashboard_open")
    return HTMLResponse(page_dashboard(report))


@router.get("/api/hw/demo-status")
def demo_status():
    month = _month_label()
    snapshot = cache_snapshot([homeowner["property_key"] for homeowner in HOMEOWNERS])
    homeowners = []
    for homeowner in HOMEOWNERS:
        row = snapshot[homeowner["property_key"]]
        homeowners.append(
            {
                "token": homeowner["token"],
                "name": full_name(homeowner),
                "propertyKey": homeowner["property_key"],
                "cached": row["cached"],
                "pullCount": row["pull_count"],
                "value": row["value"],
                "pulledAt": row["pulled_at"],
            }
        )
    return {
        "month": month_key(),
        "monthLabel": month,
        "homeowners": homeowners,
        "events": _event_view(),
    }


@router.get("/api/hw/report/{token}")
def report_json(token: str):
    homeowner, report = _load(token)
    if homeowner is None or report is None:
        return JSONResponse({"error": "not_found"}, status_code=404)
    return _public_report(report)


@router.post("/api/hw/{token}/scenario")
async def scenario(token: str, request: Request):
    try:
        body = await request.json()
    except Exception:
        body = {}
    if not isinstance(body, dict):
        body = {}
    assumptions = merge_request_assumptions(token, body, assumptions_from_body(body))
    homeowner, report = _load(token, assumptions)
    if homeowner is None or report is None:
        return JSONResponse({"error": "not_found"}, status_code=404)
    log_engagement(
        token=token,
        property_key=homeowner["property_key"],
        event_type="scenario_change",
        payload={"detail": _scenario_detail(report), "assumptions": report["assumptions"]},
    )
    return _public_report(report)


@router.post("/api/hw/{token}/value-feedback")
async def value_feedback(token: str, request: Request):
    """Tune the displayed value. Reads the monthly cache and does not call the provider on a hit."""
    try:
        body = await request.json()
    except Exception:
        body = {}
    if not isinstance(body, dict):
        body = {}
    reset = bool(body.get("reset"))
    vote = "spot_on" if reset else str(body.get("vote") or body.get("valueVote") or "")
    if vote not in VALUE_VOTES:
        return JSONResponse({"error": "unknown_vote"}, status_code=400)
    upgrades = normalize_upgrades(body.get("upgrades"))
    assumptions = assumptions_from_body({**body, "valueVote": vote})
    if vote != "custom":
        assumptions.tuned_value = None
        assumptions.value_vote = vote
    homeowner, report = _load(token, assumptions)
    if homeowner is None or report is None:
        return JSONResponse({"error": "not_found"}, status_code=404)
    shown = report["assumptions"]["tuned_value"]
    if reset:
        clear_value_tune(token)
        homeowner, report = _load(token)
        if homeowner is None or report is None:
            return JSONResponse({"error": "not_found"}, status_code=404)
        shown = report["assumptions"]["tuned_value"]
        log_engagement(
            token=token,
            property_key=homeowner["property_key"],
            event_type="tune_reset",
            intent="spot_on",
            payload={"detail": f"Reset to estimate · {money(shown)}", "vote": "spot_on", "value": shown},
        )
        return _public_report(report)
    if vote == "spot_on":
        clear_value_tune(token)
    else:
        save_value_tune(
            token,
            tuned_value=shown,
            vote=vote,
            upgrades=upgrades,
        )
    homeowner, report = _load(token, assumptions)
    if homeowner is None or report is None:
        return JSONResponse({"error": "not_found"}, status_code=404)
    detail = f"{vote} · {money(shown)}"
    labels = report["tune"].get("upgradeLabels") or []
    if labels:
        detail += " · " + ", ".join(labels)
    log_engagement(
        token=token,
        property_key=homeowner["property_key"],
        event_type="value_feedback",
        intent=vote,
        payload={"detail": detail, "vote": vote, "value": shown, "upgrades": upgrades},
    )
    schedule_instant_alert(homeowner, "value_feedback", vote)
    return _public_report(report)


@router.post("/api/hw/{token}/event")
async def ui_event(token: str, request: Request):
    """Log dashboard interactions. Does not call the valuation provider."""
    homeowner = _known(token)
    if homeowner is None:
        return JSONResponse({"error": "not_found"}, status_code=404)
    try:
        body = await request.json()
    except Exception:
        body = {}
    if not isinstance(body, dict):
        body = {}
    event_type = str(body.get("eventType") or body.get("event_type") or "")
    if event_type not in UI_EVENTS:
        return JSONResponse({"error": "unknown_event"}, status_code=400)
    detail = str(body.get("detail") or event_type)[:180]
    intent = str(body.get("intent") or "")[:64] or None
    log_engagement(
        token=token,
        property_key=homeowner["property_key"],
        event_type=event_type,
        intent=intent,
        payload={"detail": detail},
    )
    schedule_instant_alert(homeowner, event_type, intent)
    return {"ok": True, "eventType": event_type}


@router.post("/api/hw/{token}/cta")
async def cta(token: str, request: Request):
    homeowner = _known(token)
    if homeowner is None:
        return JSONResponse({"error": "not_found"}, status_code=404)
    try:
        body = await request.json()
    except Exception:
        body = {}
    if not isinstance(body, dict):
        body = {}
    intent = str(body.get("intent") or "")
    if intent not in INTENTS:
        return JSONResponse({"error": "unknown_intent"}, status_code=400)
    log_engagement(
        token=token,
        property_key=homeowner["property_key"],
        event_type="cta_click",
        intent=intent,
        payload={"detail": INTENT_DETAIL.get(intent, intent)},
    )
    schedule_instant_alert(homeowner, "cta_click", intent)
    advisor = officer_for_homeowner(homeowner)
    message = cta_message(intent, homeowner["first_name"], advisor.get("first_name") or "Zalman")
    return {"ok": True, "intent": intent, "message": message, "topic": topic_for_cta(intent)}


@router.post("/api/hw/{token}/pmi")
async def pmi_pref(token: str, request: Request):
    homeowner = _known(token)
    if homeowner is None:
        return JSONResponse({"error": "not_found"}, status_code=404)
    try:
        body = await request.json()
    except Exception:
        body = {}
    if not isinstance(body, dict):
        body = {}
    raw = body.get("paysPmi", body.get("pays_pmi"))
    if raw in (True, 1, "1", "yes", "Yes", "true"):
        pays = True
    elif raw in (False, 0, "0", "no", "No", "false"):
        pays = False
    else:
        return JSONResponse({"error": "invalid_pmi_pref"}, status_code=400)
    save_pmi_pref(token, pays)
    log_engagement(
        token=token,
        property_key=homeowner["property_key"],
        event_type="pmi_pref",
        intent="yes" if pays else "no",
        payload={"detail": "Pays PMI" if pays else "Does not pay PMI"},
    )
    homeowner, report = _load(token)
    if report is None:
        return JSONResponse({"error": "not_found"}, status_code=404)
    return {"ok": True, "paysPmi": pays, "pmiCard": report["pmi_card"]}


@router.post("/api/hw/{token}/checkin")
async def checkin(token: str, request: Request):
    homeowner = _known(token)
    if homeowner is None:
        return JSONResponse({"error": "not_found"}, status_code=404)
    try:
        body = await request.json()
    except Exception:
        body = {}
    if not isinstance(body, dict):
        body = {}
    intent = str(body.get("intent") or "").strip()
    if intent not in CHECKIN_INTENTS:
        return JSONResponse({"error": "unknown_intent"}, status_code=400)
    saved = save_checkin(token, intent)
    log_engagement(
        token=token,
        property_key=homeowner["property_key"],
        event_type="checkin",
        intent=intent,
        payload={"detail": CHECKIN_INTENTS[intent]},
    )
    if intent in ACTIONABLE_CHECKINS:
        schedule_instant_alert(homeowner, "checkin", intent)
    return {
        "ok": True,
        "intent": intent,
        "label": CHECKIN_INTENTS[intent],
        "message": checkin_confirmation(intent),
        "ts": saved["ts"],
        "latest": latest_checkin(token),
    }


@router.post("/api/hw/{token}/message")
async def homeowner_message(token: str, request: Request):
    homeowner = _known(token)
    if homeowner is None:
        return JSONResponse({"error": "not_found"}, status_code=404)
    try:
        body = await request.json()
    except Exception:
        body = {}
    if not isinstance(body, dict):
        body = {}
    topic = clean_topic(body.get("topic"))
    note = clean_note(body.get("note") or body.get("message"))
    if not note:
        return JSONResponse({"error": "note_required"}, status_code=400)
    saved = save_homeowner_message(token, topic, note)
    log_engagement(
        token=token,
        property_key=homeowner["property_key"],
        event_type="homeowner_message",
        intent=topic,
        payload={"detail": f"{topic} · {note[:120]}", "topic": topic, "note": note},
    )
    intent = str(body.get("intent") or "message_advisor")
    if intent in INTENTS:
        log_engagement(
            token=token,
            property_key=homeowner["property_key"],
            event_type="cta_click",
            intent=intent,
            payload={"detail": topic},
        )
    dashboard_url = f"{base_url()}/d/{token}"
    schedule_instant_alert(
        homeowner,
        "homeowner_message",
        topic,
        extra={
            "note": note,
            "topic": topic,
            "dashboard_url": dashboard_url,
        },
    )
    advisor = officer_for_homeowner(homeowner)
    first = advisor.get("first_name") or "Zalman"
    return {
        "ok": True,
        "id": saved["id"],
        "topic": topic,
        "message": f"Sent. {first} will follow up.",
        "dashboardUrl": dashboard_url,
    }


@router.post("/api/hw/{token}/share")
async def share_click(token: str):
    homeowner = _known(token)
    if homeowner is None:
        return JSONResponse({"error": "not_found"}, status_code=404)
    share_url = f"{base_url()}/start?ref={token}"
    log_engagement(
        token=token,
        property_key=homeowner["property_key"],
        event_type="share_click",
        payload={"detail": share_url},
    )
    return {"ok": True, "url": share_url}


def _public_report(report: dict) -> dict:
    return {
        "ok": True,
        "cacheHit": report["cache_hit"],
        "month": report["month"],
        "binds": report["binds"],
        "state": report["state"],
        "figures": report["figures"],
        "assumptions": report["assumptions"],
        "history": report["history"],
        "historyKind": report.get("history_kind") or "illustrative",
        "cashout": report["cashout"],
        "purchasing": report["purchasing"],
        "refiCards": report["refi_cards"],
        "tune": report.get("tune") or {},
        "pmiCard": report.get("pmi_card") or {},
    }
