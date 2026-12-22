"""Extract loan facts from a mortgage statement. Raw files are never kept."""
from __future__ import annotations

import io
import re
from typing import Any

MONEY_RE = re.compile(r"\$?\s*([0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]{2})|[0-9]+\.[0-9]{2})")
RATE_RE = re.compile(r"([0-9]{1,2}(?:\.[0-9]{1,4})?)\s*%")
CITY_STATE_ZIP_RE = re.compile(
    r"([A-Za-z .'-]+),\s*([A-Z]{2})\s+(\d{5}(?:-\d{4})?)",
    flags=re.I,
)
STREET_RE = re.compile(
    r"\b(\d{1,6}\s+[A-Za-z0-9 .#'/-]{3,60})\b",
)
DIRECTIONALS = {"N", "S", "E", "W", "NE", "NW", "SE", "SW"}


def _pretty_place(value: str) -> str:
    bits = []
    for token in (value or "").split():
        upper = token.upper()
        if upper in DIRECTIONALS:
            bits.append(upper)
        elif re.fullmatch(r"\d+(ST|ND|RD|TH)", upper):
            bits.append(token.lower() if token.isupper() else token)
        elif token.isupper() or token.islower():
            bits.append(token.capitalize())
        else:
            bits.append(token)
    return " ".join(bits)

SERVICER_HINTS = (
    "rocket mortgage",
    "chase",
    "wells fargo",
    "mr. cooper",
    "mr cooper",
    "pennymac",
    "freedom mortgage",
    "loancare",
    "loan care",
    "newrez",
    "nationstar",
    "flagstar",
    "citizens",
    "us bank",
    "pnc",
)

BALANCE_LABELS = (
    "interest bearing principal balance",
    "unpaid principal balance",
    "outstanding principal balance",
    "current principal balance",
    "principal balance",
    "current balance",
    "unpaid balance",
    "loan balance",
)
RATE_LABELS = (
    "interest rate",
    "current interest rate",
    "note rate",
    "annual interest rate",
)
PI_LABELS = (
    "principal and interest",
    "principal & interest",
    "p&i",
    "p & i",
)
TOTAL_LABELS = (
    "regular monthly payment",
    "total monthly payment",
    "monthly payment amount",
    "amount due",
    "total amount due",
    "payment amount",
)
ESCROW_LABELS = (
    "escrow amount (taxes & insurance)",
    "escrow amount",
    "escrow payment",
    "taxes and insurance",
)
ADDRESS_LABELS = (
    "property address",
    "property:",
    "collateral address",
    "secured property",
)


def _clean(text: str) -> str:
    text = (text or "").replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    return text


def _money(value: str | None) -> float | None:
    if not value:
        return None
    match = MONEY_RE.search(str(value).replace(" ", ""))
    if not match:
        match = MONEY_RE.search(str(value))
    if not match:
        return None
    try:
        return float(match.group(1).replace(",", ""))
    except ValueError:
        return None


def _after_label(text: str, labels: tuple[str, ...], pattern: re.Pattern) -> str | None:
    lower = text.lower()
    for label in labels:
        start = 0
        while True:
            idx = lower.find(label, start)
            if idx < 0:
                break
            window = text[idx : idx + 80]
            match = pattern.search(window[len(label) :])
            if match:
                return match.group(0)
            start = idx + len(label)
    return None


def _section_after(text: str, heading: str, length: int = 500) -> str:
    idx = text.lower().find(heading.lower())
    if idx < 0:
        return ""
    return text[idx : idx + length]


def _parse_address_block(text: str) -> dict[str, str]:
    lines = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines()]
    lines = [line for line in lines if line]
    for index, line in enumerate(lines):
        if any(label in line.lower() for label in ADDRESS_LABELS):
            street = ""
            city = state = zip_code = ""
            rest = re.split(r"property address|property:|collateral address|secured property", line, flags=re.I)[-1].strip(" :")
            candidates = [rest] if rest else []
            candidates.extend(lines[index + 1 : index + 4])
            for candidate in candidates:
                city_match = CITY_STATE_ZIP_RE.search(candidate)
                if city_match and not city:
                    city, state, zip_code = city_match.group(1).strip(), city_match.group(2).upper(), city_match.group(3)[:5]
                    before = candidate[: city_match.start()].strip(" ,")
                    if before and STREET_RE.search(before) and not street:
                        street = STREET_RE.search(before).group(1).strip()
                    continue
                street_match = STREET_RE.search(candidate)
                if street_match and not street and "po box" not in candidate.lower():
                    street = street_match.group(1).strip()
            if street and city and state and zip_code:
                return {
                    "address": _pretty_place(street),
                    "city": _pretty_place(city),
                    "state": state,
                    "zip": zip_code,
                }
    # Fallback: first street + city/state/zip pair that is not a PO Box mailing block.
    for index, line in enumerate(lines):
        if "po box" in line.lower() or "return service" in line.lower():
            continue
        street_match = STREET_RE.search(line)
        if not street_match:
            continue
        window = " ".join(lines[index : index + 3])
        city_match = CITY_STATE_ZIP_RE.search(window)
        if city_match:
            street = street_match.group(1).strip()
            city = city_match.group(1).strip()
            return {
                "address": _pretty_place(street),
                "city": _pretty_place(city),
                "state": city_match.group(2).upper(),
                "zip": city_match.group(3)[:5],
            }
    return {}


def parse_statement_text(text: str) -> dict[str, Any]:
    raw = text or ""
    cleaned = _clean(raw)
    flat = re.sub(r"\s+", " ", cleaned)
    result: dict[str, Any] = {
        "ok": False,
        "address": "",
        "city": "",
        "state": "",
        "zip": "",
        "mortgage_balance": None,
        "rate": None,
        "monthly_pi": None,
        "escrow_monthly": None,
        "total_payment": None,
        "servicer": "",
        "missing": [],
    }
    lower = flat.lower()
    for hint in SERVICER_HINTS:
        if hint in lower:
            result["servicer"] = hint
            break

    address = _parse_address_block(cleaned)
    result.update(address)

    balance_raw = _after_label(flat, BALANCE_LABELS, MONEY_RE)
    result["mortgage_balance"] = _money(balance_raw)
    rate_raw = _after_label(flat, RATE_LABELS, RATE_RE)
    if rate_raw:
        try:
            result["rate"] = float(RATE_RE.search(rate_raw).group(1))
        except (AttributeError, ValueError):
            result["rate"] = None

    pi_raw = _after_label(flat, PI_LABELS, MONEY_RE)
    result["monthly_pi"] = _money(pi_raw)

    due = _section_after(cleaned, "Explanation of amount due", 700) or _section_after(cleaned, "Payment due", 500)
    due_flat = re.sub(r"\s+", " ", due)
    principal = _money(_after_label(due_flat, ("principal",), MONEY_RE)) if due_flat else None
    interest = _money(_after_label(due_flat, ("interest",), MONEY_RE)) if due_flat else None
    if result["monthly_pi"] is None and principal is not None and interest is not None:
        result["monthly_pi"] = round(principal + interest, 2)

    total_raw = _after_label(flat, TOTAL_LABELS, MONEY_RE)
    result["total_payment"] = _money(total_raw)
    escrow_raw = _after_label(flat, ESCROW_LABELS, MONEY_RE)
    result["escrow_monthly"] = _money(escrow_raw)
    if result["escrow_monthly"] is None and result["total_payment"] and result["monthly_pi"]:
        escrow = round(result["total_payment"] - result["monthly_pi"], 2)
        if escrow > 0:
            result["escrow_monthly"] = escrow

    missing = []
    if not result["address"] or not result["city"] or not result["state"] or not result["zip"]:
        missing.append("address")
    if not result["mortgage_balance"]:
        missing.append("mortgage_balance")
    if result["rate"] is None:
        missing.append("rate")
    result["missing"] = missing
    result["ok"] = not missing
    result["full_address"] = (
        f"{result['address']}, {result['city']}, {result['state']} {result['zip']}".strip(" ,")
        if result["address"]
        else ""
    )
    return result


def extract_pdf_text(data: bytes) -> str:
    from pypdf import PdfReader

    reader = PdfReader(io.BytesIO(data))
    pages = []
    for page in reader.pages:
        pages.append(page.extract_text() or "")
    return "\n".join(pages)


def extract_image_text(data: bytes) -> str:
    try:
        from PIL import Image
    except ImportError:
        return ""
    try:
        import pytesseract
    except ImportError:
        return ""
    try:
        image = Image.open(io.BytesIO(data))
        return pytesseract.image_to_string(image) or ""
    except Exception:
        return ""


def parse_statement_bytes(data: bytes, *, filename: str = "", content_type: str = "") -> dict[str, Any]:
    name = (filename or "").lower()
    ctype = (content_type or "").lower()
    text = ""
    kind = "unknown"
    if name.endswith(".pdf") or "pdf" in ctype or data[:4] == b"%PDF":
        kind = "pdf"
        try:
            text = extract_pdf_text(data)
        except Exception as exc:
            return {
                "ok": False,
                "error": "unreadable_pdf",
                "message": "That PDF could not be read. Enter the loan details instead.",
                "detail": str(exc)[:180],
                "missing": ["address", "mortgage_balance", "rate"],
            }
    elif any(name.endswith(ext) for ext in (".png", ".jpg", ".jpeg", ".webp", ".heic")) or ctype.startswith("image/"):
        kind = "image"
        text = extract_image_text(data)
        if not text.strip():
            return {
                "ok": False,
                "error": "ocr_unavailable",
                "message": "This photo could not be read. Enter the loan details, or upload a PDF statement.",
                "missing": ["address", "mortgage_balance", "rate"],
                "kind": kind,
            }
    else:
        try:
            text = data.decode("utf-8")
            kind = "text"
        except UnicodeDecodeError:
            return {
                "ok": False,
                "error": "unsupported_file",
                "message": "Upload a PDF or photo of your mortgage statement.",
                "missing": ["address", "mortgage_balance", "rate"],
            }
    parsed = parse_statement_text(text)
    parsed["kind"] = kind
    if not parsed["ok"]:
        parsed["error"] = "incomplete"
        parsed["message"] = "Some details were missing. Check the fields and fill anything that looks off."
    return parsed


def parse_full_address(value: str) -> dict[str, str]:
    text = re.sub(r"\s+", " ", (value or "").strip())
    match = re.search(
        r"^(.*?),\s*([^,]+),\s*([A-Za-z]{2})\s+(\d{5}(?:-\d{4})?)$",
        text,
    )
    if match:
        return {
            "address": match.group(1).strip(),
            "city": match.group(2).strip(),
            "state": match.group(3).upper(),
            "zip": match.group(4)[:5],
        }
    match = CITY_STATE_ZIP_RE.search(text)
    if match:
        street = text[: match.start()].strip(" ,")
        return {
            "address": street,
            "city": match.group(1).strip(),
            "state": match.group(2).upper(),
            "zip": match.group(3)[:5],
        }
    return {"address": text, "city": "", "state": "", "zip": ""}
