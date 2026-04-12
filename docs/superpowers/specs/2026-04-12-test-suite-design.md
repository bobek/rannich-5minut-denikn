# Test Suite Design: rannich-5minut

**Date:** 2026-04-12
**Status:** Approved

## Overview

A pytest-based test suite for the rannich-5minut newsletter pipeline. The suite
is **mostly online** — it hits the real DennikN RSS feed and website, invokes
real `typst compile`, and only mocks the `lpr` print command.

### Design Decisions

- **Framework:** pytest
- **Test isolation:** online-first; real HTTP, real Typst compilation
- **Print command:** `lpr` is the only mocked dependency (destructive/irreversible)
- **Test data:** live-fetched from DennikN on every run (no fixtures/snapshots)
- **Scope:** integration and HTML extraction focus; trivial utility functions skipped
- **Structure:** one test file per layer + shared `conftest.py`

## File Structure

```
tests/
  conftest.py          # session-scoped fixtures (live data)
  test_rss.py          # RSS feed fetching & date parsing
  test_extraction.py   # HTML extractors against live content
  test_typst.py        # Typst formatting + PDF compilation
  test_pipeline.py     # End-to-end: RSS -> article -> PDF (lpr mocked)
```

## Shared Fixtures (`conftest.py`)

Session-scoped fixtures that fetch live data once per test run:

| Fixture           | Scope   | Description                                              |
|-------------------|---------|----------------------------------------------------------|
| `target_date`     | session | Today or most recent weekday (newsletters are daily)     |
| `rss_feed_text`   | session | Live RSS XML from `FEED_URL`                             |
| `article_url`     | session | URL extracted from RSS for `target_date`                 |
| `article_html`    | session | Full HTML of the newsletter article page                 |
| `article`         | session | Parsed article dict from `fetch_article()`               |

Fixtures cascade: `rss_feed_text` -> `article_url` -> `article_html` -> `article`.
The suite makes ~2 HTTP requests total. If the feed or site is unreachable, fixtures
call `pytest.skip()` with a clear message rather than cascading cryptic failures.

## Test Modules

### `test_rss.py` — RSS Feed & Date Parsing

| Test                                             | What it verifies                                                             |
|--------------------------------------------------|------------------------------------------------------------------------------|
| `test_fetch_rss_feed_returns_xml`                | `http_get(FEED_URL)` succeeds, response contains `<rss` or `<channel`       |
| `test_parse_rss_finds_link_for_target_date`      | `parse_rss_for_latest_link()` returns a URL starting with `https://`         |
| `test_parse_rss_returns_none_for_future_date`    | A date far in the future returns `None`                                      |
| `test_parse_rss_item_date_extracts_dates`        | At least one RSS item yields a `date` object                                 |
| `test_fetch_latest_overview_url_raises_for_missing_date` | Future date raises `DateNotAvailableError`                            |

### `test_extraction.py` — HTML Content Extraction

| Test                                             | What it verifies                                                             |
|--------------------------------------------------|------------------------------------------------------------------------------|
| `test_extract_title_returns_nonempty_string`     | `extract_title()` returns a non-empty string                                 |
| `test_extract_json_ld_article_finds_metadata`    | `extract_json_ld_article()` returns dict with `title` or `body`              |
| `test_newsletter_minute_extractor_finds_items`   | `extract_newsletter_minutes()` returns a non-empty list                      |
| `test_newsletter_minute_items_have_text_or_bullets` | Each item has non-empty `text` or non-empty `bullets`                     |
| `test_newsletter_group_extractor_finds_groups`   | `extract_newsletter_groups()` returns at least one group                     |
| `test_article_text_extractor_fallback`           | `ArticleTextExtractor` produces output from live HTML                        |
| `test_fetch_article_returns_complete_structure`   | Article dict has all keys (`url`, `title`, `date`, `body`, `items`) non-empty |

### `test_typst.py` — Typst Formatting & Compilation

| Test                                             | What it verifies                                                             |
|--------------------------------------------------|------------------------------------------------------------------------------|
| `test_format_typst_produces_valid_output`        | Output contains expected markers (`#set page`, `#set text`, title)           |
| `test_format_typst_with_qr_code`                 | QR code import and `#qr-code(` call present                                 |
| `test_format_typst_without_qr_code`              | No `qr-code` references when disabled                                       |
| `test_format_typst_escapes_special_characters`   | Typst-special chars in input appear escaped in output                        |
| `test_typst_compiles_to_pdf`                     | `typst compile` exits 0, PDF exists and is non-empty. Skips if no `typst`.  |
| `test_typst_with_qr_code_compiles_to_pdf`        | Same with `include_qr_code=True` (verifies `cades` package works)           |

### `test_pipeline.py` — End-to-End Pipeline

| Test                                             | What it verifies                                                             |
|--------------------------------------------------|------------------------------------------------------------------------------|
| `test_full_pipeline_produces_pdf`                | RSS -> article -> Typst -> PDF. All live, no mocks. Skips if no `typst`.    |
| `test_full_pipeline_with_qr_code`                | Same with QR code enabled.                                                  |
| `test_lpr_invocation_is_correct`                 | Mocked `subprocess.run` called with correct lpr args and printer flag        |
| `test_lpr_invocation_without_printer_flag`       | lpr command omits `-P` when no printer specified                             |
| `test_dry_run_skips_printing`                    | `--dry` path only calls `typst compile`, never `lpr`                         |

## Dependencies

Add to the project (or run via `uv run --with pytest`):

- `pytest` — test framework

No other test dependencies needed (no mocking libraries beyond `unittest.mock`).

## Running

```bash
# all tests
uv run --with pytest pytest tests/

# single layer
uv run --with pytest pytest tests/test_rss.py

# verbose
uv run --with pytest pytest tests/ -v
```

## Failure Modes

- **Network unreachable:** session fixtures skip with message "DennikN feed/site unreachable"
- **Newsletter not yet published (early morning):** `target_date` fixture falls back to yesterday
- **`typst` not installed:** compilation tests skip with "typst not found on PATH"
- **Site structure changed:** extraction tests fail, signaling the parsers need updating
