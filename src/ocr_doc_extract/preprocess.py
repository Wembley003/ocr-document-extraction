"""Image preprocessing for OCR with OpenCV.

Pipeline: load -> grayscale -> upscale (if small) -> denoise ->
Otsu binarization -> deskew. Each step is a small pure function so it
can be tested in isolation.
"""

from __future__ import annotations

import cv2
import numpy as np


class UnreadableImageError(ValueError):
    """Raised when a file cannot be decoded as an image."""


def load_image(path: str) -> np.ndarray:
    """Load an image file as a BGR array.

    Raises:
        FileNotFoundError: if the path does not exist.
        UnreadableImageError: if the file exists but is not a decodable image.
    """
    img = cv2.imread(path, cv2.IMREAD_COLOR)
    if img is None:
        import os

        if not os.path.exists(path):
            raise FileNotFoundError(f"no existe el archivo: {path}")
        raise UnreadableImageError(f"no se pudo decodificar como imagen: {path}")
    return img


def to_grayscale(img: np.ndarray) -> np.ndarray:
    """Convert a BGR image to single-channel grayscale."""
    if img.ndim == 2:
        return img
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)


def upscale(img: np.ndarray, min_height: int = 1000) -> np.ndarray:
    """Upscale small images so Tesseract gets enough pixels per character.

    Images shorter than ``min_height`` are scaled up 2x with cubic
    interpolation; larger images are returned unchanged.
    """
    if img.shape[0] >= min_height:
        return img
    return cv2.resize(img, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)


def binarize(gray: np.ndarray) -> np.ndarray:
    """Binarize a grayscale image with Otsu's threshold (after a light denoise)."""
    denoised = cv2.medianBlur(gray, 3)
    _, binary = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return binary


def estimate_skew_angle(binary: np.ndarray) -> float:
    """Estimate the skew angle (degrees) of a binarized document image.

    Uses the minimum-area rectangle around the foreground (text) pixels.
    Returns an angle in (-45, 45]; 0 means no skew. Positive means the
    text is rotated counter-clockwise (OpenCV convention).
    """
    coords = np.column_stack(np.where(binary < 128))
    if len(coords) < 10:
        return 0.0
    rect = cv2.minAreaRect(coords)
    angle = rect[-1]
    # minAreaRect returns angles in [-90, 0); convert to (-45, 45].
    if angle < -45:
        angle = 90 + angle
    return float(angle)


def deskew(img: np.ndarray, angle: float) -> np.ndarray:
    """Rotate an image by ``angle`` degrees to correct skew."""
    if abs(angle) < 0.1:
        return img
    h, w = img.shape[:2]
    center = (w / 2.0, h / 2.0)
    matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
    return cv2.warpAffine(
        img, matrix, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE
    )


def preprocess(path: str) -> np.ndarray:
    """Full pipeline: load a document image and return a clean binary image.

    The returned image is ready to feed to Tesseract.
    """
    img = load_image(path)
    gray = to_grayscale(img)
    gray = upscale(gray)
    binary = binarize(gray)
    angle = estimate_skew_angle(binary)
    if abs(angle) >= 0.5:
        # estimate_skew_angle is positive for counter-clockwise skew, so
        # rotate back by the negative angle (OpenCV rotates counter-clockwise
        # for positive angles). Re-binarize afterwards: the warp interpolates
        # and would otherwise leave intermediate gray values.
        binary = binarize(deskew(binary, -angle))
    return binary
