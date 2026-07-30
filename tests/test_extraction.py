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


# A captioned photo inside a minute ends with a bare <br>, which HTMLParser
# reports as a start tag with no matching end tag. Depth tracking must not
# treat it as an open element, or every later minute is merged into this one.
CAPTIONED_PHOTO_HTML = """
<div class="wp-block-dn-newsletter-r5m-group">
  <div class="wp-block-dn-newsletter-r5m-minute">
    <p>First minute.</p>
    <figure><img src="a.jpg"/><figcaption>Photo credit:<br>Someone</figcaption></figure>
  </div>
  <div class="wp-block-dn-newsletter-r5m-minute">
    <p>Second minute.</p>
    <ul><li>Second bullet.</li></ul>
  </div>
</div>
"""


def test_minute_with_captioned_photo_does_not_swallow_next_minute():
    items = extract_newsletter_minutes(CAPTIONED_PHOTO_HTML)
    assert len(items) == 2
    assert "Second minute." not in items[0]["text"]
    assert "Second minute." in items[1]["text"]
    assert items[1]["bullets"] == ["Second bullet."]


def test_group_extractor_closes_group_containing_captioned_photo():
    groups = extract_newsletter_groups(CAPTIONED_PHOTO_HTML)
    assert len(groups) == 1
    assert groups[0].rstrip().endswith("</div>")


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
