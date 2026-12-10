"""Genera las imágenes de muestra (facturas/recibo sintéticos) con PIL.

Las muestras son documentos FICTICIOS renderizados localmente: la empresa,
el RFC y los importes son inventados y no corresponden a ningún documento
real. Sirven solo para medir la precisión del pipeline.
"""

from __future__ import annotations

import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def _fonts(body_px: int):
    return (
        ImageFont.truetype(FONT_BOLD, int(body_px * 1.25)),
        ImageFont.truetype(FONT_BOLD, int(body_px * 1.05)),
        ImageFont.truetype(FONT, body_px),
        ImageFont.truetype(FONT, int(body_px * 0.85)),
    )


def render_invoice(path: str, data: dict, rotate_deg: float = 0.0) -> None:
    title_f, section_f, body_f, small_f = _fonts(40)
    W, H = 1400, 1080
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    y = 60
    d.text((70, y), data["empresa"], font=title_f, fill="black")
    y += 80
    d.text((70, y), data["tipo"], font=section_f, fill="black")
    y += 90
    d.line([(70, y), (W - 70, y)], fill="black", width=3)
    y += 30
    for label, value in [
        ("Folio", data["folio"]),
        ("Fecha", data["fecha_texto"]),
        ("RFC", data["rfc"]),
        ("Cliente", data["cliente"]),
    ]:
        d.text((70, y), f"{label}: {value}", font=body_f, fill="black")
        y += 62
    y += 20
    d.line([(70, y), (W - 70, y)], fill="black", width=2)
    y += 25
    d.text((70, y), "Concepto", font=section_f, fill="black")
    d.text((700, y), "Cantidad", font=section_f, fill="black")
    d.text((950, y), "Precio", font=section_f, fill="black")
    d.text((1150, y), "Importe", font=section_f, fill="black")
    y += 70
    for concepto, cant, precio, importe in data["items"]:
        d.text((70, y), concepto, font=body_f, fill="black")
        d.text((700, y), str(cant), font=body_f, fill="black")
        d.text((950, y), f"${precio:,.2f}", font=body_f, fill="black")
        d.text((1150, y), f"${importe:,.2f}", font=body_f, fill="black")
        y += 62
    y += 20
    d.line([(70, y), (W - 70, y)], fill="black", width=2)
    y += 25
    d.text((950, y), f"Subtotal: ${data['subtotal']:,.2f}", font=body_f, fill="black")
    y += 62
    d.text((950, y), f"IVA (16%): ${data['iva']:,.2f}", font=body_f, fill="black")
    y += 62
    d.text((950, y), f"Total: ${data['total']:,.2f}", font=section_f, fill="black")
    y += 110
    d.text((70, y), "Gracias por su compra.", font=small_f, fill="black")
    if rotate_deg:
        img = img.rotate(rotate_deg, resample=Image.BICUBIC, fillcolor="white")
    img.save(path)


SAMPLES = [
    {
        "file": "factura_001.png",
        "tipo": "FACTURA",
        "empresa": "Papeleria Demo S.A. de C.V.",
        "folio": "F-000123",
        "fecha_texto": "10/12/2026",
        "fecha": "2026-12-10",
        "rfc": "DEMO990101AB1",
        "cliente": "Juan Perez Lopez",
        "items": [
            ("Papel bond A4 (paquete)", 10, 45.00, 450.00),
            ("Toner negro", 1, 350.00, 350.00),
            ("Plumas (caja)", 4, 50.00, 200.00),
        ],
        "subtotal": 1000.00,
        "iva": 160.00,
        "total": 1160.00,
    },
    {
        "file": "factura_002.png",
        "tipo": "FACTURA",
        "empresa": "Computo Demo S.A. de C.V.",
        "folio": "A-20458",
        "fecha_texto": "05/11/2026",
        "fecha": "2026-11-05",
        "rfc": "COMR880515XY2",
        "cliente": "Maria Garcia Ruiz",
        "items": [
            ("Monitor 24 pulgadas", 2, 1850.00, 3700.00),
            ("Teclado mecanico", 1, 850.50, 850.50),
            ("Mouse optico", 3, 100.00, 300.00),
        ],
        "subtotal": 4850.50,
        "iva": 776.08,
        "total": 5626.58,
    },
    {
        "file": "factura_003.png",
        "tipo": "FACTURA",
        "empresa": "Tecnologia Demo S.A. de C.V.",
        "folio": "B-77120",
        "fecha_texto": "22/09/2026",
        "fecha": "2026-09-22",
        "rfc": "SERV750320CD3",
        "cliente": "Carlos Mendoza Diaz",
        "items": [
            ("Laptop 14 pulgadas", 1, 9800.00, 9800.00),
            ("Memoria RAM 16 GB", 2, 950.00, 1900.00),
            ("Disco SSD 1 TB", 1, 640.00, 640.00),
        ],
        "subtotal": 12340.00,
        "iva": 1974.40,
        "total": 14314.40,
        "rotate": 3.0,
    },
    {
        "file": "recibo_001.png",
        "tipo": "RECIBO",
        "empresa": "Servicios Demo S.A. de C.V.",
        "folio": "R-00987",
        "fecha_texto": "01/12/2026",
        "fecha": "2026-12-01",
        "rfc": "PERS820707EF4",
        "cliente": "Ana Torres Vega",
        "items": [
            ("Servicio de limpieza", 1, 500.00, 500.00),
            ("Insumos", 1, 250.00, 250.00),
        ],
        "subtotal": 750.00,
        "iva": 120.00,
        "total": 870.00,
    },
]


def main() -> None:
    truth = {}
    for sample in SAMPLES:
        path = os.path.join(HERE, sample["file"])
        render_invoice(path, sample, rotate_deg=sample.get("rotate", 0.0))
        truth[sample["file"]] = {
            "folio": sample["folio"],
            "fecha": sample["fecha"],
            "rfc": sample["rfc"],
            "subtotal": sample["subtotal"],
            "iva": sample["iva"],
            "total": sample["total"],
        }
        print("generada:", path)
    with open(os.path.join(HERE, "ground_truth.json"), "w", encoding="utf-8") as f:
        json.dump(truth, f, indent=2, ensure_ascii=False)
    print("ground truth:", os.path.join(HERE, "ground_truth.json"))


if __name__ == "__main__":
    main()
