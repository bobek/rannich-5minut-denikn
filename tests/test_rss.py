import sys
import os
import xml.etree.ElementTree as ET
from datetime import date

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import (
    FEED_URL,
    DateNotAvailableError,
    fetch_latest_overview_url,
    http_get,
    parse_rss_for_latest_link,
    parse_rss_item_date,
)


def test_fetch_rss_feed_returns_xml():
    response = http_get(FEED_URL)
    assert response.status_code == 200
    assert "<rss" in response.text or "<channel" in response.text


def test_parse_rss_finds_link_for_target_date(article_url):
    assert isinstance(article_url, str)
    assert len(article_url) > 0
    assert article_url.startswith("https://")


def test_parse_rss_returns_none_for_future_date(rss_feed_text):
    result = parse_rss_for_latest_link(rss_feed_text, date(2099, 1, 1))
    assert result is None


def test_parse_rss_item_date_extracts_dates(rss_feed_text):
    root = ET.fromstring(rss_feed_text)
    channel = root.find("channel")
    if channel is None:
        channel = root.find("{*}channel")
    assert channel is not None

    items = channel.findall("item") + channel.findall("{*}item")
    assert len(items) > 0

    dates = [parse_rss_item_date(item) for item in items]
    non_none_dates = [d for d in dates if d is not None]
    assert len(non_none_dates) > 0
    for d in non_none_dates:
        assert isinstance(d, date)


def test_fetch_latest_overview_url_raises_for_missing_date():
    with pytest.raises(DateNotAvailableError):
        fetch_latest_overview_url(target_date=date(2099, 1, 1))
