import subprocess
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import (
    escape_typst_text,
    format_typst,
    separator_seed,
)


def make_article(item_count, date="2026-01-06T05:00:00+01:00"):
    return {
        "title": "Test",
        "date": date,
        "url": "https://example.com",
        "body": "",
        "items": [
            {"text": f"Item {i}", "bullets": [f"Bullet {i}"]}
            for i in range(item_count)
        ],
    }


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


def test_separator_seed_from_iso_datetime():
    assert separator_seed("2026-01-06T05:00:00+01:00") == 20260106


def test_separator_seed_without_date_is_zero():
    assert separator_seed(None) == 0


def test_separators_between_items_only():
    result = format_typst(make_article(3))
    assert "#separator(seed: 20260106, index: 0)" in result
    assert "#separator(seed: 20260106, index: 1)" in result
    assert "index: 2)" not in result


def test_single_item_has_no_separator():
    assert "#separator(" not in format_typst(make_article(1))


def test_output_is_deterministic():
    assert format_typst(make_article(5)) == format_typst(make_article(5))


def test_many_items_compile_from_other_cwd(typst_available, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    content = format_typst(make_article(15, date=None))
    typ_file = tmp_path / "many.typ"
    typ_file.write_text(content, encoding="utf-8")
    subprocess.run(["typst", "compile", str(typ_file)], check=True)
    assert (tmp_path / "many.pdf").stat().st_size > 0


def test_plain_separators_option_uses_simple_line():
    result = format_typst(make_article(3), plain_separators=True)
    assert result.count("#separator(plain: true)") == 2
    assert "#separator(seed:" not in result


def test_plain_separators_compile(typst_available, tmp_path):
    content = format_typst(make_article(3), plain_separators=True)
    typ_file = tmp_path / "plain.typ"
    typ_file.write_text(content, encoding="utf-8")
    subprocess.run(["typst", "compile", str(typ_file)], check=True)
    assert (tmp_path / "plain.pdf").stat().st_size > 0


def test_escape_typst_text_escapes_twitter_handle():
    assert escape_typst_text("(@ZelenskyyUa)") == "(\\@ZelenskyyUa)"


def test_typst_with_twitter_handle_compiles_to_pdf(article, typst_available, tmp_path):
    article = dict(article, body="— Volodymyr Zelenskyy (@ZelenskyyUa) December 2, 2026")
    content = format_typst(article)
    typ_file = tmp_path / "test.typ"
    typ_file.write_text(content, encoding="utf-8")
    subprocess.run(["typst", "compile", str(typ_file)], check=True)
    assert (tmp_path / "test.pdf").exists()
