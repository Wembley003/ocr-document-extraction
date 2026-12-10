"""End-to-end pipeline: preprocess -> OCR -> structured fields."""

from __future__ import annotations

from .extract import extract_fields
from .ocr import run_ocr
from .preprocess import preprocess


def extract_document(path: str, lang: str = "spa+eng", psm: int = 6) -> dict:
    """Extract structured fields from a document image file.

    Returns the field dict from :func:`extract_fields` plus the raw OCR
    text under the ``raw_text`` key.
    """
    image = preprocess(path)
    text = run_ocr(image, lang=lang, psm=psm)
    fields = extract_fields(text)
    fields["raw_text"] = text
    return fields
