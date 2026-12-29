# Price Intelligence

Tracks product prices and keeps a daily history, with tests that fail when a page layout changes.

## Run in Colab
Upload the zip, then run these cells:

    !unzip -o price-intelligence.zip
    %cd price-intelligence
    !pip install -q -r requirements.txt
    !python -m pytest -q
    !python tracker.py "PASTE_A_BOOK_PAGE_URL_FROM_books.toscrape.com"

## Limits
- Parser supports books.toscrape.com (a practice site) only.
- The included fixture is a small hand-made page. Add saved real pages to tests/fixtures/.
- Colab history is temporary. The scheduled GitHub job commits prices.db to the repo, so it is public in a public repo.

## Alerts and schedule
1. Add rows to watchlist.csv: `url,target,drop_percent` (target may be empty).
2. `python run.py` prints alerts as a dry run until Telegram is set up.
3. Create a bot with @BotFather, send it a message, and read your chat id from
   https://api.telegram.org/bot<TOKEN>/getUpdates
4. Add TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID under GitHub Settings, Secrets and variables, Actions.

## Forecast
`python forecast.py data.csv` with a public historical price dataset (columns: date,price).
