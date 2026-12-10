"""Tests de preprocesamiento con OpenCV (escala de grises, binarización, deskew)."""

import numpy as np
import pytest

from ocr_doc_extract.preprocess import (
    UnreadableImageError,
    binarize,
    deskew,
    estimate_skew_angle,
    load_image,
    preprocess,
    to_grayscale,
    upscale,
)


def test_load_image_ok(sample_path):
    img = load_image(sample_path("factura_001.png"))
    assert img.ndim == 3  # BGR
    assert img.shape[0] > 500 and img.shape[1] > 500


def test_load_image_missing(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_image(str(tmp_path / "no_existe.png"))


def test_load_image_corrupt(tmp_path):
    bad = tmp_path / "basura.png"
    bad.write_bytes(b"esto no es una imagen, son bytes aleatorios\x00\x01\x02")
    with pytest.raises(UnreadableImageError):
        load_image(str(bad))


def test_to_grayscale(sample_path):
    gray = to_grayscale(load_image(sample_path("factura_001.png")))
    assert gray.ndim == 2


def test_upscale_small_image_is_doubled():
    small = np.zeros((100, 200, 3), dtype=np.uint8)
    assert upscale(small).shape == (200, 400, 3)


def test_upscale_large_image_unchanged():
    big = np.zeros((1500, 1200, 3), dtype=np.uint8)
    assert upscale(big).shape == (1500, 1200, 3)


def test_binarize_only_black_and_white(sample_path):
    binary = binarize(to_grayscale(load_image(sample_path("factura_001.png"))))
    assert set(np.unique(binary).tolist()) <= {0, 255}


def test_estimate_skew_angle_detects_rotation(sample_path):
    binary = binarize(to_grayscale(load_image(sample_path("factura_003.png"))))
    angle = estimate_skew_angle(binary)
    # La muestra 003 se generó rotada 3 grados en sentido antihorario.
    assert 2.0 < abs(angle) < 4.0


def test_estimate_skew_angle_straight_sample(sample_path):
    binary = binarize(to_grayscale(load_image(sample_path("factura_001.png"))))
    assert abs(estimate_skew_angle(binary)) < 0.5


def test_deskew_reduces_skew(sample_path):
    binary = binarize(to_grayscale(load_image(sample_path("factura_003.png"))))
    angle = estimate_skew_angle(binary)
    fixed = deskew(binary, -angle)
    assert abs(estimate_skew_angle(fixed)) < 0.5


def test_preprocess_returns_clean_binary(sample_path):
    out = preprocess(sample_path("factura_003.png"))
    assert out.ndim == 2
    assert set(np.unique(out).tolist()) <= {0, 255}
    # Tras el pipeline completo, el sesgo residual es despreciable.
    assert abs(estimate_skew_angle(out)) < 0.5
