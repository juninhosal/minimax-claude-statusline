"""Tests for check_usage.format_usage with Token Plan API semantics.

The Token Plan API returns explicit `*_remaining_percent` fields that are
the authoritative source for the remaining percentage. The script
prefers these fields and falls back to deriving the percent from
`total_count` and `usage_count` only when the percent field is missing.
"""
from minimax_statusline.check_usage import format_usage


def make_target(interval_pct, weekly_pct,
                interval_remaining=None, weekly_remaining=None,
                interval_total=1500, weekly_total=52500,
                interval_reset_ms=7200000, weekly_reset_ms=90000000,
                include_percent=True):
    """Build a mock model_remains entry.

    `interval_pct` / `weekly_pct` populate the authoritative
    `*_remaining_percent` fields (the primary source).

    If `include_percent=False`, the percent fields are omitted and the
    function must fall back to deriving from total + remaining.
    """
    target = {
        "model_name": "general",
        "remains_time": interval_reset_ms,
        "weekly_remains_time": weekly_reset_ms,
    }
    if include_percent:
        target["current_interval_remaining_percent"] = interval_pct
        target["current_weekly_remaining_percent"] = weekly_pct
    if interval_remaining is not None:
        target["current_interval_total_count"] = interval_total
        target["current_interval_usage_count"] = interval_remaining
    if weekly_remaining is not None:
        target["current_weekly_total_count"] = weekly_total
        target["current_weekly_usage_count"] = weekly_remaining
    return target


def test_should_return_restantes_label_in_pt_when_lang_is_pt(monkeypatch):
    monkeypatch.setenv("LANG", "pt-BR")
    line = format_usage(make_target(95, 71), "general")
    assert "restantes" in line
    assert "reiniciar" in line


def test_should_return_remaining_label_in_en_when_lang_is_en(monkeypatch):
    monkeypatch.setenv("LANG", "en_US")
    line = format_usage(make_target(95, 71), "general")
    assert "remaining" in line
    assert "until reset" in line


def test_should_use_remaining_percent_field_directly():
    # 95% remaining (5% used); 71% remaining (29% used)
    line = format_usage(make_target(95, 71), "general")
    assert "5H:95% restantes" in line
    assert "semana:71% restantes" in line


def test_should_fall_back_to_derived_calculation_when_percent_missing():
    # 119 remaining out of 1500 total -> 8% restante
    line = format_usage(
        make_target(
            interval_pct=None, weekly_pct=None,
            interval_remaining=119, weekly_remaining=500,
            include_percent=False,
        ),
        "general",
    )
    assert "5H:8% restantes" in line
    assert "semana:1% restantes" in line


def test_should_return_zero_pct_when_total_is_zero_and_no_percent(monkeypatch):
    monkeypatch.setenv("LANG", "en_US")
    line = format_usage(
        make_target(
            interval_pct=None, weekly_pct=None,
            interval_remaining=0, weekly_remaining=0,
            interval_total=0, weekly_total=0,
            include_percent=False,
        ),
        "X",
    )
    assert "5H:0% remaining" in line


def test_should_show_100_pct_when_fully_charged(monkeypatch):
    monkeypatch.setenv("LANG", "en_US")
    line = format_usage(make_target(100, 100), "X")
    assert "5H:100% remaining" in line
    assert "week:100% remaining" in line


def test_should_show_zero_pct_when_fully_consumed(monkeypatch):
    monkeypatch.setenv("LANG", "en_US")
    line = format_usage(make_target(0, 0), "X")
    assert "5H:0% remaining" in line
    assert "week:0% remaining" in line


def test_should_prefer_percent_field_over_derived_calculation(monkeypatch):
    monkeypatch.setenv("LANG", "en_US")
    # When both are present, the percent field wins.
    # percent says 80% remaining, but derived would say 50% (750/1500).
    target = make_target(
        interval_pct=80, weekly_pct=80,
        interval_remaining=750, weekly_remaining=26250,
        include_percent=True,
    )
    line = format_usage(target, "X")
    assert "5H:80% remaining" in line  # not 50%
