"""Amortization walks that use the engine's existing payment calculator.

The contractual payment comes from ``v1.pmt`` / ``buy_calc``. This module only
splits that payment into interest and principal, month by month.
"""
from __future__ import annotations

import calendar
from datetime import date

import v1


def payments_made(first_payment: date, as_of: date, term_months: int) -> int:
    """Count scheduled payments with a due date on or before ``as_of``."""
    months = (as_of.year - first_payment.year) * 12 + (as_of.month - first_payment.month)
    if as_of.day < first_payment.day:
        months -= 1
    return max(0, min(months, term_months))


def add_months(start: date, months: int) -> date:
    if months <= 0:
        return start
    index = start.month - 1 + months
    year = start.year + index // 12
    month = index % 12 + 1
    day = min(start.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def loan_pi(loan: float, annual_rate_pct: float, term_years: int = 30, credit: str | None = None) -> float:
    """Principal and interest via ``buy_calc``.

    Price and down payment are set so the loan amount matches ``loan`` and LTV
    stays at 50%, which keeps PMI out of the principal-and-interest figure.
    """
    if loan <= 0:
        return 0.0
    price = float(loan) * 2
    result = v1.buy_calc(
        {
            "price": price,
            "down": float(loan),
            "rate": annual_rate_pct,
            "term": int(term_years),
            "taxAnnual": 0,
            "insuranceAnnual": 0,
            "hoaMonthly": 0,
            "pmiCredit": credit,
        }
    )
    return float(result["pi"])


def walk_balance(
    principal: float,
    annual_rate_pct: float,
    payment: float,
    n_months: int,
    extra_monthly: float = 0.0,
) -> dict:
    """Apply ``n_months`` of ``payment`` (+ optional extra) and return the ending balance."""
    balance = round(float(principal), 2)
    rate = float(annual_rate_pct) / 100.0 / 12.0
    pay = round(float(payment) + max(float(extra_monthly), 0.0), 2)
    interest_paid = 0.0
    months = 0
    for _ in range(max(int(n_months), 0)):
        if balance <= 0.005:
            break
        interest = round(balance * rate, 2)
        if pay <= interest and balance > 0.005:
            break
        applied = min(pay, round(balance + interest, 2))
        principal_part = round(applied - interest, 2)
        if principal_part > balance:
            principal_part = balance
        balance = round(balance - principal_part, 2)
        interest_paid = round(interest_paid + interest, 2)
        months += 1
        if balance <= 0.005:
            balance = 0.0
            break
    starting = round(float(principal), 2)
    return {
        "balance": balance,
        "interest_paid": interest_paid,
        "months": months,
        "principal_paid": round(starting - balance, 2),
    }


def project_payoff(
    balance: float,
    annual_rate_pct: float,
    contractual_payment: float,
    extra_monthly: float = 0.0,
    max_months: int = 600,
) -> dict:
    """Months and interest left if ``extra_monthly`` is added to the contractual payment."""
    return walk_balance(balance, annual_rate_pct, contractual_payment, max_months, extra_monthly)


def monthly_interest(balance: float, annual_rate_pct: float) -> float:
    return round(float(balance) * float(annual_rate_pct) / 100.0 / 12.0, 2)


def remaining_term_months(
    balance: float,
    annual_rate_pct: float,
    monthly_pi: float,
    max_months: int = 600,
) -> int | None:
    """Remaining amortization months from current balance, rate, and contractual P&I.

    Returns ``None`` when the payment does not cover monthly interest.
    """
    balance = float(balance or 0)
    payment = float(monthly_pi or 0)
    if balance <= 0 or payment <= 0:
        return None
    interest = monthly_interest(balance, annual_rate_pct)
    if payment <= interest + 0.005:
        return None
    walked = project_payoff(balance, annual_rate_pct, payment, 0.0, max_months)
    months = int(walked["months"] or 0)
    if months <= 0 or walked["balance"] > 1:
        return None
    return months
