from pathlib import Path

import pytest
import requests

import tracker

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.mark.parametrize("page", sorted(FIXTURES.glob("*.html")), ids=lambda p: p.name)
def test_every_saved_page_parses(page):
    item = tracker.parse_product(page.read_text(encoding="utf-8"))
    assert item["title"] and item["price"] > 0


def test_clean_price():
    assert tracker.clean_price("₹1,299.50") == (1299.5, "INR")
    with pytest.raises(ValueError):
        tracker.clean_price("Out of stock")


def test_layout_change_fails_loudly():
    with pytest.raises(ValueError):
        tracker.parse_product("<h1>New design</h1>")


def test_fetch_retries_with_backoff():
    waits = []

    def always_down(*args, **kwargs):
        raise requests.ConnectionError("down")

    with pytest.raises(requests.ConnectionError):
        tracker.fetch("http://x", get=always_down, sleep=waits.append)
    assert waits == [1, 2]


def test_same_day_is_not_duplicated():
    db = tracker.connect(":memory:")
    for price in (10.0, 9.0):
        tracker.save(db, "u", {"title": "t", "price": price, "currency": "GBP"}, "2026-01-01")
    assert db.execute("SELECT price FROM prices").fetchall() == [(9.0,)]
