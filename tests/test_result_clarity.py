"""Regression cases for evidence-first output and actionable upload failures."""
import io
from pathlib import Path

import pytest

from qsx_strategy_score import build_triage_diagnostics, load_returns, metrics, score_unified
from qsx_strategy_score.i18n import SUPPORTED_LANGS, t
from qsx_strategy_score.io import InputError, load_prices
from qsx_strategy_score.report import _CARD_TEXT, render_free_pdf, render_unified_png, render_unified_text
from qsx_strategy_score.report_preflight import preflight_score_upload
from qsx_strategy_score.scoring import comparison_text

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "qsx_strategy_score" / "data"


def test_measured_static_failure_is_distinct_from_missing_and_from_failed_random_timing(tmp_path):
    returns, meta = load_returns(DATA / "btc-ma200-returns.csv")
    benchmark = metrics.benchmark_compare(returns, load_prices(DATA / "btc-close.csv"))
    report = score_unified(returns, "crypto", meta=meta, benchmark=benchmark)
    assert (report.display, report.grade) == (79.6, "PROVISIONAL")
    assert report.path_risk == 20.6
    assert report.lights["static_reference"] == "not_beaten"
    assert report.lights["timing"] == "unavailable" and report.meta["random_p"] is None
    missing = score_unified(returns, "crypto", meta=meta)
    assert missing.lights["static_reference"] == "unavailable"
    for lang in SUPPORTED_LANGS:
        triage = build_triage_diagnostics(returns, report, meta=meta, benchmark=benchmark, lang=lang).to_dict()
        assert "0.366" in triage["next_step"]["body"] and "0.412" in triage["next_step"]["body"]
        assert t("static.not_beaten", lang) in comparison_text(report.lights, lang)
        actual_random_fail = dict(report.lights, static_reference="passed", timing="failed")
        assert t("timing.failed", lang) in comparison_text(actual_random_fail, lang)

    pdf = tmp_path / "benchmark.pdf"
    triage = build_triage_diagnostics(returns, report, meta=meta, benchmark=benchmark, lang="en").to_dict()
    render_free_pdf(report, returns, str(pdf), bench=benchmark, triage=triage)
    fitz = pytest.importorskip("fitz")
    with fitz.open(pdf) as document:
        findings = document[-1].get_text()
        assert "23.47%" in findings and "-83.19%" in findings
        assert "0.366" in findings and "0.412" in findings


@pytest.mark.parametrize("name, value", [("strategy_alpha.csv", "-53%"), ("strategy_beta.csv", "-83%")])
def test_raw_drawdown_has_neutral_color_in_rendered_card(tmp_path, monkeypatch, name, value):
    axes = pytest.importorskip("matplotlib.axes").Axes
    captured = []
    labels = []
    original = axes.text

    def capture(self, x, y, text, *args, **kwargs):
        labels.append(text)
        if text == value:
            captured.append(kwargs.get("color"))
        return original(self, x, y, text, *args, **kwargs)

    monkeypatch.setattr(axes, "text", capture)
    returns, meta = load_returns(ROOT / "examples" / name)
    report = score_unified(returns, "crypto", meta=meta)
    render_unified_png(report, returns, str(tmp_path / "card.png"))
    assert f"{report.display:.1f}" in labels
    assert captured == [_CARD_TEXT]


def test_integrity_flag_reaches_high_path_risk():
    returns, meta = load_returns(ROOT / "examples" / "sample_flagged.csv")
    report = score_unified(returns, "crypto", meta=meta)
    assert report.grade == "FLAGGED" and report.path_risk == 72.0
    assert report.to_dict()["overfit_risk"] == report.path_risk


@pytest.mark.parametrize("pnl, has_winners", [([2, -1, 3, 1], True), ([-2, -1, -3, 0], False)])
def test_trade_result_leads_with_observed_concentration(pnl, has_winners):
    rows = ["entry_time,exit_time,pnl_pct"] + [f"2024-01-0{i},2024-01-0{i},{v}" for i, v in enumerate(pnl, 1)]
    returns, meta = load_returns(io.StringIO("\n".join(rows)))
    report = score_unified(returns, meta=meta)
    for lang in ("en", "zh"):
        triage = build_triage_diagnostics(returns, report, meta=meta, lang=lang).to_dict()
        dep = triage["dependency_lite"]
        assert dep["top3_positive_pnl_share"] == (1.0 if has_winners else None)
        lines = render_unified_text(report, lang=lang, triage=triage).splitlines()
        assert lines.index(dep["reason"]) < lines.index(t("account_path_required", lang))
        assert report.display is None


@pytest.mark.parametrize("raw, code", [
    ("date,return\n2024-01-01,1%\n2024-01-02,.01\n2024-01-03,0", "ambiguous_return_units"),
    ("date,return\n2024-01-01,.02\n2024-01-01,.03\n2024-01-02,0", "duplicate_period"),
    ("date,equity\n2024-01-01,100\n2024-01-02,0\n2024-01-03,90", "invalid_equity"),
    ("date,return\n2024-01-01,-1\n2024-01-02,.01\n2024-01-03,.02", "unsupported_loss"),
    ("date,return\n2024-01-01,.01\n2024-01-02,.02", "short_observations"),
    ("entry_time,exit_time,pnl_pct\n2024-01-01,2024-01-05,1\n2024-01-02,2024-01-03,2\n2024-01-06,2024-01-07,-1", "trade_structure"),
])
def test_preflight_exposes_parser_reason_and_accepts_corrected_file(raw, code):
    with pytest.raises(InputError) as exc:
        load_returns(io.StringIO(raw))
    assert exc.value.code == code
    before = preflight_score_upload(raw.encode(), "strategy.csv")
    assert not before["ready"] and before["issues"][0]["code"] == code
    corrected = b"date,equity\n2024-01-01,100\n2024-01-02,102\n2024-01-03,101\n2024-01-04,103"
    assert preflight_score_upload(corrected, "strategy.csv")["ready"]
