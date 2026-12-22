"""PR 5: remaining-term math, optional purchase facts, comps, opt-in, intro emails."""
from __future__ import annotations

import io
import os
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

if not os.environ.get("DATA_DIR"):
    os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="homeworth-pr5-")
os.environ.pop("PROPERTY_DATA_API_KEY", None)
os.environ.pop("RENTCAST_API_KEY", None)
os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "0"
os.environ["HOMEWORTH_LO_ALERTS_DISABLED"] = "1"

from fastapi.testclient import TestClient  # noqa: E402

import server  # noqa: E402
from homeworth.amort import loan_pi, project_payoff, remaining_term_months  # noqa: E402
from homeworth.providers.rentcast import normalize_comp, parse_avm  # noqa: E402
from homeworth.report import Assumptions, build_report  # noqa: E402
from homeworth.services.homeowners import upsert_homeowner  # noqa: E402
from homeworth.services.intro import send_intro_touch  # noqa: E402
from homeworth.services.optin import upsert_prospect  # noqa: E402
from homeworth.services.photos import enrich_comp_photo  # noqa: E402
from homeworth.services.statement import parse_statement_bytes, parse_statement_text  # noqa: E402
from homeworth.store import (  # noqa: E402
    get_homeowner_by_email,
    intro_touch_sent,
    reset_tables,
)
from providers.base import PropertyValuation  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures"
SETTINGS = {
    "national_rate": "6.30",
    "national_source": "Freddie Mac PMMS (test)",
    "heloc_rate": "7.99",
    "national_asof": "2026-12-17",
}
AS_OF = date(2026, 12, 22)


def _pdf_with_text(text: str) -> bytes:
    lines = [line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)") for line in text.splitlines() if line.strip()]
    content_lines = ["BT", "/F1 11 Tf", "50 760 Td"]
    for index, line in enumerate(lines):
        if index:
            content_lines.append("0 -14 Td")
        content_lines.append(f"({line}) Tj")
    content_lines.append("ET")
    stream = "\n".join(content_lines).encode("latin-1", errors="replace")
    objects = []
    objects.append(b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n")
    objects.append(b"2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n")
    objects.append(
        b"3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >> endobj\n"
    )
    objects.append(b"4 0 obj << /Length %d >> stream\n" % len(stream) + stream + b"\nendstream endobj\n")
    objects.append(b"5 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj\n")
    out = io.BytesIO()
    out.write(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(out.tell())
        out.write(obj)
    xref = out.tell()
    out.write(f"xref\n0 {len(objects) + 1}\n".encode())
    out.write(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        out.write(f"{offset:010d} 00000 n \n".encode())
    out.write(f"trailer << /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
    return out.getvalue()


class RemainingTermTests(unittest.TestCase):
    def test_statement_pi_implies_about_304_months(self):
        months = remaining_term_months(141000.92, 4.375, 768.15)
        self.assertIsNotNone(months)
        self.assertAlmostEqual(months, 304, delta=2)
        fresh = loan_pi(141000.92, 4.375, 30)
        self.assertAlmostEqual(fresh, 704, delta=1)
        naive = project_payoff(141000.92, 4.375, fresh, 0)
        real = project_payoff(141000.92, 4.375, 768.15, 0)
        self.assertGreater(naive["months"], real["months"] + 40)
        extra_real = project_payoff(141000.92, 4.375, 768.15, 100)
        extra_naive = project_payoff(141000.92, 4.375, fresh, 100)
        real_saved = real["interest_paid"] - extra_real["interest_paid"]
        naive_saved = naive["interest_paid"] - extra_naive["interest_paid"]
        self.assertGreater(real_saved, 1000)
        self.assertLess(real_saved, naive_saved)

    def test_report_uses_statement_pi_and_balance(self):
        homeowner = {
            "token": "ocala-test-token",
            "property_key": "hw-ocala-test",
            "first_name": "Alex",
            "last_name": "Homeowner",
            "email": "alex.homeowner@example.com",
            "address": "100 Sample Road",
            "city": "Ocala",
            "state": "FL",
            "zip": "34471",
            "neighborhood": "Ocala",
            "beds": 3,
            "baths": 2,
            "sqft": 1500,
            "purchase_price": None,
            "purchase_date": None,
            "loan_amount": 141000.92,
            "mortgage_balance": 141000.92,
            "rate": 4.375,
            "term_years": 30,
            "first_payment": None,
            "monthly_pi": 768.15,
            "remaining_months": None,
            "scenario": "optin",
            "scenario_title": "Homeowner report",
            "dashboard_lead": "Your monthly home equity report.",
            "credit": None,
        }
        valuation = PropertyValuation(
            property_key="hw-ocala-test",
            address="100 Sample Road, Ocala, FL 34471",
            value=285000,
            value_low=270000,
            value_high=300000,
            source="test",
            confidence="test",
        )
        report = build_report(homeowner, valuation, cache_hit=True, settings=SETTINGS, as_of=AS_OF)
        self.assertAlmostEqual(report["loan"]["monthly_pi"], 768.15, places=2)
        self.assertAlmostEqual(report["loan"]["balance"], 141000.92, places=2)
        self.assertAlmostEqual(report["payoff"]["baseline_months"], 304, delta=2)
        self.assertNotEqual(report["payoff"]["baseline_payoff_label"], "December 2056")
        extra = build_report(
            homeowner,
            valuation,
            cache_hit=True,
            settings=SETTINGS,
            assumptions=Assumptions(extra_monthly=100),
            as_of=AS_OF,
        )
        self.assertGreater(extra["figures"]["interest_saved"], 1000)
        self.assertEqual(report["binds"]["gainBadge"], "")
        self.assertTrue(report["history"])


class StatementParserTests(unittest.TestCase):
    def test_sanitized_rocket_text_and_pdf(self):
        text = (FIXTURES / "rocket_statement.txt").read_text()
        parsed = parse_statement_text(text)
        self.assertTrue(parsed["ok"])
        self.assertEqual(parsed["address"], "100 Sample Road")
        self.assertEqual(parsed["city"], "Ocala")
        self.assertEqual(parsed["state"], "FL")
        self.assertEqual(parsed["zip"], "34471")
        self.assertAlmostEqual(parsed["mortgage_balance"], 141000.92, places=2)
        self.assertAlmostEqual(parsed["rate"], 4.375, places=3)
        self.assertAlmostEqual(parsed["monthly_pi"], 768.15, places=2)
        self.assertAlmostEqual(parsed["total_payment"], 1271.35, places=2)
        pdf = _pdf_with_text(text)
        from_pdf = parse_statement_bytes(pdf, filename="statement.pdf", content_type="application/pdf")
        self.assertTrue(from_pdf["ok"])
        self.assertAlmostEqual(from_pdf["monthly_pi"], 768.15, places=2)
        self.assertNotIn("0001112223", str(from_pdf.get("address")))

    def test_other_servicer_formats(self):
        chase = parse_statement_text((FIXTURES / "chase_statement.txt").read_text())
        self.assertTrue(chase["ok"])
        self.assertEqual(chase["city"], "Brooklyn")
        self.assertAlmostEqual(chase["mortgage_balance"], 412550.10, places=2)
        self.assertAlmostEqual(chase["monthly_pi"], 2508.44, places=2)
        cooper = parse_statement_text((FIXTURES / "mrcooper_statement.txt").read_text())
        self.assertTrue(cooper["ok"])
        self.assertEqual(cooper["state"], "TX")
        self.assertAlmostEqual(cooper["rate"], 5.25, places=3)
        self.assertAlmostEqual(cooper["monthly_pi"], 1642.10, places=2)

    def test_image_without_ocr_asks_for_manual_entry(self):
        parsed = parse_statement_bytes(b"not-an-image", filename="stmt.jpg", content_type="image/jpeg")
        self.assertFalse(parsed["ok"])
        self.assertIn(parsed.get("error"), {"ocr_unavailable", "incomplete"})


class CompAndPhotoTests(unittest.TestCase):
    def test_sold_date_prefers_sale_fields_and_omits_when_missing(self):
        dated = normalize_comp(
            {
                "formattedAddress": "10 Sale St, Brooklyn, NY 11215",
                "price": 900000,
                "lastSaleDate": "2026-08-14T00:00:00.000Z",
                "listedDate": "2026-11-01T00:00:00.000Z",
            }
        )
        self.assertEqual(dated["sold_date"], "2026-08-14")
        removed = normalize_comp(
            {
                "formattedAddress": "11 Sale St, Brooklyn, NY 11215",
                "price": 910000,
                "removedDate": "2026-09-02T00:00:00.000Z",
                "listedDate": "2026-07-01T00:00:00.000Z",
            }
        )
        self.assertEqual(removed["sold_date"], "2026-09-02")
        missing = normalize_comp({"formattedAddress": "12 Sale St, Brooklyn, NY 11215", "price": 800000})
        self.assertEqual(missing["sold_date"], "")
        estimate = parse_avm(
            {
                "price": 1000000,
                "comparables": [{"formattedAddress": "12 Sale St, Brooklyn, NY 11215", "price": 800000}],
            },
            property_key="hw-test",
            address="1 Main",
        )
        self.assertEqual(estimate.comps[0]["sold_date"], "")

    def test_photo_enrichment_falls_back_without_raising(self):
        os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "1"

        class Boom:
            def __call__(self, *args, **kwargs):
                raise RuntimeError("timeout")

        try:
            photo = enrich_comp_photo(
                {"address": "100 Sample Road, Ocala, FL 34471", "lat": 29.18, "lon": -82.14},
                http_get=Boom(),
            )
            self.assertEqual(photo, "")
        finally:
            os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "0"

    def test_photo_cache_uses_downloaded_bytes(self):
        os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "1"
        jpeg = b"\xff\xd8\xff" + (b"\x00" * 1200)

        class Fake:
            def __init__(self):
                self.calls = 0

            def __call__(self, url, *args, **kwargs):
                self.calls += 1

                class Resp:
                    status_code = 200
                    content = jpeg
                    headers = {"content-type": "image/jpeg"}
                    text = ""

                    def json(self_inner):
                        return {}

                if "World_Imagery" in url:
                    return Resp()
                raise RuntimeError("skip listing lookup")

        try:
            fake = Fake()
            photo = enrich_comp_photo(
                {"address": "200 Cache Road, Ocala, FL 34471", "lat": 29.18, "lon": -82.14},
                http_get=fake,
            )
            self.assertTrue(photo.startswith("/hw-static/comp-cache/"))
            again = enrich_comp_photo(
                {"address": "200 Cache Road, Ocala, FL 34471", "lat": 29.18, "lon": -82.14},
                http_get=fake,
            )
            self.assertEqual(again, photo)
        finally:
            os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "0"


class OptInAndIntroTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(server.app)

    def setUp(self):
        reset_tables()
        os.environ["HOMEWORTH_ADMIN_TOKEN"] = "pr5-admin-token"
        os.environ["HOMEWORTH_PHOTO_LOOKUP"] = "0"
        os.environ["HOMEWORTH_LO_ALERTS_DISABLED"] = "1"
        os.environ.pop("HOMEWORTH_DEV_ADMIN", None)

    def _auth(self):
        return {"Authorization": "Bearer pr5-admin-token"}

    def test_missing_purchase_price_dashboard_is_ok(self):
        saved = upsert_homeowner(
            {
                "name": "Jamie Rivera",
                "email": "jamie.rivera@example.com",
                "address": "100 Sample Road",
                "city": "Ocala",
                "state": "FL",
                "zip": "34471",
                "mortgage_balance": 141000.92,
                "rate": 4.375,
                "monthly_pi": 768.15,
            }
        )
        self.assertIsNone(saved.get("purchase_price"))
        page = self.client.get(f"/d/{saved['token']}")
        self.assertEqual(page.status_code, 200)
        self.assertIn("The estimated value of your home is", page.text)
        self.assertNotIn("since purchased", page.text.lower())
        report = self.client.get(f"/api/hw/report/{saved['token']}")
        self.assertEqual(report.status_code, 200)
        self.assertAlmostEqual(report.json()["figures"]["monthly_pi"], 768.15, places=2)
        self.assertAlmostEqual(report.json()["figures"]["balance"], 141000.92, places=2)

    def test_start_pages_and_manual_optin_redirect(self):
        public = self.client.get("/start")
        self.assertEqual(public.status_code, 200)
        self.assertIn("See your home's value", public.text)
        self.assertIn("Upload Mortgage statement", public.text)
        self.assertIn("Upload your mortgage statement", public.text)
        self.assertNotIn(">Upload statement<", public.text)
        self.assertNotIn(">Upload your statement<", public.text)
        self.assertIn("Zalman Chayo", public.text)
        self.assertIn("NMLS #1775411", public.text)
        prospect = upsert_prospect(
            {
                "name": "Riley Chen",
                "email": "riley.invite@example.com",
                "address": "100 Sample Road",
                "city": "Ocala",
                "state": "FL",
                "zip": "34471",
            }
        )
        invite = self.client.get(f"/start/{prospect['token']}")
        self.assertEqual(invite.status_code, 200)
        self.assertIn("Upload Mortgage statement", invite.text)
        self.assertIn("Upload your mortgage statement", invite.text)
        self.assertIn("riley.invite@example.com", invite.text)
        waiting = self.client.get(f"/d/{prospect['token']}", follow_redirects=False)
        self.assertEqual(waiting.status_code, 303)
        done = self.client.post(
            "/api/hw/start/complete",
            json={
                "token": prospect["token"],
                "name": "Riley Chen",
                "email": "riley.invite@example.com",
                "full_address": "100 Sample Road, Ocala, FL 34471",
                "mortgage_balance": 141000.92,
                "rate": 4.375,
                "monthly_pi": 768.15,
            },
        )
        self.assertEqual(done.status_code, 200)
        self.assertEqual(done.json()["dashboard_path"], f"/d/{prospect['token']}")
        saved = get_homeowner_by_email("riley.invite@example.com")
        self.assertTrue(saved.get("opted_in_at"))
        dash = self.client.get(f"/d/{prospect['token']}")
        self.assertEqual(dash.status_code, 200)
        self.assertIn("The estimated value of your home is", dash.text)

    def test_statement_upload_does_not_keep_raw_file(self):
        text = (FIXTURES / "rocket_statement.txt").read_text()
        pdf = _pdf_with_text(text)
        before = set(Path(os.environ["DATA_DIR"]).rglob("*"))
        parsed = self.client.post(
            "/api/hw/start/parse",
            files={"file": ("statement.pdf", pdf, "application/pdf")},
        )
        self.assertEqual(parsed.status_code, 200)
        body = parsed.json()
        self.assertTrue(body["ok"])
        self.assertAlmostEqual(body["mortgage_balance"], 141000.92, places=2)
        self.assertAlmostEqual(body["monthly_pi"], 768.15, places=2)
        after = set(Path(os.environ["DATA_DIR"]).rglob("*"))
        leftover = [path for path in after - before if path.suffix.lower() in {".pdf", ".jpg", ".jpeg", ".png"}]
        self.assertEqual(leftover, [])
        done = self.client.post(
            "/api/hw/start/complete",
            json={
                "name": "Alex Homeowner",
                "email": "alex.upload@example.com",
                "full_address": body["full_address"],
                "mortgage_balance": body["mortgage_balance"],
                "rate": body["rate"],
                "monthly_pi": body["monthly_pi"],
            },
        )
        self.assertEqual(done.status_code, 200)
        dash = self.client.get(done.json()["dashboard_path"])
        self.assertEqual(dash.status_code, 200)

    def test_intro_previews_send_guard_and_stop_after_optin(self):
        denied = self.client.get("/admin/homeworth/intro-email-preview/1")
        self.assertEqual(denied.status_code, 401)
        prospect = self.client.post(
            "/api/homeworth/intro/contacts",
            headers=self._auth(),
            json={"name": "Morgan Lee", "email": "morgan.lee@example.com"},
        )
        self.assertEqual(prospect.status_code, 200)
        homeowner_id = prospect.json()["homeowner"]["id"]
        token = prospect.json()["homeowner"]["token"]
        for touch in range(1, 6):
            page = self.client.get(f"/admin/homeworth/intro-email-preview/{touch}?token=pr5-admin-token")
            self.assertEqual(page.status_code, 200)
            self.assertIn("See your home's value", page.text)
            self.assertIn("/start/", page.text)
            self.assertNotIn("guaranteed", page.text.lower())
        dry = self.client.post(
            "/api/homeworth/intro/send",
            headers=self._auth(),
            json={"homeowner_id": homeowner_id, "dry_run": True},
        )
        self.assertEqual(dry.status_code, 200)
        self.assertTrue(dry.json()["dry_run"])
        self.assertEqual(dry.json()["touch_number"], 1)
        self.assertEqual(dry.json()["rentcast_calls"], 0)
        self.assertIn(f"/start/{token}", dry.json()["html"])

        class FakeResponse:
            status_code = 200

            def raise_for_status(self):
                return None

            def json(self):
                return {"id": "email_intro"}

        os.environ["RESEND_API_KEY"] = "re_test_key"
        with patch("homeworth.providers.resend_email.httpx.post", return_value=FakeResponse()):
            sent = send_intro_touch(homeowner_id, dry_run=False)
            self.assertTrue(sent.get("sent"))
            self.assertTrue(intro_touch_sent(homeowner_id, 1))
            again = send_intro_touch(homeowner_id, touch_number=1, dry_run=False)
            self.assertTrue(again.get("skipped"))
            self.assertEqual(again.get("reason"), "already_sent")

        opted = self.client.post(
            "/api/hw/start/complete",
            json={
                "token": token,
                "name": "Morgan Lee",
                "email": "morgan.lee@example.com",
                "full_address": "100 Sample Road, Ocala, FL 34471",
                "mortgage_balance": 200000,
                "rate": 5.5,
            },
        )
        self.assertEqual(opted.status_code, 200)
        stopped = send_intro_touch(homeowner_id, dry_run=False)
        self.assertTrue(stopped.get("skipped"))
        self.assertEqual(stopped.get("reason"), "already_opted_in")

    def test_live_comp_without_date_does_not_fabricate_month(self):
        saved = upsert_homeowner(
            {
                "name": "Casey Ng",
                "email": "casey.ng@example.com",
                "address": "100 Sample Road",
                "city": "Ocala",
                "state": "FL",
                "zip": "34471",
                "mortgage_balance": 180000,
                "rate": 5.0,
            }
        )
        from homeworth.store import save_comps, month_key

        save_comps(
            saved["property_key"],
            month_key(),
            [
                {
                    "address": "12 Sale St, Ocala, FL 34471",
                    "city": "Ocala, FL 34471",
                    "sold_price": 250000,
                    "sold_date": "",
                    "beds": 3,
                    "baths": 2,
                    "sqft": 1400,
                    "photo_url": "",
                    "listing_url": "https://example.com",
                    "source": "RentCast",
                }
            ],
        )
        page = self.client.get(f"/d/{saved['token']}")
        self.assertEqual(page.status_code, 200)
        self.assertIn("12 Sale St", page.text)
        self.assertNotIn("Sold Dec 2026", page.text)
        self.assertNotIn("Photo unavailable", page.text)


if __name__ == "__main__":
    unittest.main()
