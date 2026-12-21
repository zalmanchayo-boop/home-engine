"""Homeowner equity report. Payments, HELOC tiers, PMI, and market rate come from the engine."""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, datetime

from pmi import pmi_info

import v1
from .amort import add_months, loan_pi, payments_made, project_payoff, walk_balance
from .fmt import money, percent, rate
from .seed import full_address, full_name

SELLING_COST_PCT = 0.06
CLOSING_COST_PCT = 0.02
CLTV_OPTIONS = (0.80, 0.85, 0.90)


@dataclass
class Assumptions:
    extra_monthly: float = 0.0
    cltv: float = 0.80
    draw: float | None = None
    compare_rate: float | None = None
    down_pct: float = 20.0
    tuned_value: float | None = None
    value_vote: str | None = None


def default_assumptions() -> Assumptions:
    return Assumptions()


def assumptions_from_body(body: dict | None) -> Assumptions:
    body = body or {}
    cltv = _as_float(body.get("cltv"), 0.80)
    if not any(abs(cltv - option) < 1e-6 for option in CLTV_OPTIONS):
        cltv = 0.80
    compare = body.get("compareRate", body.get("compare_rate"))
    vote = body.get("valueVote") or body.get("vote")
    if vote not in ("too_low", "spot_on", "too_high", "custom"):
        vote = None
    tuned = body.get("tunedValue", body.get("tuned_value"))
    if vote is None and tuned not in (None, ""):
        vote = "custom"
    return Assumptions(
        extra_monthly=_clamp(_as_float(body.get("extraMonthly", body.get("extra_monthly")), 0.0), 0, 5000),
        cltv=cltv,
        draw=_clamp(_as_float(body.get("draw"), 0.0), 0, 5_000_000) if _has(body, "draw") else None,
        compare_rate=_clamp(_as_float(compare, 6.5), 2.5, 12.0) if compare not in (None, "") else None,
        down_pct=_clamp(_as_float(body.get("downPct", body.get("down_pct")), 20.0), 5, 50),
        tuned_value=_as_float(tuned, 0.0) if tuned not in (None, "") else None,
        value_vote=vote,
    )


def build_report(
    homeowner: dict,
    valuation,
    *,
    cache_hit: bool,
    settings: dict,
    assumptions: Assumptions | None = None,
    as_of: date | None = None,
) -> dict:
    assumptions = assumptions or Assumptions()
    as_of = as_of or date.today()
    first_payment = _parse_date(homeowner["first_payment"])
    term_years = int(homeowner["term_years"])
    term_months = term_years * 12
    made = payments_made(first_payment, as_of, term_months)
    note_rate = float(homeowner["rate"])
    original = float(homeowner["loan_amount"])
    contractual = loan_pi(original, note_rate, term_years, homeowner.get("credit"))

    history = walk_balance(original, note_rate, contractual, made)
    balance = history["balance"]
    base_value = float(valuation.value)
    value = _resolve_value(base_value, assumptions)
    equity = round(value - balance, 2)
    ltv = (balance / value) if value else 0.0

    market_rate = float(settings["national_rate"])
    market_source = settings.get("national_source") or "Market rate on file"
    heloc_rate = float(settings["heloc_rate"])
    compare = market_rate if assumptions.compare_rate is None else float(assumptions.compare_rate)

    baseline = project_payoff(balance, note_rate, contractual, 0)
    with_extra = project_payoff(balance, note_rate, contractual, assumptions.extra_monthly)
    payoff = _payoff_block(as_of, assumptions.extra_monthly, baseline, with_extra, history, original)

    heloc = _heloc_block(
        value=value,
        balance=balance,
        first_pi=contractual,
        heloc_rate=heloc_rate,
        cltv=assumptions.cltv,
        draw=assumptions.draw,
    )
    refi = _refi_block(
        homeowner=homeowner,
        balance=balance,
        value=value,
        note_rate=note_rate,
        contractual=contractual,
        compare=compare,
        market_rate=market_rate,
        market_source=market_source,
        remaining_months=max(term_months - made, 0),
        interest_remaining=baseline["interest_paid"],
    )
    tradeup = _tradeup_block(
        homeowner=homeowner,
        value=value,
        balance=balance,
        compare=compare,
        down_pct=assumptions.down_pct,
    )

    report = {
        "homeowner": {
            "token": homeowner["token"],
            "property_key": homeowner["property_key"],
            "first_name": homeowner["first_name"],
            "last_name": homeowner["last_name"],
            "name": full_name(homeowner),
            "email": homeowner["email"],
            "address": homeowner["address"],
            "full_address": full_address(homeowner),
            "city": homeowner["city"],
            "state": homeowner["state"],
            "zip": homeowner["zip"],
            "neighborhood": homeowner["neighborhood"],
            "beds": homeowner["beds"],
            "baths": homeowner["baths"],
            "sqft": homeowner["sqft"],
            "scenario": homeowner["scenario"],
            "scenario_title": homeowner["scenario_title"],
            "dashboard_lead": homeowner["dashboard_lead"],
            "credit": homeowner.get("credit"),
            "note_rate": note_rate,
            "loan_amount": original,
            "purchase_price": float(homeowner["purchase_price"]),
            "first_payment": homeowner["first_payment"],
        },
        "month": f"{as_of.year:04d}-{as_of.month:02d}",
        "month_label": as_of.strftime("%B %Y"),
        "as_of": as_of.isoformat(),
        "cache_hit": cache_hit,
        "valuation": {
            "value": value,
            "value_low": float(valuation.value_low),
            "value_high": float(valuation.value_high),
            "source": valuation.source,
        },
        "loan": {
            "balance": balance,
            "equity": equity,
            "ltv": round(ltv, 4),
            "monthly_pi": contractual,
            "payments_made": made,
            "principal_paid": history["principal_paid"],
            "interest_paid": history["interest_paid"],
        },
        "payoff": payoff,
        "heloc": heloc,
        "refi": refi,
        "tradeup": tradeup,
        "assumptions": {
            "extra_monthly": assumptions.extra_monthly,
            "cltv": heloc["cltv"],
            "draw": heloc["draw"],
            "compare_rate": compare,
            "down_pct": assumptions.down_pct,
            "market_rate": market_rate,
            "value_vote": assumptions.value_vote or "spot_on",
            "tuned_value": value,
            "base_value": base_value,
        },
    }
    report["binds"] = _binds(report)
    timeline = 100.0
    if payoff["baseline_months"]:
        timeline = round(100.0 * payoff["months"] / payoff["baseline_months"], 2)
    report["state"] = {
        "equityPct": round((equity / value) * 100, 2) if value else 0,
        "principalPctOfLoan": round((history["principal_paid"] / original) * 100, 2) if original else 0,
        "timelinePct": timeline,
        "cltv": heloc["cltv"],
        "drawMax": heloc["draw_max"],
        "extraMonthly": assumptions.extra_monthly,
        "draw": heloc["draw"],
        "compareRate": compare,
        "downPct": assumptions.down_pct,
        "value": value,
        "baseValue": base_value,
        "vote": assumptions.value_vote or "spot_on",
        "valueMin": round(base_value * 0.8),
        "valueMax": round(base_value * 1.2),
        "valueStep": 10000,
    }
    report["figures"] = {
        "value": value,
        "balance": balance,
        "equity": equity,
        "ltv": ltv,
        "monthly_pi": contractual,
        "principal_paid": history["principal_paid"],
        "interest_paid": history["interest_paid"],
        "pmi_removable": refi["pmi"]["removable"],
        "pmi_monthly": refi["pmi"]["current_monthly"],
        "original_pmi_monthly": refi["pmi"]["original_monthly"],
        "monthly_savings_30": refi["monthly_savings_30"],
        "heloc_draw_payment": heloc["draw_payment"],
        "heloc_available_80": next(tier["available"] for tier in heloc["tiers"] if abs(tier["cltv"] - 0.80) < 1e-9),
        "interest_saved": payoff["interest_saved"],
        "months_saved": payoff["months_saved"],
        "tradeup_price": tradeup["price"],
        "tradeup_housing": tradeup["housing"],
        "net_proceeds": tradeup["net_proceeds"],
    }
    return report


def _payoff_block(as_of, extra, baseline, with_extra, history, original) -> dict:
    months_saved = max(baseline["months"] - with_extra["months"], 0)
    interest_saved = round(max(baseline["interest_paid"] - with_extra["interest_paid"], 0), 2)
    return {
        "extra_monthly": extra,
        "baseline_months": baseline["months"],
        "months": with_extra["months"],
        "months_saved": months_saved,
        "baseline_interest": baseline["interest_paid"],
        "interest": with_extra["interest_paid"],
        "interest_saved": interest_saved,
        "baseline_payoff_label": add_months(as_of, baseline["months"]).strftime("%B %Y"),
        "payoff_label": add_months(as_of, with_extra["months"]).strftime("%B %Y"),
        "principal_paid": history["principal_paid"],
        "interest_paid": history["interest_paid"],
        "original": original,
        "principal_share": (history["principal_paid"] / original) if original else 0,
    }


def _heloc_block(*, value, balance, first_pi, heloc_rate, cltv, draw) -> dict:
    priced = v1.heloc_calc(
        {"value": value, "balance": balance, "firstPayment": first_pi},
        heloc_rate,
    )
    tiers = priced["tiers"]
    selected = min(tiers, key=lambda tier: abs(float(tier["cltv"]) - float(cltv)))
    draw_max = float(selected["available"])
    if draw is None:
        chosen = _default_draw(draw_max)
    else:
        chosen = min(max(float(draw), 0.0), draw_max)
    payment = _draw_payment(value, balance, first_pi, chosen, heloc_rate)
    return {
        "rate": heloc_rate,
        "cltv": float(selected["cltv"]),
        "draw": chosen,
        "draw_max": draw_max,
        "draw_payment": payment,
        "first_pi": first_pi,
        "combined": round(first_pi + payment, 2),
        "tiers": tiers,
        "equity": priced["equity"],
    }


def _draw_payment(value, balance, first_pi, draw, heloc_rate) -> float:
    """Interest-only payment for a chosen draw, read from ``heloc_calc``.

    ``heloc_calc`` only prices a specific draw when income is present. The income
    figure is a calculation switch, not a homeowner fact, and its DTI is ignored.
    """
    if draw <= 0:
        return 0.0
    priced = v1.heloc_calc(
        {
            "value": value,
            "balance": balance,
            "firstPayment": first_pi,
            "draw": draw,
            "income": 1,
            "debts": 0,
        },
        heloc_rate,
    )
    return float(priced["drawPayment"])


def _default_draw(draw_max: float) -> float:
    if draw_max < 500:
        return 0.0
    target = min(50_000.0, draw_max)
    return float(int(target // 500) * 500)


def _refi_block(
    *,
    homeowner,
    balance,
    value,
    note_rate,
    contractual,
    compare,
    market_rate,
    market_source,
    remaining_months,
    interest_remaining,
) -> dict:
    credit = homeowner.get("credit")
    new_pi_30 = loan_pi(balance, compare, 30, credit) if balance > 0 else 0.0
    same_years = max(remaining_months, 1) / 12.0
    new_pi_same = float(v1.pmt(balance, compare, same_years)) if balance > 0 else 0.0
    savings_30 = round(contractual - new_pi_30, 2)
    savings_same = round(contractual - new_pi_same, 2)
    closing = round(balance * CLOSING_COST_PCT, 2)
    break_even = math.ceil(closing / savings_30) if savings_30 > 1 else None
    new_interest = project_payoff(balance, compare, new_pi_30, 0, 360)["interest_paid"] if balance > 0 else 0.0

    current_pmi = pmi_info(balance, value, credit)
    original_pmi = pmi_info(float(homeowner["loan_amount"]), float(homeowner["purchase_price"]), credit)
    ltv = (balance / value) if value else 0.0
    removable = ltv <= 0.80 + 1e-9
    pmi_note = _pmi_note(ltv, removable, current_pmi, original_pmi)
    refi_note = _refi_note(compare, savings_30, new_interest, interest_remaining, break_even)

    return {
        "current_rate": note_rate,
        "compare_rate": compare,
        "market_rate": market_rate,
        "market_source": market_source,
        "rate_adjusted": abs(compare - market_rate) > 0.001,
        "current_pi": contractual,
        "new_pi_30": new_pi_30,
        "monthly_savings_30": savings_30,
        "new_pi_same_term": new_pi_same,
        "monthly_savings_same_term": savings_same,
        "closing_cost_pct": CLOSING_COST_PCT,
        "closing_cost": closing,
        "break_even_months": break_even,
        "interest_remaining": interest_remaining,
        "interest_new_30": new_interest,
        "note": refi_note,
        "pmi": {
            "current_ltv": ltv,
            "threshold": 0.80,
            "removable": removable,
            "current_monthly": round(float(current_pmi["pmiMonthly"]), 2),
            "current_rate_pct": float(current_pmi["pmiRatePct"]),
            "original_ltv": float(homeowner["loan_amount"]) / float(homeowner["purchase_price"]),
            "original_monthly": round(float(original_pmi["pmiMonthly"]), 2),
            "original_rate_pct": float(original_pmi["pmiRatePct"]),
            "bucket": current_pmi["pmiBucket"],
            "note": pmi_note,
        },
    }


def _pmi_note(ltv, removable, current_pmi, original_pmi) -> str:
    ltv_label = percent(ltv)
    if original_pmi["pmiRatePct"] <= 0 and removable:
        return (
            f"Estimated loan-to-value is {ltv_label}. This illustration started at or under 80%, "
            "so monthly mortgage insurance is not included."
        )
    if removable:
        return (
            f"Estimated loan-to-value is {ltv_label}, at or under the 80% threshold. "
            "If mortgage insurance is still being collected, removal may be worth asking the servicer about. "
            "This is an illustration, not a servicer decision."
        )
    monthly = money(current_pmi["pmiMonthly"])
    return (
        f"Estimated loan-to-value is {ltv_label}, still above 80%. Illustrated mortgage insurance is "
        f"about {monthly} per month using a published conventional borrower-paid rate grid."
    )


def _refi_note(compare, savings_30, new_interest, interest_remaining, break_even) -> str:
    rate_label = rate(compare)
    if savings_30 > 25:
        sentence = (
            f"At {rate_label}, a new 30-year illustration is about {money(savings_30)} less in "
            "principal and interest each month than the current loan."
        )
        if break_even:
            sentence += f" Illustrated closing costs of 2% would take about {break_even} months of that difference to offset."
        if new_interest > interest_remaining + 500:
            sentence += " Restarting at 30 years can also raise total interest."
        return sentence + " This is an estimate, not a credit decision."
    if savings_30 > 0:
        return (
            f"At {rate_label}, the illustrated monthly difference is small. Closing costs could offset it. "
            "This is an estimate, not a credit decision."
        )
    return (
        f"At {rate_label}, a new 30-year principal and interest payment is not lower than the current loan. "
        "This is an estimate, not a credit decision."
    )


def _tradeup_block(*, homeowner, value, balance, compare, down_pct) -> dict:
    selling = round(value * SELLING_COST_PCT, 2)
    net = round(value - selling - balance, 2)
    fraction = down_pct / 100.0
    if net <= 1000 or fraction <= 0:
        return {
            "selling_cost_pct": SELLING_COST_PCT,
            "selling_cost": selling,
            "net_proceeds": net,
            "down_pct": down_pct,
            "price": 0.0,
            "housing": 0.0,
            "pi": 0.0,
            "pmi": 0.0,
            "tax": 0.0,
            "ins": 0.0,
            "note": (
                "After the illustrated 6% selling cost and loan payoff, estimated net proceeds "
                "do not cover a down payment in this snapshot."
            ),
        }
    price = net / fraction
    costs = v1.estimate_costs(price, homeowner.get("state") or "", homeowner.get("zip") or "")
    bought = v1.buy_calc(
        {
            "price": price,
            "down": net,
            "rate": compare,
            "term": 30,
            "taxAnnual": costs["taxAnnual"],
            "insuranceAnnual": costs["insuranceAnnual"],
            "hoaMonthly": 0,
            "pmiCredit": homeowner.get("credit"),
        }
    )
    note = (
        f"If estimated net proceeds of {money(net)} were the down payment at {down_pct:.0f}%, "
        f"the illustrated next-home price is about {money(price)}."
    )
    if price < value:
        note += " That price is below the current estimated value because selling costs and the loan payoff use most of the equity."
    note += " Taxes and insurance are area estimates and can be edited in a full application. This is an illustration."
    return {
        "selling_cost_pct": SELLING_COST_PCT,
        "selling_cost": selling,
        "net_proceeds": net,
        "down_pct": down_pct,
        "price": round(price, 2),
        "housing": float(bought["housing"]),
        "pi": float(bought["pi"]),
        "pmi": float(bought["pmi"]),
        "tax": float(bought["tax"]),
        "ins": float(bought["ins"]),
        "tax_note": costs["taxNote"],
        "note": note,
    }


def _binds(report: dict) -> dict[str, str]:
    loan = report["loan"]
    val = report["valuation"]
    payoff = report["payoff"]
    heloc = report["heloc"]
    refi = report["refi"]
    pmi = refi["pmi"]
    trade = report["tradeup"]
    equity_pct = (loan["equity"] / val["value"]) if val["value"] else 0
    tiers = {round(tier["cltv"], 2): tier for tier in heloc["tiers"]}

    def tier_money(cltv: float, field: str) -> str:
        tier = tiers.get(round(cltv, 2))
        if not tier:
            return "—"
        return money(tier[field])

    savings = refi["monthly_savings_30"]
    same = refi["monthly_savings_same_term"]
    return {
        "value": money(val["value"]),
        "valueRange": f"{money(val['value_low'])} – {money(val['value_high'])}",
        "balance": money(loan["balance"]),
        "equity": money(loan["equity"]),
        "ltv": percent(loan["ltv"]),
        "equityPct": percent(equity_pct, 0),
        "rateTerm": f"{rate(report['homeowner']['note_rate'])} · {report['homeowner']['first_payment'][:4]} start",
        "principalPaid": money(payoff["principal_paid"]),
        "interestPaid": money(payoff["interest_paid"]),
        "payoffMonths": f"{payoff['months']} months",
        "payoffWhen": payoff["payoff_label"],
        "baselineWhen": payoff["baseline_payoff_label"],
        "monthsSaved": f"{payoff['months_saved']} months" if payoff["months_saved"] else "No change yet",
        "interestSaved": money(payoff["interest_saved"]) if payoff["interest_saved"] else "$0",
        "extraLabel": money(payoff["extra_monthly"]),
        "drawPayment": money(heloc["draw_payment"]),
        "drawAmount": money(heloc["draw"]),
        "combined": money(heloc["combined"]),
        "firstPi": money(heloc["first_pi"]),
        "helocRate": rate(heloc["rate"]),
        "drawMaxLabel": money(heloc["draw_max"]),
        "tier80avail": tier_money(0.80, "available"),
        "tier80io": tier_money(0.80, "ioPayment"),
        "tier85avail": tier_money(0.85, "available"),
        "tier85io": tier_money(0.85, "ioPayment"),
        "tier90avail": tier_money(0.90, "available"),
        "tier90io": tier_money(0.90, "ioPayment"),
        "currentRate": rate(refi["current_rate"]),
        "compareRate": rate(refi["compare_rate"]),
        "currentPi": money(refi["current_pi"]),
        "newPi30": money(refi["new_pi_30"]),
        "save30": _signed_monthly(savings),
        "newPiSame": money(refi["new_pi_same_term"]),
        "saveSame": _signed_monthly(same),
        "closingCost": money(refi["closing_cost"]),
        "breakEven": f"{refi['break_even_months']} months" if refi["break_even_months"] else "—",
        "refiNote": refi["note"],
        "marketSource": refi["market_source"],
        "pmiLtv": percent(pmi["current_ltv"]),
        "pmiNote": pmi["note"],
        "pmiMonthly": money(pmi["current_monthly"]),
        "pmiOriginal": money(pmi["original_monthly"]),
        "netProceeds": money(trade["net_proceeds"]),
        "sellingCost": money(trade["selling_cost"]),
        "nextPrice": money(trade["price"]) if trade["price"] else "—",
        "nextHousing": money(trade["housing"]) if trade["price"] else "—",
        "nextPi": money(trade["pi"]) if trade["price"] else "—",
        "nextPmi": money(trade["pmi"]) if trade["price"] else "—",
        "downLabel": f"{trade['down_pct']:.0f}%",
        "tradeNote": trade["note"],
        "refiChip": _refi_chip(savings),
        "pmiChip": _pmi_chip(pmi),
        "yours": f"{round(equity_pct * 100)}% Yours" if val["value"] else "0% Yours",
        "pace": _pace_label(payoff["months_saved"]),
        "interestBadge": f"{money(payoff['interest_saved'])} interest saved",
        "verdict": _verdict(report["homeowner"]["note_rate"], refi),
        "keepRate": f"Keep your {rate(report['homeowner']['note_rate'])} rate",
        "helocAvail": money(heloc["draw_max"]),
    }


def _resolve_value(base: float, assumptions: Assumptions) -> float:
    """Homeowner tune on top of the cached AVM. Does not request a new valuation."""
    vote = assumptions.value_vote
    if vote == "too_low":
        return float(round(base * 1.05))
    if vote == "too_high":
        return float(round(base * 0.95))
    if vote in (None, "spot_on") and assumptions.tuned_value is None:
        return float(base)
    if vote == "spot_on":
        return float(base)
    if assumptions.tuned_value is not None:
        return float(round(_clamp(float(assumptions.tuned_value), base * 0.7, base * 1.4)))
    return float(base)


def _pace_label(months: int) -> str:
    if months <= 0:
        return "On schedule"
    years, mos = divmod(int(months), 12)
    bits = []
    if years:
        bits.append(f"{years} yr" if years == 1 else f"{years} yrs")
    if mos:
        bits.append(f"{mos} mo" if mos == 1 else f"{mos} mos")
    return " ".join(bits) + " faster"


def _verdict(note_rate: float, refi: dict) -> str:
    pmi = refi["pmi"]
    savings = refi["monthly_savings_30"]
    if pmi["original_monthly"] > 0 and pmi["removable"]:
        return "PMI Ready to Drop"
    if savings > 25:
        return f"Potential Savings: ~{money(savings)}/mo"
    if savings <= 0:
        return f"Your {rate(note_rate)} Rate Wins — Keep It"
    return "Rate is close"


def _refi_chip(savings: float) -> str:
    if savings > 25:
        return "Lower illustrated payment"
    if savings > 0:
        return "Small illustrated difference"
    return "Current rate is lower"


def _pmi_chip(pmi: dict) -> str:
    if pmi["removable"] and pmi["original_monthly"] > 0:
        return "At or under 80%"
    if pmi["removable"]:
        return "No PMI in this illustration"
    return "Above 80%"


def _signed_monthly(delta: float) -> str:
    if delta > 0.5:
        return f"{money(delta)} lower"
    if delta < -0.5:
        return f"{money(abs(delta))} higher"
    return "About the same"


def _parse_date(value: str) -> date:
    return datetime.strptime(value, "%Y-%m-%d").date()


def _as_float(value, default: float) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return float(default)


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _has(body: dict, key: str) -> bool:
    return key in body and body.get(key) not in (None, "")
