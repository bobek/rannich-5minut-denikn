import subprocess
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import (
    escape_typst_text,
    format_typst,
)


def test_format_typst_produces_valid_output(article):
    result = format_typst(article)
    assert isinstance(result, str)
    assert len(result) > 0
    assert "#set page" in result
    assert "#set text" in result
    escaped_title = escape_typst_text(article["title"])
    assert escaped_title in result


def test_format_typst_with_qr_code(article):
    result = format_typst(article, include_qr_code=True)
    assert "@preview/cades" in result
    assert "#qr-code(" in result


def test_format_typst_without_qr_code(article):
    result = format_typst(article, include_qr_code=False)
    assert "qr-code" not in result


def test_format_typst_escapes_special_characters():
    fake_article = {
        "title": "Test #1 [special] *chars*",
        "date": "2026-01-06",
        "url": "https://example.com",
        "body": "Hello #world [test]",
        "items": [],
    }
    result = format_typst(fake_article)
    assert "\\#" in result
    assert "\\[" in result


def test_typst_compiles_to_pdf(article, typst_available, tmp_path):
    content = format_typst(article)
    typ_file = tmp_path / "test.typ"
    typ_file.write_text(content, encoding="utf-8")
    subprocess.run(["typst", "compile", str(typ_file)], check=True)
    pdf_file = tmp_path / "test.pdf"
    assert pdf_file.exists()
    assert pdf_file.stat().st_size > 0


def test_typst_with_qr_code_compiles_to_pdf(article, typst_available, tmp_path):
    content = format_typst(article, include_qr_code=True)
    typ_file = tmp_path / "test.typ"
    typ_file.write_text(content, encoding="utf-8")
    subprocess.run(["typst", "compile", str(typ_file)], check=True)
    pdf_file = tmp_path / "test.pdf"
    assert pdf_file.exists()
    assert pdf_file.stat().st_size > 0
