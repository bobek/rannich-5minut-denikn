import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import (
    ArticleTextExtractor,
    extract_json_ld_article,
    extract_newsletter_groups,
    extract_newsletter_minutes,
    extract_title,
)


def test_extract_title_returns_nonempty_string(article_html):
    title = extract_title(article_html)
    assert isinstance(title, str)
    assert len(title) > 0


def test_extract_json_ld_article_finds_metadata(article_html):
    metadata = extract_json_ld_article(article_html)
    assert isinstance(metadata, dict)
    assert metadata.get("title") or metadata.get("body")


def test_newsletter_minute_extractor_finds_items(article_html):
    items = extract_newsletter_minutes(article_html)
    assert isinstance(items, list)
    assert len(items) > 0


def test_newsletter_minute_items_have_text_or_bullets(article_html):
    items = extract_newsletter_minutes(article_html)
    for item in items:
        assert item.get("text") or item.get("bullets"), (
            f"Item has neither text nor bullets: {item}"
        )


def test_newsletter_group_extractor_finds_groups(article_html):
    groups = extract_newsletter_groups(article_html)
    assert isinstance(groups, list)
    assert len(groups) >= 1


def test_article_text_extractor_fallback(article_html):
    extractor = ArticleTextExtractor()
    extractor.feed(article_html)
    extractor.flush_line()
    assert len(extractor.lines) > 0


def test_fetch_article_returns_complete_structure(article):
    for key in ("url", "title", "date", "body", "items"):
        assert key in article, f"Missing key: {key}"
        value = article[key]
        assert value, f"Key '{key}' is falsy: {value!r}"
