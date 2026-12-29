"""Price Intelligence: fetch, parse and store product prices.

Usage: python tracker.py URL [URL ...]
"""
import logging
import re
import sqlite3
import sys
import time
from datetime import datetime, timezone

import requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "price-intelligence-student-project/0.1"}
CURRENCIES = {"£": "GBP", "₹": "INR", "$": "USD", "€": "EUR"}

SCHEMA = """
CREATE TABLE IF NOT EXISTS products(
    id INTEGER PRIMARY KEY, url TEXT UNIQUE NOT NULL, title TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS prices(
    product_id INTEGER NOT NULL REFERENCES products(id),
    price REAL NOT NULL, currency TEXT NOT NULL, day TEXT NOT NULL,
    UNIQUE(product_id, day));
"""


def clean_price(text):
    """'£1,299.50' -> (1299.5, 'GBP')."""
    currency = next((code for sym, code in CURRENCIES.items() if sym in text), None)
    number = re.search(r"\d[\d,]*(\.\d+)?", text)
    if currency is None or number is None:
        raise ValueError(f"Unrecognised price: {text!r}")
    return float(number.group().replace(",", "")), currency


def parse_product(html):
    """Selectors match books.toscrape.com, a site built for scraping practice."""
    soup = BeautifulSoup(html, "html.parser")
    title = soup.select_one("div.product_main h1")
    price = soup.select_one("div.product_main p.price_color")
    if title is None or price is None:
        raise ValueError("Page layout changed: title or price not found")
    value, currency = clean_price(price.get_text())
    return {"title": title.get_text(strip=True), "price": value, "currency": currency}


def fetch(url, tries=3, get=requests.get, sleep=time.sleep):
    """GET with a timeout and exponential backoff (waits 1s, then 2s)."""
    for attempt in range(tries):
        try:
            response = get(url, headers=HEADERS, timeout=10)
            response.raise_for_status()
            response.encoding = "utf-8"  # otherwise £ can be garbled
            return response.text
        except requests.RequestException as error:
            status = getattr(error.response, "status_code", None)
            permanent = status is not None and 400 <= status < 500 and status != 429
            if permanent or attempt == tries - 1:
                raise
            logging.warning("Retrying %s after: %s", url, error)
            sleep(2 ** attempt)


def connect(path="prices.db"):
    db = sqlite3.connect(path)
    db.executescript(SCHEMA)
    return db


def save(db, url, item, day=None):
    """One row per product per day; a re-run updates that day's price."""
    day = day or datetime.now(timezone.utc).date().isoformat()
    with db:
        db.execute("INSERT OR IGNORE INTO products(url, title) VALUES (?, ?)",
                   (url, item["title"]))
        pid = db.execute("SELECT id FROM products WHERE url = ?", (url,)).fetchone()[0]
        db.execute("INSERT OR REPLACE INTO prices VALUES (?, ?, ?, ?)",
                   (pid, item["price"], item["currency"], day))


def main(urls):
    db = connect()
    for url in urls:
        try:
            item = parse_product(fetch(url))
            save(db, url, item)
            print(f"{item['title']}: {item['price']} {item['currency']}")
        except (requests.RequestException, ValueError) as error:
            logging.error("%s failed: %s", url, error)
        time.sleep(2)  # polite request rate


if __name__ == "__main__":
    main(sys.argv[1:])
