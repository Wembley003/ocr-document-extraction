"""Command-line interface: extract fields from a document image.

Usage:
    python -m ocr_doc_extract.cli samples/factura_001.png
    python -m ocr_doc_extract.cli samples/factura_001.png --json
    ocr-doc-extract samples/factura_001.png --json
"""

from __future__ import annotations

import argparse
import json
import sys

from .ocr import OcrError
from .pipeline import extract_document
from .preprocess import UnreadableImageError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ocr-doc-extract",
        description="Extrae campos estructurados (folio, fecha, RFC, importes) "
        "de una imagen de documento con OpenCV + Tesseract.",
    )
    parser.add_argument("image", help="ruta a la imagen del documento (PNG/JPG)")
    parser.add_argument("--lang", default="spa+eng", help="idiomas de Tesseract (def: spa+eng)")
    parser.add_argument("--psm", type=int, default=6, help="modo de segmentación de Tesseract (def: 6)")
    parser.add_argument("--json", action="store_true", help="imprime el resultado como JSON")
    return parser


def _format_text(result: dict) -> str:
    lines = [
        f"folio:     {result['folio']}",
        f"fecha:     {result['fecha']}",
        f"rfc:       {result['rfc']}",
        f"subtotal:  {result['subtotal']}",
        f"iva:       {result['iva']}",
        f"total:     {result['total']}",
        f"consistente (subtotal + IVA = total): {'sí' if result['consistent'] else 'no'}",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = extract_document(args.image, lang=args.lang, psm=args.psm)
    except FileNotFoundError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except UnreadableImageError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except OcrError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 3

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(_format_text(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
