import shutil
from datetime import date, timedelta

import pytest

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import (
    FEED_URL,
    fetch_article,
    fetch_latest_overview_url,
    http_get,
    parse_rss_for_latest_link,
)


def _recent_weekday():
    """Return today, or the most recent weekday if today is weekend and feed might be empty."""
    today = date.today()
    # Try today first, then go backwards up to 3 days
    for offset in range(4):
        candidate = today - timedelta(days=offset)
        if candidate.weekday() < 5:  # Mon-Fri
            return candidate
    return today


@pytest.fixture(scope="session")
def target_date():
    return _recent_weekday()


@pytest.fixture(scope="session")
def rss_feed_text():
    try:
        response = http_get(FEED_URL)
        return response.text
    except Exception as exc:
        pytest.skip(f"DeníkN feed unreachable: {exc}")


@pytest.fixture(scope="session")
def article_url(rss_feed_text, target_date):
    url = parse_rss_for_latest_link(rss_feed_text, target_date)
    if not url:
        # Try previous days if target date not in feed
        for offset in range(1, 7):
            candidate = target_date - timedelta(days=offset)
            url = parse_rss_for_latest_link(rss_feed_text, candidate)
            if url:
                return url
        pytest.skip(f"No RSS entry found for {target_date} or recent days")
    return url


@pytest.fixture(scope="session")
def article_html(article_url):
    try:
        response = http_get(article_url)
        return response.text
    except Exception as exc:
        pytest.skip(f"DeníkN article page unreachable: {exc}")


@pytest.fixture(scope="session")
def article(article_url):
    try:
        return fetch_article(article_url)
    except Exception as exc:
        pytest.skip(f"Could not fetch article: {exc}")


@pytest.fixture(scope="session")
def typst_available():
    if shutil.which("typst") is None:
        pytest.skip("typst not found on PATH")
    return True
