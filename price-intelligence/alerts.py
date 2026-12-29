"""Alert rules and Telegram notification."""
import os

import requests


def check_rules(price, history, target=None, drop_percent=10):
    """history holds earlier prices, oldest first. Returns a list of alert messages."""
    previous = history[-1] if history else None
    messages = []
    if target is not None and price <= target and (previous is None or previous > target):
        messages.append(f"Target reached: {price} (target {target})")
    if previous is not None and price <= previous * (1 - drop_percent / 100):
        messages.append(f"Dropped at least {drop_percent}%: {previous} -> {price}")
    if history and price < min(history):
        messages.append(f"All-time low: {price}")
    return messages


def notify(text, post=requests.post):
    """Send to Telegram, or print if no token is set."""
    token, chat = os.getenv("TELEGRAM_BOT_TOKEN"), os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat:
        print("[dry run]", text)
        return
    try:
        post(f"https://api.telegram.org/bot{token}/sendMessage",
             data={"chat_id": chat, "text": text}, timeout=10).raise_for_status()
    except requests.RequestException as error:
        # The original message contains the URL, and so the token.
        raise RuntimeError(f"Telegram send failed ({type(error).__name__})") from None
