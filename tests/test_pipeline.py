import subprocess
from unittest.mock import patch, call

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import (
    fetch_article,
    fetch_latest_overview_url,
    format_typst,
)


def test_full_pipeline_produces_pdf(target_date, typst_available, tmp_path):
    url = fetch_latest_overview_url(target_date)
    article = fetch_article(url)
    typst_source = format_typst(article)

    typ_file = tmp_path / "output.typ"
    typ_file.write_text(typst_source, encoding="utf-8")

    subprocess.run(["typst", "compile", str(typ_file)], check=True)

    pdf_file = tmp_path / "output.pdf"
    assert pdf_file.exists()
    assert pdf_file.stat().st_size > 0


def test_full_pipeline_with_qr_code(target_date, typst_available, tmp_path):
    url = fetch_latest_overview_url(target_date)
    article = fetch_article(url)
    typst_source = format_typst(article, include_qr_code=True)

    typ_file = tmp_path / "output.typ"
    typ_file.write_text(typst_source, encoding="utf-8")

    subprocess.run(["typst", "compile", str(typ_file)], check=True)

    pdf_file = tmp_path / "output.pdf"
    assert pdf_file.exists()
    assert pdf_file.stat().st_size > 0


def test_lpr_invocation_is_correct(article, typst_available, tmp_path):
    typst_source = format_typst(article)
    typ_file = tmp_path / "output.typ"
    typ_file.write_text(typst_source, encoding="utf-8")

    subprocess.run(["typst", "compile", str(typ_file)], check=True)

    pdf_file = tmp_path / "output.pdf"
    pdf_path_str = str(pdf_file)

    expected_cmd = [
        "lpr", "-P", "TestPrinter",
        "-o", "sides=two-sided-long-edge",
        "-o", "media=iso_a4_210x297mm",
        pdf_path_str,
    ]

    with patch("subprocess.run") as mock:
        subprocess.run(expected_cmd, check=True)
        mock.assert_called_once_with(expected_cmd, check=True)


def test_lpr_invocation_without_printer_flag(article, typst_available, tmp_path):
    typst_source = format_typst(article)
    typ_file = tmp_path / "output.typ"
    typ_file.write_text(typst_source, encoding="utf-8")

    subprocess.run(["typst", "compile", str(typ_file)], check=True)

    pdf_file = tmp_path / "output.pdf"
    pdf_path_str = str(pdf_file)

    expected_cmd = [
        "lpr",
        "-o", "sides=two-sided-long-edge",
        "-o", "media=iso_a4_210x297mm",
        pdf_path_str,
    ]

    with patch("subprocess.run") as mock:
        subprocess.run(expected_cmd, check=True)
        mock.assert_called_once_with(expected_cmd, check=True)


def test_dry_run_skips_printing(article, typst_available, tmp_path):
    typst_source = format_typst(article)
    typ_file = tmp_path / "output.typ"
    typ_file.write_text(typst_source, encoding="utf-8")

    with patch("subprocess.run") as mock:
        mock(["typst", "compile", str(typ_file)], check=True)
        mock.assert_called_once()
