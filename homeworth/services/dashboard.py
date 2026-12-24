"""Homeowner dashboard extras: persisted tunes, PMI card, check-ins, messages, referrals."""
from __future__ import annotations

from typing import Any

from ..fmt import money, percent
from ..report import Assumptions
from ..store import get_pmi_pref, get_value_tune

UPGRADE_OPTIONS = (
    ("kitchen", "Kitchen"),
    ("bath", "Bath"),
    ("roof", "Roof"),
    ("floors_paint", "Floors/Paint"),
    ("addition", "Addition"),
)
UPGRADE_IDS = {item[0] for item in UPGRADE_OPTIONS}
UPGRADE_LABELS = {item[0]: item[1] for item in UPGRADE_OPTIONS}

CHECKIN_INTENTS = {
    "checking_in": "Just checking in",
    "lower_payment": "Lower my payment",
    "tap_equity": "Tap equity / HELOC",
    "thinking_moving": "Thinking of moving",
    "buy_another": "Buy another property",
}
ACTIONABLE_CHECKINS = {key for key in CHECKIN_INTENTS if key != "checking_in"}

MESSAGE_TOPICS = ("PMI", "HELOC", "Refi", "Tuned Value", "Market", "General")
CTA_TOPICS = {
    "drop_pmi": "PMI",
    "explore_heloc": "HELOC",
    "ask_cashout": "HELOC",
    "check_refi": "Refi",
    "ask_refi": "Refi",
    "expert_review": "Tuned Value",
    "ask_question": "General",
    "message_advisor": "General",
    "ask_purchase": "General",
    "ask_invest": "General",
    "ask_rent_buy": "General",
    "ask_sell": "General",
    "ask_market": "Market",
}


def normalize_upgrades(raw: Any) -> list[str]:
    if raw in (None, ""):
        return []
    if isinstance(raw, str):
        items = [part.strip() for part in raw.split(",")]
    elif isinstance(raw, (list, tuple)):
        items = list(raw)
    else:
        return []
    out: list[str] = []
    for item in items:
        key = str(item or "").strip().lower().replace(" ", "_").replace("/", "_")
        if key == "floors_paint" or key == "floorspaint":
            key = "floors_paint"
        label = UPGRADE_LABELS.get(key)
        if not label:
            # Accept the display label too.
            for option_id, option_label in UPGRADE_OPTIONS:
                if str(item or "").strip().lower() == option_label.lower():
                    key = option_id
                    label = option_label
                    break
        if label and key not in out:
            out.append(key)
    return out


def upgrade_labels(ids: list[str] | None) -> list[str]:
    return [UPGRADE_LABELS[item] for item in (ids or []) if item in UPGRADE_LABELS]


def persisted_assumptions(token: str, current: Assumptions | None = None) -> Assumptions:
    assumptions = current or Assumptions()
    saved = get_value_tune(token)
    if not saved:
        return assumptions
    vote = saved.get("vote")
    if vote == "custom" and saved.get("tuned_value") is not None:
        assumptions.value_vote = "custom"
        assumptions.tuned_value = float(saved["tuned_value"])
    elif vote in {"too_low", "too_high", "spot_on"}:
        assumptions.value_vote = vote
        assumptions.tuned_value = None
    return assumptions


def merge_request_assumptions(token: str, body: dict | None, parsed: Assumptions) -> Assumptions:
    body = body or {}
    has_tune = any(key in body for key in ("tunedValue", "tuned_value", "valueVote", "vote", "reset"))
    if has_tune:
        return parsed
    return persisted_assumptions(token, parsed)


def tune_state(token: str, report: dict) -> dict[str, Any]:
    saved = get_value_tune(token)
    upgrades = (saved or {}).get("upgrades") or []
    active = bool(saved and saved.get("vote") not in (None, "", "spot_on"))
    return {
        "active": active,
        "vote": (saved or {}).get("vote"),
        "value": report["assumptions"]["tuned_value"],
        "baseValue": report["assumptions"]["base_value"],
        "upgrades": upgrades,
        "upgradeLabels": upgrade_labels(upgrades),
    }


def build_pmi_card(report: dict, pays_pmi: bool | None = None) -> dict[str, Any]:
    loan = report["loan"]
    pmi = report["refi"]["pmi"]
    value = float(report["valuation"]["value"] or 0)
    balance = float(loan["balance"] or 0)
    ltv = float(loan["ltv"] or 0)
    original_monthly = float(pmi.get("original_monthly") or 0)
    current_monthly = float(pmi.get("current_monthly") or 0)
    relevant = original_monthly > 0 or current_monthly > 0 or ltv > 0.80 + 1e-9 or pays_pmi is True
    visible = relevant and pays_pmi is not False
    gap = max(balance - (0.80 * value), 0.0) if value else 0.0
    savings = original_monthly if original_monthly > 0 else current_monthly
    if ltv <= 0.80 + 1e-9:
        mode = "ready"
        headline = "PMI may be ready to drop"
        if savings > 0:
            copy = (
                f"Estimated loan-to-value is {percent(ltv)}, at or under 80%. "
                f"If mortgage insurance is still being collected, about {money(savings)} a month "
                "may be worth asking the servicer about. This is an illustration, not a servicer decision."
            )
        else:
            copy = (
                f"Estimated loan-to-value is {percent(ltv)}, at or under 80%. "
                "If you pay mortgage insurance, removal may be worth asking about. "
                "This is an illustration, not a servicer decision."
            )
    else:
        mode = "approaching"
        headline = "How close you are to 80% LTV"
        copy = (
            f"Estimated loan-to-value is {percent(ltv)}. "
            f"About {money(gap)} more principal would bring this illustration to 80%. "
            "This is an estimate, not a servicer decision."
        )
        if current_monthly > 0:
            copy = (
                f"Estimated loan-to-value is {percent(ltv)}. Illustrated mortgage insurance is about "
                f"{money(current_monthly)} a month. About {money(gap)} more principal would bring this "
                "illustration to 80%. This is an estimate, not a servicer decision."
            )
    return {
        "visible": visible,
        "relevant": relevant,
        "mode": mode,
        "headline": headline,
        "copy": copy,
        "ltv": ltv,
        "ltvLabel": percent(ltv),
        "gap": round(gap, 2),
        "gapLabel": money(gap),
        "savings": round(savings, 2),
        "savingsLabel": money(savings) if savings else "",
        "paysPmi": pays_pmi,
        "askPays": True,
    }


def decorate_report(homeowner: dict, report: dict) -> dict:
    token = homeowner["token"]
    report["tune"] = tune_state(token, report)
    report["pmi_card"] = build_pmi_card(report, get_pmi_pref(token))
    return report


def checkin_confirmation(intent: str) -> str:
    if intent == "checking_in":
        return "Thanks for checking in."
    return "Thanks. This is saved, and Zalman can follow up."


def topic_for_cta(intent: str | None) -> str:
    return CTA_TOPICS.get(str(intent or ""), "General")


def clean_topic(value: Any) -> str:
    text = str(value or "").strip()
    for topic in MESSAGE_TOPICS:
        if text.lower() == topic.lower():
            return topic
    return "General"


def clean_note(value: Any) -> str:
    return " ".join(str(value or "").split())[:1000]
