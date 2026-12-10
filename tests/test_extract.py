"""Tests unitarios de extracción de campos (sin OCR, sobre texto dado)."""

from ocr_doc_extract.extract import extract_fields

CLEAN = """FACTURA
Folio: F-000123
Fecha: 10/12/2026
RFC: DEMO990101AB1
Cliente: Juan Perez Lopez
Subtotal: $1,000.00
IVA (16%): $160.00
Total: $1,160.00
"""


def test_clean_text_extracts_all_fields():
    out = extract_fields(CLEAN)
    assert out["folio"] == "F-000123"
    assert out["fecha"] == "2026-12-10"
    assert out["rfc"] == "DEMO990101AB1"
    assert out["subtotal"] == 1000.00
    assert out["iva"] == 160.00
    assert out["total"] == 1160.00
    assert out["consistent"] is True


def test_labels_case_insensitive_and_extra_spaces():
    text = "folio :   f-000123\nfecha:  5/11/2026\ntotal:$5,626.58"
    out = extract_fields(text)
    assert out["folio"] == "F-000123"
    assert out["fecha"] == "2026-11-05"
    assert out["total"] == 5626.58


def test_currency_symbol_misread_as_s():
    # Confusión típica de OCR: "$" leído como "S".
    out = extract_fields("Subtotal: S1,000.00\nIVA: S160.00\nTotal: S1,160.00")
    assert out["subtotal"] == 1000.00
    assert out["iva"] == 160.00
    assert out["total"] == 1160.00


def test_iva_with_parenthesis():
    assert extract_fields("IVA (16%): $160.00")["iva"] == 160.00


def test_invalid_date_is_rejected():
    assert extract_fields("Fecha: 32/13/2026")["fecha"] is None
    assert extract_fields("Fecha: 30/02/2026")["fecha"] is None


def test_invalid_rfc_is_rejected():
    assert extract_fields("RFC: ABC123")["rfc"] is None
    # Fecha inexistente dentro del RFC (mes 13).
    assert extract_fields("RFC: DEMO991301AB1")["rfc"] is None


def test_total_not_confused_with_subtotal():
    # Regresión: "TOTAL" no debe leerse dentro de "SUBTOTAL".
    out = extract_fields("Subtotal: $100.00\nIVA: $16.00\nTotal: $200.00")
    assert out["subtotal"] == 100.00
    assert out["total"] == 200.00
    assert out["consistent"] is False  # 100 + 16 != 200


def test_missing_fields_are_none():
    out = extract_fields("Hola, este texto no tiene campos.")
    assert out == {
        "folio": None,
        "fecha": None,
        "rfc": None,
        "subtotal": None,
        "iva": None,
        "total": None,
        "consistent": False,
    }


def test_amount_with_ocr_digit_confusion():
    # "O" leída en lugar de "0" dentro de un importe.
    out = extract_fields("Total: $1,16O.00")
    assert out["total"] == 1160.00
