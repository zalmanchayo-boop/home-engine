"""Display helpers for estimates. Figures are rounded for reading, not for underwriting."""
from __future__ import annotations


def money(value: float | None) -> str:
    if value is None:
        return "—"
    rounded = round(float(value))
    sign = "-" if rounded < 0 else ""
    return f"{sign}${abs(rounded):,}"


def compact_money(value: float | None) -> str:
    """Short tile figures such as $890k or $1.38m."""
    if value is None:
        return "—"
    amount = float(value)
    sign = "-" if amount < 0 else ""
    amount = abs(amount)
    if amount >= 1_000_000:
        text = f"{amount / 1_000_000:.2f}".rstrip("0").rstrip(".")
        return f"{sign}${text}m"
    if amount >= 10_000:
        return f"{sign}${round(amount / 1000):,}k"
    return money(value)


def money_cents(value: float | None) -> str:
    if value is None:
        return "—"
    return f"${float(value):,.2f}"


def percent(value: float, digits: int = 1) -> str:
    return f"{value * 100:.{digits}f}%"


def rate(value: float) -> str:
    text = f"{float(value):.3f}".rstrip("0").rstrip(".")
    return text + "%"
