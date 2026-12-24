"""Homeowner equity report. Payments, HELOC tiers, PMI, and market rate come from the engine."""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, datetime

from pmi import pmi_info

import v1
from .amort import add_months, loan_pi, monthly_interest, payments_made, project_payoff, remaining_term_months, walk_balance
from .fmt import compact_money, money, percent, rate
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
    first_payment = _parse_date(homeowner.get("first_payment"))
    purchase_date = _parse_date(homeowner.get("purchase_date"))
    purchase_price = _optional_float(homeowner.get("purchase_price"))
    term_years = int(homeowner.get("term_years") or 30)
    term_months = term_years * 12
    note_rate = float(homeowner.get("rate") or 6.5)
    original = float(homeowner.get("loan_amount") or 0)
    stored_balance = _optional_float(homeowner.get("mortgage_balance"))
    stored_pi = _optional_float(homeowner.get("monthly_pi"))
    stored_remaining = homeowner.get("remaining_months")
    try:
        stored_remaining = int(stored_remaining) if stored_remaining not in (None, "") else None
    except (TypeError, ValueError):
        stored_remaining = None

    made = payments_made(first_payment, as_of, term_months) if first_payment else 0
    contractual = loan_pi(original, note_rate, term_years, homeowner.get("credit")) if original > 0 else 0.0
    history = walk_balance(original, note_rate, contractual, made) if original > 0 and contractual > 0 else {
        "balance": original,
        "interest_paid": 0.0,
        "months": 0,
        "principal_paid": 0.0,
    }
    balance = history["balance"]
    remaining_override = None

    if stored_pi and stored_pi > 0:
        current = stored_balance if stored_balance and stored_balance > 0 else (balance or original)
        if current > 0 and stored_pi > monthly_interest(current, note_rate):
            derived = remaining_term_months(current, note_rate, stored_pi)
            if derived:
                contractual = stored_pi
                balance = current
                remaining_override = derived
                if original <= 0:
                    original = current
                history = {
                    "balance": balance,
                    "interest_paid": 0.0,
                    "months": made,
                    "principal_paid": round(max(original - balance, 0.0), 2) if original else 0.0,
                }
    elif stored_balance and stored_balance > 0:
        balance = stored_balance
        if original <= 0:
            original = stored_balance
        if contractual <= 0 and original > 0:
            contractual = loan_pi(original, note_rate, term_years, homeowner.get("credit"))
        history = {
            "balance": balance,
            "interest_paid": history.get("interest_paid") or 0.0,
            "months": made,
            "principal_paid": round(max(original - balance, 0.0), 2) if original else 0.0,
        }
        if stored_remaining and stored_remaining > 0:
            remaining_override = stored_remaining

    if remaining_override is None and stored_remaining and stored_remaining > 0 and stored_pi:
        remaining_override = stored_remaining

    base_value = float(valuation.value)
    value = _resolve_value(base_value, assumptions)
    equity = round(value - balance, 2)
    ltv = (balance / value) if value else 0.0

    market_rate = float(settings["national_rate"])
    market_source = settings.get("national_source") or "Market rate on file"
    market_asof = str(settings.get("national_asof") or "")[:10]
    heloc_rate = float(settings["heloc_rate"])
    compare = market_rate if assumptions.compare_rate is None else float(assumptions.compare_rate)
    rate_15 = _optional_float(settings.get("rate_15"))
    rate_arm = _optional_float(settings.get("rate_arm"))
    if rate_15 is None:
        rate_15 = max(compare - 0.25, 2.5)
    if rate_arm is None:
        rate_arm = max(compare - 0.50, 2.5)

    baseline = project_payoff(balance, note_rate, contractual, 0)
    with_extra = project_payoff(balance, note_rate, contractual, assumptions.extra_monthly)
    payoff = _payoff_block(as_of, assumptions.extra_monthly, baseline, with_extra, history, original)
    remaining_months = remaining_override if remaining_override else max(term_months - made, 0)
    if remaining_override:
        remaining_months = int(baseline["months"] or remaining_override)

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
        remaining_months=remaining_months,
        interest_remaining=baseline["interest_paid"],
        market_asof=market_asof,
    )
    tradeup = _tradeup_block(
        homeowner=homeowner,
        value=value,
        balance=balance,
        compare=compare,
        down_pct=assumptions.down_pct,
    )
    snapshots = []
    try:
        from .store import list_avm_snapshots

        snapshots = list_avm_snapshots(homeowner.get("property_key") or "")
    except Exception:
        snapshots = []
    value_history, history_kind = _value_history(
        purchase_price=purchase_price,
        purchase_date=purchase_date,
        current_value=value,
        as_of=as_of,
        snapshots=snapshots,
    )
    history_label = (
        "Tracked monthly estimates"
        if history_kind == "tracked"
        else "Illustrative path from purchase to today"
    )
    purchasing = _purchasing_block(
        tradeup=tradeup,
        heloc_available=next(tier["available"] for tier in heloc["tiers"] if abs(tier["cltv"] - 0.80) < 1e-9),
        equity=equity,
    )
    cashout = _cashout_block(
        equity=equity,
        heloc_available=next(tier["available"] for tier in heloc["tiers"] if abs(tier["cltv"] - 0.80) < 1e-9),
        note_rate=note_rate,
    )
    refi_cards = _refi_cards(
        balance=balance,
        note_rate=note_rate,
        contractual=contractual,
        compare=compare,
        remaining_months=remaining_months,
        heloc_available=cashout["available"],
        pmi=refi["pmi"],
        credit=homeowner.get("credit"),
        rate_15=rate_15,
        rate_arm=rate_arm,
        market_asof=market_asof,
        arm_source=str(settings.get("arm_source") or ""),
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
            "loan_officer_id": homeowner.get("loan_officer_id"),
            "phone": homeowner.get("phone") or "",
            "id": homeowner.get("id"),
            "note_rate": note_rate,
            "loan_amount": original,
            "purchase_price": purchase_price,
            "purchase_date": homeowner.get("purchase_date"),
            "first_payment": homeowner.get("first_payment"),
            "monthly_pi": contractual,
            "remaining_months": remaining_months,
            "escrow_monthly": homeowner.get("escrow_monthly"),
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
        "history": value_history,
        "history_kind": history_kind,
        "history_label": history_label,
        "purchasing": purchasing,
        "cashout": cashout,
        "refi_cards": refi_cards,
        "assumptions": {
            "extra_monthly": assumptions.extra_monthly,
            "cltv": heloc["cltv"],
            "draw": heloc["draw"],
            "compare_rate": compare,
            "down_pct": assumptions.down_pct,
            "market_rate": market_rate,
            "rate_15": rate_15,
            "rate_arm": rate_arm,
            "market_asof": market_asof,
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
        "valueMin": int(round(base_value * 0.85 / (5000 if base_value < 1_500_000 else 10000)) * (5000 if base_value < 1_500_000 else 10000)),
        "valueMax": int(round(base_value * 1.15 / (5000 if base_value < 1_500_000 else 10000)) * (5000 if base_value < 1_500_000 else 10000)),
        "valueStep": 5000 if base_value < 1_500_000 else 10000,
        "valueLow": float(valuation.value_low),
        "valueHigh": float(valuation.value_high),
        "gainPct": round(((value - purchase_price) / purchase_price) * 100, 1)
        if purchase_price
        else None,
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
        "cashout_available": cashout["available"],
        "buy_home": purchasing["buy_home"],
        "buy_invest": purchasing["buy_invest"],
        "rent_buy": purchasing["rent_buy"],
        "sell_cash": purchasing["sell_cash"],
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
    market_asof="",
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
    purchase_price = _optional_float(homeowner.get("purchase_price")) or 0.0
    original_loan = float(homeowner.get("loan_amount") or 0)
    original_pmi = pmi_info(original_loan, purchase_price, credit) if purchase_price > 0 else {
        "pmiMonthly": 0.0,
        "pmiRatePct": 0.0,
        "pmiBucket": current_pmi.get("pmiBucket") if isinstance(current_pmi, dict) else None,
    }
    ltv = (balance / value) if value else 0.0
    removable = ltv <= 0.80 + 1e-9
    pmi_note = _pmi_note(ltv, removable, current_pmi, original_pmi)
    refi_note = _refi_note(compare, savings_30, new_interest, interest_remaining, break_even)

    return {
        "current_rate": note_rate,
        "compare_rate": compare,
        "market_rate": market_rate,
        "market_source": market_source,
        "market_asof": market_asof,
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
            "original_ltv": (original_loan / purchase_price) if purchase_price else 0.0,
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
        "rateTerm": _rate_term_label(report),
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
        "marketAsOf": _market_asof_label(refi),
        "rate15": rate(report["assumptions"].get("rate_15") or 0),
        "rateArm": rate(report["assumptions"].get("rate_arm") or 0),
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
        "gainBadge": _gain_badge(report),
        "purchaseYear": str(report["homeowner"].get("purchase_date") or "")[:4],
        "zipPulse": (report.get("pulse") or {}).get("headline") or _zip_pulse(report["homeowner"]["zip"]),
        "zipCode": report["homeowner"]["zip"],
        "buyHome": compact_money(report["purchasing"]["buy_home"]),
        "buyInvest": compact_money(report["purchasing"]["buy_invest"]),
        "rentBuy": compact_money(report["purchasing"]["rent_buy"]),
        "sellCash": compact_money(report["purchasing"]["sell_cash"]),
        "buyHomeFull": money(report["purchasing"]["buy_home"]),
        "buyInvestFull": money(report["purchasing"]["buy_invest"]),
        "rentBuyFull": money(report["purchasing"]["rent_buy"]),
        "sellCashFull": money(report["purchasing"]["sell_cash"]),
        "refiTitle": report["refi_cards"]["title"],
        "refi1Label": report["refi_cards"]["cards"][0]["label"],
        "refi1Amount": report["refi_cards"]["cards"][0]["amount"],
        "refi1Rate": report["refi_cards"]["cards"][0]["rate"],
        "refi1Note": report["refi_cards"]["cards"][0]["note"],
        "refi1BreakEven": report["refi_cards"]["cards"][0].get("break_even") or "",
        "refi2Label": report["refi_cards"]["cards"][1]["label"],
        "refi2Amount": report["refi_cards"]["cards"][1]["amount"],
        "refi2Rate": report["refi_cards"]["cards"][1]["rate"],
        "refi2Note": report["refi_cards"]["cards"][1]["note"],
        "refi2BreakEven": report["refi_cards"]["cards"][1].get("break_even") or "",
        "refi3Label": report["refi_cards"]["cards"][2]["label"],
        "refi3Amount": report["refi_cards"]["cards"][2]["amount"],
        "refi3Rate": report["refi_cards"]["cards"][2]["rate"],
        "refi3Note": report["refi_cards"]["cards"][2]["note"],
        "refi3BreakEven": report["refi_cards"]["cards"][2].get("break_even") or "",
        "cashAvail": money(report["cashout"]["available"]),
        "cashLead": report["cashout"]["lead"],
        "tuneUse": f"Use {money(val['value'])}",
        "lowRange": money(val["value_low"]),
        "highRange": money(val["value_high"]),
        "principalShare": percent(payoff["principal_share"], 0),
        "paymentsMade": str(report["loan"]["payments_made"]),
        "originalLoan": money(report["homeowner"]["loan_amount"]),
        "purchasePrice": money(report["homeowner"]["purchase_price"]) if report["homeowner"].get("purchase_price") else "—",
        "monthlyPi": money(report["loan"]["monthly_pi"]),
    }


def _gain_badge(report: dict) -> str:
    purchase = _optional_float(report["homeowner"].get("purchase_price")) or 0
    value = float(report["valuation"]["value"] or 0)
    year = str(report["homeowner"].get("purchase_date") or "")[:4]
    if purchase <= 0:
        return ""
    pct = round(((value - purchase) / purchase) * 100)
    arrow = "▲" if pct >= 0 else "▼"
    sign = "+" if pct >= 0 else ""
    if year:
        return f"{arrow} {sign}{pct}% since purchased in {year}"
    return f"{arrow} {sign}{pct}% since purchase"


def _rate_term_label(report: dict) -> str:
    note = rate(report["homeowner"]["note_rate"])
    remaining = report["homeowner"].get("remaining_months") or report["payoff"].get("baseline_months")
    first = str(report["homeowner"].get("first_payment") or "")
    if report["homeowner"].get("monthly_pi") and remaining:
        return f"{note} · {int(remaining)} months left"
    if first:
        return f"{note} · {first[:4]} start"
    return note


def _market_asof_label(refi: dict) -> str:
    as_of = str(refi.get("market_asof") or "")[:10]
    source = refi.get("market_source") or "Freddie Mac PMMS"
    if as_of:
        try:
            pretty = datetime.strptime(as_of, "%Y-%m-%d").strftime("%b %-d, %Y")
        except ValueError:
            pretty = as_of
        return f"Benchmark rates as of {pretty}. {source}."
    return source


def _zip_pulse(zip_code: str) -> str:
    return f"{zip_code} market snapshot"


def _month_point(year_month: str, value: float) -> dict:
    year, month = str(year_month).split("-")[:2]
    stamp = date(int(year), int(month), 1)
    return {
        "t": f"{stamp.year:04d}-{stamp.month:02d}",
        "label": stamp.strftime("%b %Y"),
        "value": round(float(value)),
    }


def _tracked_history(
    *,
    purchase_price: float | None,
    purchase_date: date | None,
    current_value: float,
    as_of: date,
    snapshots: list[dict],
) -> list[dict] | None:
    points: list[dict] = []
    seen: set[str] = set()
    real = [
        row
        for row in snapshots or []
        if row.get("snapshot_month") and float(row.get("estimated_value") or 0) > 0
    ]
    use_tracked = len(real) >= 2 or (bool(purchase_price and purchase_price > 0) and len(real) >= 1)
    if not use_tracked:
        return None
    if purchase_price and purchase_price > 0 and purchase_date is not None:
        stamp = purchase_date.replace(day=1)
        key = f"{stamp.year:04d}-{stamp.month:02d}"
        points.append(
            {
                "t": key,
                "label": stamp.strftime("%b %Y"),
                "value": round(purchase_price),
            }
        )
        seen.add(key)
    for row in real:
        key = str(row["snapshot_month"])
        point = _month_point(key, float(row["estimated_value"]))
        if key in seen:
            points = [point if item["t"] == key else item for item in points]
        else:
            points.append(point)
            seen.add(key)
    current_key = f"{as_of.year:04d}-{as_of.month:02d}"
    current_point = _month_point(current_key, current_value)
    if current_key in seen:
        points = [current_point if item["t"] == current_key else item for item in points]
    else:
        points.append(current_point)
    points.sort(key=lambda item: item["t"])
    return points if len(points) >= 2 else None


def _value_history(
    *,
    purchase_price: float | None,
    purchase_date: date | None,
    current_value: float,
    as_of: date,
    snapshots: list[dict] | None = None,
) -> tuple[list[dict], str]:
    """Tracked monthly AVM points when enough real snapshots exist; otherwise an illustrative path."""
    tracked = _tracked_history(
        purchase_price=purchase_price,
        purchase_date=purchase_date,
        current_value=current_value,
        as_of=as_of,
        snapshots=list(snapshots or []),
    )
    if tracked:
        return tracked, "tracked"
    return (
        _illustrative_history(
            purchase_price=purchase_price,
            purchase_date=purchase_date,
            current_value=current_value,
            as_of=as_of,
        ),
        "illustrative",
    )


def _illustrative_history(*, purchase_price: float | None, purchase_date: date | None, current_value: float, as_of: date) -> list[dict]:
    """Illustrative path from purchase price to the current estimate. Not a live AVM series."""
    if not purchase_price or purchase_price <= 0 or purchase_date is None:
        months = 12
        start = add_months(as_of.replace(day=1), -months)
        points = []
        for index in range(months + 1):
            stamp = add_months(start, index)
            t = index / months
            value = current_value * (0.97 + 0.03 * t)
            points.append(
                {
                    "t": f"{stamp.year:04d}-{stamp.month:02d}",
                    "label": stamp.strftime("%b %Y"),
                    "value": round(value),
                }
            )
        points[-1]["value"] = round(current_value)
        return points
    months = (as_of.year - purchase_date.year) * 12 + (as_of.month - purchase_date.month)
    months = max(months, 2)
    span = current_value - purchase_price
    points = []
    for index in range(months + 1):
        t = index / months
        eased = t * t * (3 - 2 * t)
        wiggle = 0.0 if index in (0, months) else 0.018 * math.sin(index / 3.4) * span
        stamp = add_months(purchase_date.replace(day=1), index)
        points.append(
            {
                "t": f"{stamp.year:04d}-{stamp.month:02d}",
                "label": stamp.strftime("%b %Y"),
                "value": round(purchase_price + span * eased + wiggle),
            }
        )
    points[0]["value"] = round(purchase_price)
    points[-1]["value"] = round(current_value)
    return points


def _purchasing_block(*, tradeup: dict, heloc_available: float, equity: float) -> dict:
    invest = round(heloc_available / 0.25, 2) if heloc_available > 1000 else 0.0
    rent_buy = round(heloc_available / 0.20, 2) if heloc_available > 1000 else 0.0
    return {
        "buy_home": float(tradeup["price"] or 0),
        "buy_invest": invest,
        "rent_buy": rent_buy,
        "sell_cash": float(tradeup["net_proceeds"] or 0),
        "heloc_available": heloc_available,
        "equity": equity,
        "buy_home_note": tradeup["note"],
        "buy_invest_note": (
            f"If {money(heloc_available)} of illustrated equity were a 25% down payment, "
            f"the next investment property price is about {money(invest)}. "
            "This keeps the current home and is an illustration, not a loan offer."
        ),
        "rent_buy_note": (
            f"If the current home were rented and {money(heloc_available)} were a 20% down payment, "
            f"the next primary-home price is about {money(rent_buy)}. "
            "Rent, vacancy, and qualifying rules are not included. This is an illustration."
        ),
        "sell_cash_note": (
            f"After an illustrated 6% selling cost and loan payoff, estimated cash at closing is "
            f"{money(tradeup['net_proceeds'])}. Selling fees, commissions, and title costs vary."
        ),
    }


def _cashout_block(*, equity: float, heloc_available: float, note_rate: float) -> dict:
    available = round(min(max(heloc_available, 0.0), max(equity, 0.0) * 0.75), 2)
    lead = f"{money(available)} available — keep your {rate(note_rate)} rate"
    slides = [
        {
            "id": "emergency",
            "title": "Create an emergency reserve",
            "amount": available,
            "checks": [
                f"With illustrated equity, about {money(available)} could be available to work with.",
                "A HELOC or cash-out illustration can keep the first-mortgage rate in place.",
                "Leave a cushion of equity in the home and use the funds for true emergencies.",
            ],
        },
        {
            "id": "renovation",
            "title": "Home renovation",
            "amount": available,
            "checks": [
                "Kitchen, bath, or systems work can be planned against illustrated equity.",
                "Keeping the current first-mortgage rate avoids resetting a low note.",
                "This is an estimate of capacity, not a contractor bid or a credit decision.",
            ],
        },
        {
            "id": "debt",
            "title": "Consolidate high-rate debt",
            "amount": available,
            "checks": [
                "Illustrated equity can be compared with higher-rate revolving balances.",
                "A second lien is still a loan secured by the home.",
                "Ask about total cost, not only the monthly payment.",
            ],
        },
        {
            "id": "invest",
            "title": "Investment down payment",
            "amount": available,
            "checks": [
                "Some owners use illustrated equity toward a down payment on another property.",
                "Qualifying, reserves, and occupancy rules still apply.",
                "This snapshot does not include rental income or vacancy.",
            ],
        },
    ]
    return {"available": available, "lead": lead, "slides": slides}


def _interest_over(balance: float, annual_rate: float, payment: float, months: int) -> float:
    walked = walk_balance(balance, annual_rate, payment, months)
    return float(walked["interest_paid"])


def _refi_cards(
    *,
    balance: float,
    note_rate: float,
    contractual: float,
    compare: float,
    remaining_months: int,
    heloc_available: float,
    pmi: dict,
    credit: str | None,
    rate_15: float | None = None,
    rate_arm: float | None = None,
    market_asof: str = "",
    arm_source: str = "",
) -> dict:
    rate_15 = float(rate_15) if rate_15 not in (None, "") else max(compare - 0.25, 2.5)
    rate_arm = float(rate_arm) if rate_arm not in (None, "") else max(compare - 0.50, 2.5)
    as_of_bit = ""
    if market_asof:
        try:
            as_of_bit = " Benchmark week of " + datetime.strptime(str(market_asof)[:10], "%Y-%m-%d").strftime("%b %-d, %Y") + "."
        except ValueError:
            as_of_bit = f" Benchmark as of {market_asof}."
    arm_bit = (
        " Freddie Mac is not publishing a current 5/1 ARM average, so this ARM illustration starts from the 30-year benchmark."
        if arm_source != "pmms"
        else ""
    )
    pi_30 = loan_pi(balance, compare, 30, credit) if balance > 0 else 0.0
    pi_15 = loan_pi(balance, rate_15, 15, credit) if balance > 0 else 0.0
    pi_arm = loan_pi(balance, rate_arm, 30, credit) if balance > 0 else 0.0
    save_30 = contractual - pi_30
    horizon_30 = min(120, max(remaining_months, 1))
    horizon_arm = min(60, max(remaining_months, 1))
    current_int_10 = _interest_over(balance, note_rate, contractual, horizon_30)
    new_int_30 = _interest_over(balance, compare, pi_30, horizon_30)
    new_int_15 = _interest_over(balance, rate_15, pi_15, horizon_30)
    new_int_arm = _interest_over(balance, rate_arm, pi_arm, horizon_arm)
    current_int_5 = _interest_over(balance, note_rate, contractual, horizon_arm)
    saved_30 = current_int_10 - new_int_30
    saved_15 = current_int_10 - new_int_15
    saved_arm = current_int_5 - new_int_arm

    closing = round(balance * CLOSING_COST_PCT, 2) if balance > 0 else 0.0

    def break_even_label(new_pi: float) -> str:
        savings = contractual - new_pi
        if savings <= 25 or closing <= 0:
            return ""
        months = math.ceil(closing / savings)
        if months < 1 or months > 180:
            return ""
        return f"Est. break-even: ~{months} months"

    keep_rate = save_30 <= 25
    if pmi["original_monthly"] > 0 and pmi["removable"]:
        title = "PMI may be ready to drop"
    elif keep_rate:
        title = f"Your {rate(note_rate)} rate is hard to beat"
    else:
        title = "What could a refi save you?"

    def saved_label(amount: float, years: int) -> str:
        if amount > 500:
            return f"+{compact_money(amount)} illustrated interest over {years} yrs"
        if amount < -500:
            return f"{compact_money(abs(amount))} more illustrated interest over {years} yrs"
        return "About the same illustrated interest"

    if keep_rate:
        cards = [
            {
                "id": "keep",
                "label": f"Keep {rate(note_rate)} + HELOC",
                "amount": compact_money(heloc_available),
                "rate": rate(note_rate),
                "note": "Available equity",
                "break_even": "",
                "detail": (
                    f"The current note is illustrated at {rate(note_rate)}. A HELOC illustration "
                    f"prices a second lien separately, with about {money(heloc_available)} available "
                    "at 80% combined loan-to-value. This is not a commitment to lend."
                    + as_of_bit
                ),
            },
            {
                "id": "15",
                "label": "15-Year Fixed",
                "amount": compact_money(pi_15) + "/mo",
                "rate": rate(rate_15),
                "note": "Illustrated payment",
                "break_even": break_even_label(pi_15),
                "detail": (
                    f"A new 15-year illustration at {rate(rate_15)} is about {money(pi_15)} "
                    f"principal and interest each month, versus {money(contractual)} today. "
                    "A shorter term can raise the payment even when total interest falls."
                    + as_of_bit
                ),
            },
            {
                "id": "arm",
                "label": "5/1 ARM",
                "amount": compact_money(pi_arm) + "/mo",
                "rate": rate(rate_arm),
                "note": "Adjusts after 5 yrs",
                "break_even": break_even_label(pi_arm),
                "detail": (
                    f"A 5/1 ARM illustration starts at {rate(rate_arm)} with about {money(pi_arm)} "
                    "principal and interest. After five years the rate can change. "
                    "This is an estimate, not a credit decision."
                    + arm_bit
                    + as_of_bit
                ),
            },
        ]
    else:
        cards = [
            {
                "id": "30",
                "label": "30-Year Fixed",
                "amount": f"+{compact_money(saved_30)}" if saved_30 > 0 else compact_money(pi_30) + "/mo",
                "rate": rate(compare),
                "note": "Saved over 10 yrs" if saved_30 > 0 else "Illustrated payment",
                "break_even": break_even_label(pi_30),
                "detail": (
                    f"At {rate(compare)}, a new 30-year illustration is about {money(pi_30)} "
                    f"principal and interest, versus {money(contractual)} today "
                    f"({_signed_monthly(save_30)}). Closing costs are not included."
                    + as_of_bit
                ),
            },
            {
                "id": "15",
                "label": "15-Year Fixed",
                "amount": f"+{compact_money(saved_15)}" if saved_15 > 0 else compact_money(pi_15) + "/mo",
                "rate": rate(rate_15),
                "note": "Saved over 10 yrs" if saved_15 > 0 else "Illustrated payment",
                "break_even": break_even_label(pi_15),
                "detail": (
                    f"A 15-year illustration at {rate(rate_15)} is about {money(pi_15)} "
                    f"principal and interest each month. The payment can rise while total interest falls."
                    + as_of_bit
                ),
            },
            {
                "id": "arm",
                "label": "5/1 ARM",
                "amount": f"+{compact_money(saved_arm)}" if saved_arm > 0 else compact_money(pi_arm) + "/mo",
                "rate": rate(rate_arm),
                "note": "Saved over 5 yrs" if saved_arm > 0 else "Illustrated payment",
                "break_even": break_even_label(pi_arm),
                "detail": (
                    f"A 5/1 ARM illustration starts at {rate(rate_arm)} with about {money(pi_arm)} "
                    "principal and interest. After five years the rate can change."
                    + arm_bit
                    + as_of_bit
                ),
            },
        ]
    return {"title": title, "keep_rate": keep_rate, "cards": cards}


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


def _parse_date(value) -> date | None:
    if not value:
        return None
    try:
        return datetime.strptime(str(value)[:10], "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


def _optional_float(value) -> float | None:
    if value in (None, ""):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _as_float(value, default: float) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return float(default)


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _has(body: dict, key: str) -> bool:
    return key in body and body.get(key) not in (None, "")
