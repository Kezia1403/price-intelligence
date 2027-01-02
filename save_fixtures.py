import time
from pathlib import Path
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from tracker import fetch

BASE = "https://books.toscrape.com/"
soup = BeautifulSoup(fetch(BASE), "html.parser")

for number, link in enumerate(soup.select("article.product_pod h3 a")[:20], 1):
    html = fetch(urljoin(BASE, link["href"]))
    Path(f"tests/fixtures/book_{number:02}.html").write_text(html, encoding="utf-8")
    print("saved", number)
    time.sleep(2)