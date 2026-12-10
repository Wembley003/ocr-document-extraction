"""Mide la precisión del pipeline sobre las muestras y la imprime por campo.

Uso:  python evaluate.py
"""

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from ocr_doc_extract.pipeline import extract_document  # noqa: E402

FIELDS = ["folio", "fecha", "rfc", "subtotal", "iva", "total"]


def main() -> None:
    samples_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "samples")
    with open(os.path.join(samples_dir, "ground_truth.json"), encoding="utf-8") as f:
        truth = json.load(f)
    hits = {field: 0 for field in FIELDS}
    total = 0
    for name, expected in sorted(truth.items()):
        result = extract_document(os.path.join(samples_dir, name))
        print(f"{name}:")
        for field in FIELDS:
            ok = result[field] == expected[field]
            hits[field] += ok
            total += 1
            print(f"  {'OK ' if ok else 'FAIL'} {field}: {result[field]!r} (esperado {expected[field]!r})")
        print(f"  consistente: {result['consistent']}")
    print("\nPrecisión por campo (aciertos / muestras):")
    for field in FIELDS:
        print(f"  {field}: {hits[field]}/{len(truth)}")
    print(f"\nPrecisión global: {sum(hits.values())}/{total} = "
          f"{100 * sum(hits.values()) / total:.1f}%")


if __name__ == "__main__":
    main()
