"""Check every product in watchlist.csv (columns: url,target,drop_percent)."""
import csv
import logging
import sys
import time

import requests

import tracker
from alerts import check_rules, notify


def check(db, row):
    url = row["url"]
    item = tracker.parse_product(tracker.fetch(url))
    history = [p for (p,) in db.execute(
        "SELECT price FROM prices JOIN products ON id = product_id "
        "WHERE url = ? ORDER BY day", (url,))]
    target = float(row["target"]) if row["target"] else None
    drop = float(row["drop_percent"] or 10)
    for message in check_rules(item["price"], history, target, drop):
        notify(f"{item['title']}\n{message} {item['currency']}\n{url}")
    tracker.save(db, url, item)  # saved after sending, so a failed alert is retried


def main():
    db, failed = tracker.connect(), 0
    with open("watchlist.csv", newline="") as file:
        for row in csv.DictReader(file):
            try:
                check(db, row)
            except (requests.RequestException, ValueError, RuntimeError) as error:
                logging.error("%s failed: %s", row["url"], error)
                failed += 1
            time.sleep(2)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
