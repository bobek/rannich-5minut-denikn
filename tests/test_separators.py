import subprocess
from pathlib import Path

SEPARATORS = Path(__file__).resolve().parent.parent / "separators.typ"


def compile_with_separators(tmp_path, body):
    typ_file = tmp_path / "check.typ"
    typ_file.write_text(
        SEPARATORS.read_text(encoding="utf-8") + "\n" + body, encoding="utf-8"
    )
    return subprocess.run(
        ["typst", "compile", str(typ_file)], capture_output=True, text=True
    )


def test_consecutive_separators_use_different_designs(typst_available, tmp_path):
    result = compile_with_separators(
        tmp_path,
        """
#for seed in (0, 20260106, 20261122, 99991231) {
  let ds = range(30).map(i => separator-design(seed, i))
  for i in range(29) { assert(ds.at(i) != ds.at(i + 1)) }
}
""",
    )
    assert result.returncode == 0, result.stderr


def test_first_eleven_separators_cover_every_design(typst_available, tmp_path):
    result = compile_with_separators(
        tmp_path,
        """
#for seed in (0, 20260106, 20261122, 99991231) {
  let ds = range(11).map(i => separator-design(seed, i))
  assert.eq(ds.sorted(), range(11))
}
""",
    )
    assert result.returncode == 0, result.stderr


def test_every_design_renders(typst_available, tmp_path):
    result = compile_with_separators(
        tmp_path,
        "#for i in range(22) { separator(seed: 20260106, index: i) }\n",
    )
    assert result.returncode == 0, result.stderr
    assert (tmp_path / "check.pdf").stat().st_size > 0
