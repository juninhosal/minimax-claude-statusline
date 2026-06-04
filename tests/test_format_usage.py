"""Tests for check_usage.format_usage with Token Plan API semantics.

Covers the new endpoint (token_plan) and the inverted usage_count semantics
where the field returns REMAINING credits instead of consumed credits.
The percent displayed is USED = total - remaining.
"""
import os
from minimax_statusline.check_usage import format_usage


def make_target(interval_remaining, weekly_remaining,
                interval_total=1500, weekly_total=52500,
                interval_reset_ms=7200000, weekly_reset_ms=90000000):
    """Build a mock model_remains entry.

    `interval_remaining` and `weekly_remaining` are the values returned by
    the new API in `current_*_usage_count` fields.
    """
    return {
        "model_name": "MiniMax-M*",
        "current_interval_total_count": interval_total,
        "current_interval_usage_count": interval_remaining,  # remaining
        "remains_time": interval_reset_ms,
        "current_weekly_total_count": weekly_total,
        "current_weekly_usage_count": weekly_remaining,     # remaining
        "weekly_remains_time": weekly_reset_ms,
    }


def test_should_return_used_label_in_pt_when_lang_is_pt(monkeypatch):
    monkeypatch.setenv("LANG", "pt-BR")
    line = format_usage(make_target(119, 500), "MiniMax-M*")
    assert "usado" in line
    assert "reiniciar" in line


def test_should_return_used_label_in_en_when_lang_is_en(monkeypatch):
    monkeypatch.setenv("LANG", "en_US")
    line = format_usage(make_target(119, 500), "MiniMax-M*")
    assert "used" in line
    assert "until reset" in line


def test_should_compute_pct_as_used_over_total():
    # 1500 total, 119 remaining -> 1381 used -> 92% usado
    # 52500 total, 500 remaining -> 52000 used -> 99% usado
    line = format_usage(make_target(119, 500), "MiniMax-M*")
    assert "5H:92% usado" in line
    assert "semana:99% usado" in line


def test_should_return_zero_pct_when_total_is_zero():
    line = format_usage(make_target(0, 0, interval_total=0, weekly_total=0), "X")
    assert "5H:0% usado" in line


def test_should_clamp_remaining_to_zero_when_remaining_exceeds_total():
    # Edge case: API returning remaining > total during a reset window.
    # `max(total - remaining, 0)` keeps `used` non-negative, so pct stays 0.
    line = format_usage(make_target(999999, 999999), "X")
    assert "5H:0% usado" in line
    assert "semana:0% usado" in line


def test_should_not_subtract_negative_usage():
    # If remaining > total (race), used should be clamped to 0, not negative
    line = format_usage(
        make_target(2000, 60000, interval_total=1500, weekly_total=52500),
        "X",
    )
    assert "5H:0% usado" in line
    assert "semana:0% usado" in line


def test_should_show_zero_pct_when_fully_charged():
    # 1500 remaining out of 1500 total -> 0% used
    line = format_usage(make_target(1500, 52500), "X")
    assert "5H:0% usado" in line
    assert "semana:0% usado" in line


def test_should_show_100_pct_when_fully_consumed():
    # 0 remaining out of 1500 total -> 100% used
    line = format_usage(make_target(0, 0), "X")
    assert "5H:100% usado" in line
    assert "semana:100% usado" in line
