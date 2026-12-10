"""Tesseract OCR wrapper (via pytesseract)."""

from __future__ import annotations

import numpy as np
import pytesseract
from pytesseract import TesseractNotFoundError


class OcrError(RuntimeError):
    """Raised when the Tesseract binary cannot be found or OCR fails."""


def run_ocr(image: np.ndarray, lang: str = "spa+eng", psm: int = 6) -> str:
    """Run Tesseract on a preprocessed image and return the raw text.

    ``psm=6`` assumes a uniform block of text (a document page), which
    fits invoices and receipts.
    """
    config = f"--psm {psm}"
    try:
        return pytesseract.image_to_string(image, lang=lang, config=config)
    except TesseractNotFoundError as exc:
        raise OcrError(
            "no se encontró el binario de Tesseract. Instálalo con "
            "'sudo apt-get install tesseract-ocr tesseract-ocr-spa'."
        ) from exc
    except Exception as exc:  # pytesseract surfaces tesseract errors as RuntimeError
        raise OcrError(f"falló el OCR: {exc}") from exc
