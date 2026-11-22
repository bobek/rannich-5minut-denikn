# Generative Separators Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the plain `#separator()` hairline with 11 seeded generative designs.

**Architecture:** `separators.typ` holds the Typst drawing code and `separator(seed:, index:)`. `main.py` inlines that file into every generated `.typ` and emits one `#separator(seed: YYYYMMDD, index: i)` between consecutive items.

**Tech Stack:** Python 3.12, Typst 0.15 (`curve`, `polygon`, `circle`, `place`), pytest.

**Spec:** `docs/superpowers/specs/2026-11-22-generative-separators-design.md`

## Global Constraints

- Separator box: `60%` of column width, `10pt` tall, centred; gaps `0.1em` above/below as today.
- Black ink only; strokes ≥ 0.25pt.
- Designs in this order (index 0–10): hand-drawn, wave, braid, coil, dots, waveform, ten-print, constellation, morse, fleuron, vine.
- Seed = article date as `YYYYMMDD` int, `0` when unknown.
- Source of the drawings: prototype `gallery.typ` from the brainstorming session (copied into the repo in Task 1).

## Review Focus

- Article with no date → must still compile (seed 0). Test in Task 2.
- Article with a single item → no separator at all. Test in Task 2.
- Running from another working directory (systemd uses `/tmp`) → `separators.typ` found relative to `main.py`, not cwd. Test in Task 2.
- 12+ items → designs cycle without consecutive repeats and the page compiles. Test in Task 1 (Typst-side) and Task 2 (compile).
- Wave/braid with neighbouring seeds look nearly identical in the prototype → integer hash in Task 1; checked visually.

---

### Task 1: `separators.typ` with seeded design selection

**Files:**
- Create: `separators.typ`
- Test: `tests/test_separators.py`

**Interfaces:**
- Produces: Typst `#let separator(seed: 0, index: 0)` returning centred content; Typst `#let separator-design(seed, index) -> int` (0–10).

- [ ] **Step 1: Failing test** `test_consecutive_separators_use_different_designs`: write a `.typ` that `#include`s nothing but reads `separators.typ` content + `#let ds = range(30).map(i => separator-design(20260106, i))` and `#assert(ds.windows…)` — implemented as a Typst `#for i in range(29) { assert(ds.at(i) != ds.at(i + 1)) }` plus `assert(ds.slice(0, 11).dedup().len() == 11)` after sorting; compile with `typst compile` in `tmp_path`; expect exit 0. Skip if typst missing.
- [ ] **Step 2: Run** `uv run --with pytest --with requests pytest tests/test_separators.py -v` → FAIL (file missing).
- [ ] **Step 3: Implement** `separators.typ`: integer hash `rnd(seed, i) -> float in [0,1)` via three LCG rounds mod 2^31 (a=1103515245, c=12345); `separator-design`: `h = hash(seed)`, `step = 1 + rem(h, 10)`, `rem(h + index * step, 11)`; port the 11 designs from the prototype with detail seed `seed * 1009 + index`.
- [ ] **Step 4: Run** test → PASS.
- [ ] **Step 5: Commit** `feat: add seeded generative separator designs`.

### Task 2: Emit seeded separators from `format_typst`

**Files:**
- Modify: `main.py` (`format_typst`, new `separator_seed`, new `load_separators_source`)
- Test: `tests/test_typst.py`

**Interfaces:**
- Consumes: `separator(seed:, index:)` from Task 1.
- Produces: `separator_seed(date_value) -> int`; `load_separators_source() -> str` (reads `Path(__file__).parent / "separators.typ"`).

- [ ] **Step 1: Failing tests** (offline, synthetic articles):
  - `test_separator_seed_from_iso_datetime`: `separator_seed("2026-01-06T05:00:00+01:00") == 20260106`
  - `test_separator_seed_without_date_is_zero`: `separator_seed(None) == 0`
  - `test_separators_between_items_only`: 3 items → output contains `#separator(seed: 20260106, index: 0)` and `index: 1`, not `index: 2`.
  - `test_single_item_has_no_separator`: `"#separator(" not in output`.
  - `test_output_is_deterministic`: two calls equal.
  - `test_many_items_compile_from_other_cwd` (typst): 15 items, no date, `monkeypatch.chdir(tmp_path)`, compile → PDF exists.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement**: replace the inline `#let separator(...)` block with `load_separators_source()`; loop emits `#separator(seed: S, index: i)` only when `index < len(items) - 1`.
- [ ] **Step 4: Run full suite** `uv run --with pytest --with requests pytest tests/ -v` → PASS.
- [ ] **Step 5: Visual check**: `./main.py --dry -d <recent date>`, render PNG, eyeball.
- [ ] **Step 6: Commit** `feat: use generative separators in printed overview`.
