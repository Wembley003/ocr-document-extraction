"""Tests end-to-end del CLI (subproceso, como lo usaría un usuario)."""

import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV = dict(os.environ, PYTHONPATH=os.path.join(ROOT, "src"))


def run_cli(*args):
    return subprocess.run(
        [sys.executable, "-m", "ocr_doc_extract.cli", *args],
        capture_output=True, text=True, env=ENV, timeout=120,
    )


def test_cli_text_output(sample_path):
    proc = run_cli(sample_path("factura_001.png"))
    assert proc.returncode == 0, proc.stderr
    assert "F-000123" in proc.stdout
    assert "2026-12-10" in proc.stdout
    assert "1160.0" in proc.stdout


def test_cli_json_output_matches_ground_truth(sample_path, ground_truth):
    proc = run_cli(sample_path("factura_002.png"), "--json")
    assert proc.returncode == 0, proc.stderr
    result = json.loads(proc.stdout)
    expected = ground_truth["factura_002.png"]
    for field in ["folio", "fecha", "rfc", "subtotal", "iva", "total"]:
        assert result[field] == expected[field]
    assert result["consistent"] is True


def test_cli_rotated_sample(sample_path):
    proc = run_cli(sample_path("factura_003.png"), "--json")
    assert proc.returncode == 0, proc.stderr
    result = json.loads(proc.stdout)
    assert result["folio"] == "B-77120"
    assert result["total"] == 14314.40


def test_cli_missing_file(tmp_path):
    proc = run_cli(str(tmp_path / "no_existe.png"))
    assert proc.returncode == 2
    assert "no existe" in proc.stderr
    assert "Traceback" not in proc.stderr


def test_cli_corrupt_image_is_graceful(tmp_path):
    bad = tmp_path / "basura.png"
    bad.write_bytes(b"bytes que no son una imagen\x00\xff\xfe")
    proc = run_cli(str(bad))
    assert proc.returncode == 2
    assert "no se pudo decodificar" in proc.stderr
    assert "Traceback" not in proc.stderr
