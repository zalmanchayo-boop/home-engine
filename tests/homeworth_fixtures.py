"""Shared HomeWorth test helpers."""
from __future__ import annotations

from homeworth.services.homeowners import upsert_homeowner


def real_homeowner(**overrides):
    payload = {
        "name": "Amina Brooks",
        "email": "amina.brooks.live@example.com",
        "address": "12 Prospect Park West",
        "city": "Brooklyn",
        "state": "NY",
        "zip": "11215",
        "phone": "917-555-0199",
        "mortgage_balance": 640000,
        "rate": 5.75,
    }
    payload.update(overrides)
    return upsert_homeowner(payload)
