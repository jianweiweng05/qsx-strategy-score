"""Public input, judgement and first-run regressions for the free scorer."""
import io
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from qsx_strategy_score import cli, load_returns, metrics, score_unified
from qsx_strategy_score.io import InputError, load_prices
from qsx_strategy_score.report import render_unified_text
from qsx_strategy_score.report_preflight import preflight_report_upload, preflight_score_upload
from qsx_strategy_score.triage import build_triage_diagnostics


def as_csv(dates, values, column="return"):
    return pd.DataFrame({"date": dates, column: values}).to_csv(index=False).encode()


def score_csv(raw):
    returns, meta = load_returns(io.BytesIO(raw), filename="account.csv")
    return returns, score_unified(returns, meta=meta)


def test_cash_days_cannot_change_explicit_percent_units():
    dates = pd.date_range("2022-01-01", periods=500)
    def series(zero, up, down):
        return as_csv(dates, ([zero] * 8 + [up, down]) * 50)
    expected, baseline = score_csv(series(0, 0.008, -0.006))
    for raw in (series("0", "0.8%", "-0.6%"), series("0%", "0.8%", "-0.6%"),
                series("0", "0,8%", "-0,6%")):
        actual, report = score_csv(raw)
        pd.testing.assert_series_equal(actual, expected)
        assert report.meta["input_hash"] == baseline.meta["input_hash"]
        assert report.display == baseline.display == 79.0
        assert report.risk.raw["mdd"] == pytest.approx(-.006)
        assert (1 + actual).prod() - 1 == pytest.approx(.102417, abs=.000001)
        for check in (preflight_report_upload, preflight_score_upload):
            result = check(raw, filename="cash.csv")
            assert result["ready"] and result["details"]["recognized"]["return_unit"] == "percent"
    bare, _ = score_csv(series("0%", ".008", "-.006"))
    pd.testing.assert_series_equal(bare, expected)


def test_mixed_nonzero_units_need_an_explicit_convention():
    dates = pd.date_range("2024-01-01", periods=3)
    raw = as_csv(dates, ["1%", "0.02", 0])
    with pytest.raises(InputError, match="MIXED_RETURN_UNITS"):
        load_returns(io.BytesIO(raw))
    assert not preflight_score_upload(raw, filename="units.csv")["ready"]
    pct, _ = load_returns(io.BytesIO(as_csv(dates, ["1%", "2", 0], "return_pct")))
    assert pct.tolist() == pytest.approx([.01, .02, 0])


@pytest.mark.parametrize("column", ["return", "equity", "close"])
def test_compact_calendar_dates_match_iso_and_preflight(column):
    dates = pd.date_range("2024-02-01", periods=90)
    values = np.tile([.01, -.003, .004], 30)
    if column != "return":
        values = 100 * np.cumprod(1 + values)
    def read(raw):
        if column == "close":
            return load_prices(io.BytesIO(raw))
        return score_csv(raw)[0]
    iso = as_csv(dates.strftime("%Y-%m-%d"), values, column)
    compact = as_csv(dates.strftime("%Y%m%d"), values, column)
    pd.testing.assert_series_equal(read(iso), read(compact))
    if column != "close":
        assert score_csv(iso)[1].display == score_csv(compact)[1].display
        for check in (preflight_report_upload, preflight_score_upload):
            first = check(iso, filename="account.csv")["details"]["time"]
            second = check(compact, filename="account.csv")["details"]["time"]
            assert (first["start"], first["end"]) == (second["start"], second["end"])
            assert second["start"].startswith("2024-02") and second["end"].startswith("2024-04")
    invalid = compact.replace(b"20240229", b"20240230")
    with pytest.raises(InputError, match="timestamp"):
        read(invalid)


@pytest.mark.parametrize(("daily_difference", "direction"), [(0.0, "matched"), (-.00015, "behind"), (.00015, "ahead")])
def test_same_price_path_has_truthful_hold_and_independent_timing(daily_difference, direction):
    dates = pd.date_range("2022-01-01", periods=521)
    noise = np.random.default_rng(842).normal(0, .013, 520)
    daily = noise - noise.mean() + .00075
    prices = pd.Series(100 * np.cumprod(np.r_[1, 1 + daily]), index=dates)
    strategy = pd.Series(daily + daily_difference, index=dates[1:])
    report = score_unified(strategy, benchmark=metrics.benchmark_compare(strategy, prices))
    assert report.lights["hold"] == direction
    assert report.lights["timing"] == "unavailable"
    assert report.meta["random_p"] is None and report.tier is None
    assert report.meta["comparison_labels"]["en"] in render_unified_text(report)
    if direction != "ahead":
        assert report.lights["edge"] != "hold_only"
        assert "跑赢买入持有" not in render_unified_text(report, lang="zh")


@pytest.mark.parametrize(("profits", "share", "level"), [
    ([.5] * 20, .15, "low"),
    ([5.] * 3 + [.12] * 17, 15 / 17.04, "high"),
    ([], None, "unavailable"),
])
def test_trade_concentration_direction_and_empty_denominator(profits, share, level):
    pnl = profits + [-.15] * 10
    dates = pd.date_range("2024-01-01", periods=len(pnl))
    frame = pd.DataFrame({"entry_time": dates, "exit_time": dates + pd.Timedelta(hours=12),
                          "pnl_pct": pnl, "symbol": "BTC"})
    returns, meta = load_returns(io.StringIO(frame.to_csv(index=False)))
    report = score_unified(returns, meta=meta)
    triage = build_triage_diagnostics(returns, report, meta=meta, lang="zh").to_dict()
    dep = triage["dependency_lite"]
    assert dep["label"] == level and dep["available"] == (share is not None)
    assert dep["top3_positive_pnl_share"] == (None if share is None else pytest.approx(share, abs=5e-5))
    assert dep["reason"] in render_unified_text(report, lang="zh", triage=triage)
    assert report.display is None


def test_installed_demo_is_offline_and_export_failures_reach_shell(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("QSX_SCORE_DATA_DIR", str(tmp_path / "absent-assets"))
    def no_card(*args, **kwargs):
        raise ImportError("install qsx-score-free[card]")
    monkeypatch.setattr(cli, "render_unified_png", no_card)
    assert cli.main(["--demo", "--lang", "zh", "--json", "demo.json", "--out", "card.png"]) == 1
    result = json.loads(Path("demo.json").read_text())
    assert result["meta"]["profile"] == "crypto" and result["meta"]["n_trials"] is None
    assert result["lights"]["hold"] == "lower_return_smaller_drawdown"
    assert result["lights"]["timing"] == "unavailable" and result["grade"] == "PROVISIONAL"
    assert not (tmp_path / "absent-assets").exists()
