# ocr-doc-extract — Extracción de datos de documentos con OCR

Librería y CLI en Python que extrae campos estructurados de imágenes de
documentos (facturas y recibos): **folio, fecha, RFC, subtotal, IVA y total**,
con validación de cada campo y verificación aritmética
(subtotal + IVA = total).

Pipeline: **OpenCV** (escala de grises, escalado, binarización Otsu,
corrección de sesgo/deskew) → **Tesseract OCR** → extracción por regex con
validación (formato de RFC, fecha real, importes numéricos).

## Instalación

Requisito del sistema: Tesseract con idioma español.

```bash
sudo apt-get install tesseract-ocr tesseract-ocr-spa
```

```bash
python -m venv ocr-venv
source ocr-venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

## Uso

```bash
# Salida legible
ocr-doc-extract samples/factura_001.png

# Salida JSON (incluye el texto OCR crudo en "raw_text")
ocr-doc-extract samples/factura_001.png --json

# Con tu propia imagen (PNG o JPG)
ocr-doc-extract /ruta/a/tu_factura.png --json
```

También funciona sin instalar el paquete:

```bash
PYTHONPATH=src python -m ocr_doc_extract.cli samples/factura_001.png
```

Ejemplo de salida:

```
folio:     F-000123
fecha:     2026-12-10
rfc:       DEMO990101AB1
subtotal:  1000.0
iva:       160.0
total:     1160.0
consistente (subtotal + IVA = total): sí
```

## Resultados medidos

Medidos con `python evaluate.py` sobre las 4 muestras sintéticas incluidas
(`samples/`, 6 campos por muestra = 24 campos en total). Las muestras son
documentos **ficticios** renderizados localmente con PIL (empresa, RFC e
importes inventados); una de ellas está rotada 3° para probar el deskew.

| Campo    | Aciertos |
|----------|----------|
| folio    | 4/4      |
| fecha    | 4/4      |
| rfc      | 4/4      |
| subtotal | 4/4      |
| iva      | 4/4      |
| total    | 4/4      |
| **Global** | **24/24 = 100.0%** |

Tests: **30/30 en verde** (`pytest tests/`), cubriendo preprocesamiento,
extracción, precisión en las muestras, CLI end-to-end y manejo de imágenes
ilegibles.

## Límites (honestos)

- Las muestras son **sintéticas y limpias**: texto renderizado con fuente
  DejaVu, fondo blanco y alto contraste. La precisión de Tesseract en
  documentos reales depende de la calidad de la imagen (resolución, luz,
  sombras, arrugas, sellos, texto manuscrito).
- El extractor espera el formato de factura/recibo mexicano en español
  (etiquetas Folio, Fecha, RFC, Subtotal, IVA, Total). Otros formatos o
  idiomas necesitan ajustar los patrones de `src/ocr_doc_extract/extract.py`.
- El RFC se valida solo por formato (letras + fecha YYMMDD válida +
  homoclave); no verifica que exista ante el SAT.
- No es OCR de producción: no hay corrección de perspectiva, ni
  detección de tablas, ni manejo de documentos de varias páginas.
- Tesseract instalado por `apt` no sobrevive a un reemplazo de la VM;
  hay que reinstalarlo (`tesseract-ocr`, `tesseract-ocr-spa`).

## Estructura

```
src/ocr_doc_extract/
  preprocess.py   # OpenCV: grises, escalado, Otsu, deskew
  ocr.py          # Wrapper de Tesseract (pytesseract)
  extract.py      # Regex + validación de folio, fecha, RFC, importes
  pipeline.py     # preprocesado -> OCR -> campos
  cli.py          # CLI (texto o JSON)
samples/
  generate_samples.py  # Renderiza las muestras con PIL
  factura_001.png, factura_002.png, factura_003.png (rotada 3°), recibo_001.png
  ground_truth.json
tests/            # pytest: preprocesado, extracción, muestras, CLI
evaluate.py       # Precisión por campo sobre las muestras
```
