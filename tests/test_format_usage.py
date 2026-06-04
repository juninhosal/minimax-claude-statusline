"""Tests for check_usage.format_usage with Token Plan API semantics.

Covers the new endpoint (token_plan) where the field `current_*_usage_count`
returns REMAINING credits. The percent displayed is the remaining balance
expressed as a percentage of the total.
"""
from minimax_statusline.check_usage import format_usage


def make_target(interval_remaining, weekly_remaining,
                interval_total=1500, weekly_total=52500,
                interval_reset_ms=7200000, weekly_reset_ms=90000000):
    """Build a mock model_remains entry.

    `interval_remaining` and `weekly_remaining` are the values returned by
    the API in `current_*_usage_count` fields.
    """
    return {
        "model_name": "general",
        "current_interval_total_count": interval_total,
        "current_interval_usage_count": interval_remaining,  # remaining
        "remains_time": interval_reset_ms,
        "current_weekly_total_count": weekly_total,
        "current_weekly_usage_count": weekly_remaining,     # remaining
        "weekly_remains_time": weekly_reset_ms,
    }


def test_should_return_restantes_label_in_pt_when_lang_is_pt(monkeypatch):
    monkeypatch.setenv("LANG", "pt-BR")
    line = format_usage(make_target(119, 500), "general")
    assert "restantes" in line
    assert "reiniciar" in line


def test_should_return_remaining_label_in_en_when_lang_is_en(monkeypatch):
    monkeypatch.setenv("LANG", "en_US")
    line = format_usage(make_target(119, 500), "general")
    assert "remaining" in line
    assert "until reset" in line


def test_should_compute_pct_as_remaining_over_total():
    # 119 remaining out of 1500 total -> 8% restante
    # 500 remaining out of 52500 total -> 1% restante
    line = format_usage(make_target(119, 500), "general")
    assert "5H:8% restantes" in line
    assert "semana:1% restantes" in line


def test_should_return_zero_pct_when_total_is_zero():
    line = format_usage(make_target(0, 0, interval_total=0, weekly_total=0), "X")
    assert "5H:0% restantes" in line


def test_should_show_100_pct_when_fully_charged(monkeypatch):
    monkeypatch.setenv("LANG", "en_US")
    # 1500 remaining out of 1500 total -> 100% remaining
    line = format_usage(make_target(1500, 52500), "X")
    assert "5H:100% remaining" in line
    assert "week:100% remaining" in line


def test_should_show_zero_pct_when_fully_consumed(monkeypatch):
    monkeypatch.setenv("LANG", "en_US")
    # 0 remaining -> 0% remaining
    line = format_usage(make_target(0, 0), "X")
    assert "5H:0% remaining" in line
    assert "week:0% remaining" in line


def test_should_show_pct_above_100_when_remaining_exceeds_total(monkeypatch):
    monkeypatch.setenv("LANG", "en_US")
    # Edge case: API returning remaining > total during a reset window.
    # The script reports the raw value (e.g. 133%) to surface the inconsistency.
    line = format_usage(
        make_target(2000, 60000, interval_total=1500, weekly_total=52500),
        "X",
    )
    # 2000/1500 = 1.333 -> 133% remaining
    assert "5H:133% remaining" in line
    # 60000/52500 = 1.142 -> 114% remaining
    assert "week:114% remaining" in line
