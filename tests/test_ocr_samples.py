"""Tests de precisión del pipeline completo sobre las muestras sintéticas."""

import pytest

from ocr_doc_extract.pipeline import extract_document

FIELDS = ["folio", "fecha", "rfc", "subtotal", "iva", "total"]


@pytest.mark.parametrize("sample", ["factura_001.png", "factura_002.png",
                                     "factura_003.png", "recibo_001.png"])
def test_sample_fields_match_ground_truth(sample, sample_path, ground_truth):
    result = extract_document(sample_path(sample))
    expected = ground_truth[sample]
    for field in FIELDS:
        assert result[field] == expected[field], (
            f"{sample}: campo {field} = {result[field]!r}, esperado {expected[field]!r}"
        )
    assert result["consistent"] is True


def test_overall_accuracy_is_measured(ground_truth, sample_path):
    """Precisión global medida: aciertos / (muestras x campos)."""
    hits = total = 0
    for name, expected in ground_truth.items():
        result = extract_document(sample_path(name))
        for field in FIELDS:
            total += 1
            hits += result[field] == expected[field]
    assert total == 24
    assert hits == total  # 24/24 en las muestras sintéticas actuales
