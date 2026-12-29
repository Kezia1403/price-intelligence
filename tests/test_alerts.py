import pytest
import requests

from alerts import check_rules, notify


def test_drop_and_all_time_low():
    assert len(check_rules(80, [100, 100])) == 2


def test_target_alerts_only_when_crossed():
    assert check_rules(90, [100], target=95, drop_percent=50)[0].startswith("Target")
    assert check_rules(90, [100, 90], target=95) == []


def test_first_run_is_quiet_without_target():
    assert check_rules(50, []) == []


def test_token_is_not_leaked(monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "SECRET")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "1")

    def fail(url, **kwargs):
        raise requests.ConnectionError(url)

    with pytest.raises(RuntimeError) as error:
        notify("hi", post=fail)
    assert "SECRET" not in str(error.value)
