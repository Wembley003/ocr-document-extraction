"""Fixtures compartidas: ruta a src y a las muestras con su ground truth."""

import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)


@pytest.fixture
def samples_dir():
    return os.path.join(ROOT, "samples")


@pytest.fixture
def ground_truth(samples_dir):
    with open(os.path.join(samples_dir, "ground_truth.json"), encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def sample_path(samples_dir):
    def _get(name: str) -> str:
        return os.path.join(samples_dir, name)

    return _get
