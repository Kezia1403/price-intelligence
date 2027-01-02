<div align="center">

# 📈 Price Intelligence

### Watching prices daily, alerting when it matters.

![Python](https://img.shields.io/badge/PYTHON-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLITE-HISTORY-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Telegram](https://img.shields.io/badge/TELEGRAM-ALERTS-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)
![pytest](https://img.shields.io/badge/PYTEST-29%20TESTS-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)

[![daily price check](https://github.com/Kezia1403/price-intelligence/actions/workflows/daily.yml/badge.svg)](https://github.com/Kezia1403/price-intelligence/actions/workflows/daily.yml)

**Profiles:** [GitHub](https://github.com/Kezia1403) · **Portfolio:** [kezia-portfolio-neon.vercel.app](https://kezia-portfolio-neon.vercel.app)

---

**📲 Sample Telegram alert**

```text
A Light in the Attic
Target reached: 51.77 (target 1000.0) GBP
https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html
```

</div>

## ✨ Features

- Scrapes title and price, with timeouts and retries with backoff
- Stores one price per product per day in SQLite
- Alerts on a target price, a percentage drop or an all-time low
- Runs daily on GitHub Actions
- 29 tests, including 20 saved real pages

## ⚙️ How it works

```mermaid
flowchart LR
    A[watchlist.csv] --> B[Fetch] --> C[Parse] --> D{Alert rules} --> E[Telegram]
    D --> F[(SQLite)]
```

## 🚀 Getting started

```bash
git clone https://github.com/Kezia1403/price-intelligence.git
cd price-intelligence
pip install -r requirements.txt
python -m pytest -q
python run.py
```

Set `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` to receive alerts. Without them, alerts are printed.

## 📊 Forecast results

FRED series APU0000708111 (average US egg price), monthly, Jan 1980 to Nov 2026, 562 rows. One-step-ahead forecasts on the last 20%.

| Model | MAE (USD) |
|---|---|
| Naive (last month's price) | **0.189** |
| ARIMA(1,1,1) | 0.194 |

ARIMA was 2.9% worse than the naive baseline, so it adds no value on this series.

## ⚠️ Limits

- The scraper supports only books.toscrape.com, a practice site.
- The forecast uses a separate public dataset, not the scraped prices.
- Price history is committed to the repo, so it is public if the repo is.
