"""US address autocomplete on the HomeWorth opt-in flow."""
from __future__ import annotations

import os
import tempfile
import unittest
from unittest.mock import patch

if not os.environ.get("DATA_DIR"):
    os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="homeworth-suggest-")
os.environ.pop("PROPERTY_DATA_API_KEY", None)
os.environ.pop("RENTCAST_API_KEY", None)
os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "0"
os.environ["HOMEWORTH_LO_ALERTS_DISABLED"] = "1"

from fastapi.testclient import TestClient  # noqa: E402

import server  # noqa: E402
from homeworth.services.address_suggest import (  # noqa: E402
    format_us_address,
    reset_suggest_cache,
    suggest_addresses,
)
from homeworth.services.optin import upsert_prospect  # noqa: E402
from homeworth.store import reset_tables  # noqa: E402

PHOTON_PAYLOAD = {
    "type": "FeatureCollection",
    "features": [
        {
            "type": "Feature",
            "properties": {
                "type": "house",
                "housenumber": "48",
                "street": "Garfield Place",
                "district": "Brooklyn",
                "city": "New York",
                "state": "New York",
                "postcode": "11215",
                "countrycode": "US",
            },
        },
        {
            "type": "Feature",
            "properties": {
                "type": "house",
                "housenumber": "48",
                "street": "King Street",
                "city": "Toronto",
                "state": "Ontario",
                "postcode": "M5A 1J3",
                "countrycode": "CA",
            },
        },
    ],
}


class FakeResponse:
    def __init__(self, payload, status_code=200):
        self._payload = payload
        self.status_code = status_code

    def json(self):
        return self._payload


class AddressSuggestTests(unittest.TestCase):
    def setUp(self):
        reset_tables()
        reset_suggest_cache()
        os.environ.pop("GOOGLE_MAPS_API_KEY", None)
        os.environ.pop("HOMEWORTH_GOOGLE_MAPS_API_KEY", None)
        self.client = TestClient(server.app)

    def tearDown(self):
        os.environ.pop("GOOGLE_MAPS_API_KEY", None)
        os.environ.pop("HOMEWORTH_GOOGLE_MAPS_API_KEY", None)
        reset_suggest_cache()

    def test_start_omits_google_maps_script_when_key_unset(self):
        public = self.client.get("/start")
        self.assertEqual(public.status_code, 200)
        self.assertNotIn("maps.googleapis.com", public.text)
        self.assertIn('id="manual-address"', public.text)
        self.assertIn('id="confirm-address"', public.text)
        prospect = upsert_prospect(
            {
                "name": "Riley Chen",
                "email": "riley.suggest@example.com",
                "address": "100 Sample Road",
                "city": "Ocala",
                "state": "FL",
                "zip": "34471",
            }
        )
        invite = self.client.get(f"/start/{prospect['token']}")
        self.assertEqual(invite.status_code, 200)
        self.assertNotIn("maps.googleapis.com", invite.text)
        self.assertIn('id="manual-address"', invite.text)
        self.assertIn('id="confirm-address"', invite.text)

    def test_start_renders_google_maps_script_when_key_set(self):
        os.environ["GOOGLE_MAPS_API_KEY"] = "test-maps-key"
        public = self.client.get("/start")
        self.assertEqual(public.status_code, 200)
        self.assertIn("maps.googleapis.com/maps/api/js", public.text)
        self.assertIn("libraries=places", public.text)
        self.assertIn("test-maps-key", public.text)
        self.assertIn('"mapsEnabled": true', public.text)
        prospect = upsert_prospect(
            {
                "name": "Riley Chen",
                "email": "riley.maps@example.com",
                "address": "100 Sample Road",
                "city": "Ocala",
                "state": "FL",
                "zip": "34471",
            }
        )
        invite = self.client.get(f"/start/{prospect['token']}")
        self.assertEqual(invite.status_code, 200)
        self.assertIn("maps.googleapis.com/maps/api/js", invite.text)

    def test_alias_maps_key_also_renders_script(self):
        os.environ["HOMEWORTH_GOOGLE_MAPS_API_KEY"] = "alias-maps-key"
        public = self.client.get("/start")
        self.assertIn("alias-maps-key", public.text)
        self.assertIn("maps.googleapis.com/maps/api/js", public.text)

    def test_formats_street_city_state_zip(self):
        self.assertEqual(
            format_us_address(
                street="48 Garfield Place",
                city="Brooklyn",
                state="New York",
                zip_code="11215-1234",
            ),
            "48 Garfield Place, Brooklyn, NY 11215",
        )

    def test_address_suggest_returns_formatted_us_results(self):
        def fake_get(url, *args, **kwargs):
            self.assertIn("photon.komoot.io", url)
            return FakeResponse(PHOTON_PAYLOAD)

        with patch("homeworth.services.address_suggest._http_get", side_effect=fake_get):
            response = self.client.get("/api/homeworth/address-suggest", params={"q": "48 Garfield"})
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["results"], [{"label": "48 Garfield Place, Brooklyn, NY 11215"}])

    def test_short_empty_and_failing_queries_are_graceful(self):
        empty = self.client.get("/api/homeworth/address-suggest")
        self.assertEqual(empty.status_code, 200)
        self.assertEqual(empty.json()["results"], [])

        short = self.client.get("/api/homeworth/address-suggest", params={"q": "12"})
        self.assertEqual(short.status_code, 200)
        self.assertEqual(short.json()["results"], [])

        def boom(*args, **kwargs):
            raise RuntimeError("geocoder offline")

        with patch("homeworth.services.address_suggest._http_get", side_effect=boom):
            failed = self.client.get("/api/homeworth/address-suggest", params={"q": "48 Garfield Place"})
        self.assertEqual(failed.status_code, 200)
        self.assertEqual(failed.json()["results"], [])

    def test_census_fallback_formats_matched_address(self):
        def fake_get(url, *args, **kwargs):
            if "photon.komoot.io" in url:
                raise RuntimeError("photon down")
            return FakeResponse(
                {
                    "result": {
                        "addressMatches": [
                            {
                                "matchedAddress": "48 GARFIELD PL, BROOKLYN, NY, 11215",
                                "addressComponents": {
                                    "city": "BROOKLYN",
                                    "state": "NY",
                                    "zip": "11215",
                                },
                            }
                        ]
                    }
                }
            )

        results = suggest_addresses("48 Garfield Place Brooklyn", http_get=fake_get)
        self.assertEqual(results, [{"label": "48 Garfield Pl, Brooklyn, NY 11215"}])
