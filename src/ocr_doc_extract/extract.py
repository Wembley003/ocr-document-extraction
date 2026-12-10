"""Structured field extraction from OCR text, with validation.

Extracted fields (Mexican invoice/receipt style):
    folio, fecha (ISO), rfc, subtotal, iva, total, consistent (arithmetic check)

The regexes are deliberately tolerant of common OCR noise: labels in any
case, variable spacing, and currency symbols misread as ``S``. Amounts are
normalized (``O`` -> ``0`` inside digits) only after a candidate match.
"""

from __future__ import annotations

import re
from datetime import datetime

# ---------------------------------------------------------------- patterns
FOLIO_RE = re.compile(r"FOLIO\s*[:#]?\s*([A-Z0-9][A-Z0-9\-]{3,19})", re.IGNORECASE)
FECHA_RE = re.compile(
    r"FECHA\s*[:#]?\s*(\d{1,2})\s*[/\-\.]\s*(\d{1,2})\s*[/\-\.]\s*(\d{4})",
    re.IGNORECASE,
)
RFC_RE = re.compile(r"\b([A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3})\b")
_MONEY = r"[\$S]?\s*([0-9][0-9OolI,\.]*\.[0-9]{2})"
SUBTOTAL_RE = re.compile(r"\bSUBTOTAL\s*[:#]?\s*" + _MONEY, re.IGNORECASE)
IVA_RE = re.compile(r"\bIVA(?:\s*\([^)]*\))?\s*[:#]?\s*" + _MONEY, re.IGNORECASE)
TOTAL_RE = re.compile(r"\bTOTAL\s*[:#]?\s*" + _MONEY, re.IGNORECASE)


def _parse_amount(raw: str) -> float | None:
    """Parse an OCR amount string into a float, tolerating OCR confusions."""
    cleaned = raw.replace(",", "").strip()
    cleaned = cleaned.replace("O", "0").replace("o", "0").replace("l", "1").replace("I", "1")
    cleaned = re.sub(r"[^0-9.]", "", cleaned)
    try:
        value = float(cleaned)
    except ValueError:
        return None
    return value if value >= 0 else None


def _valid_rfc(candidate: str) -> bool:
    """Format check for a Mexican RFC: 3-4 letters, 6 digits (a real YYMMDD date), 3 alphanumerics."""
    m = re.fullmatch(r"([A-ZÑ&]{3,4})(\d{6})([A-Z0-9]{3})", candidate)
    if not m:
        return False
    try:
        datetime.strptime(m.group(2), "%y%m%d")
    except ValueError:
        return False
    return True


def _valid_date(day: int, month: int, year: int) -> bool:
    try:
        datetime(year, month, day)
    except ValueError:
        return False
    return True


def normalize_text(text: str) -> str:
    """Uppercase and collapse whitespace so the regexes see a stable input."""
    return re.sub(r"\s+", " ", text.upper()).strip()


def extract_fields(text: str) -> dict:
    """Extract validated fields from OCR text.

    Returns a dict with keys folio, fecha, rfc, subtotal, iva, total and
    consistent. A field is ``None`` when it was not found or failed
    validation; ``consistent`` is True only when subtotal + iva == total.
    """
    text = normalize_text(text)
    out: dict = {
        "folio": None,
        "fecha": None,
        "rfc": None,
        "subtotal": None,
        "iva": None,
        "total": None,
        "consistent": False,
    }

    m = FOLIO_RE.search(text)
    if m:
        out["folio"] = m.group(1).strip("-")

    m = FECHA_RE.search(text)
    if m:
        day, month, year = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if _valid_date(day, month, year):
            out["fecha"] = f"{year:04d}-{month:02d}-{day:02d}"

    for m in RFC_RE.finditer(text):
        candidate = m.group(1)
        if _valid_rfc(candidate):
            out["rfc"] = candidate
            break

    m = SUBTOTAL_RE.search(text)
    if m:
        out["subtotal"] = _parse_amount(m.group(1))

    m = IVA_RE.search(text)
    if m:
        out["iva"] = _parse_amount(m.group(1))

    m = TOTAL_RE.search(text)
    if m:
        out["total"] = _parse_amount(m.group(1))

    if (
        out["subtotal"] is not None
        and out["iva"] is not None
        and out["total"] is not None
    ):
        out["consistent"] = abs(out["subtotal"] + out["iva"] - out["total"]) < 0.01

    return out
