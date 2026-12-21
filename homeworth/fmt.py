"""Display helpers for estimates. Figures are rounded for reading, not for underwriting."""
from __future__ import annotations


def money(value: float | None) -> str:
    if value is None:
        return "—"
    rounded = round(float(value))
    sign = "-" if rounded < 0 else ""
    return f"{sign}${abs(rounded):,}"


def money_cents(value: float | None) -> str:
    if value is None:
        return "—"
    return f"${float(value):,.2f}"


def percent(value: float, digits: int = 1) -> str:
    return f"{value * 100:.{digits}f}%"


def rate(value: float) -> str:
    text = f"{float(value):.3f}".rstrip("0").rstrip(".")
    return text + "%"
