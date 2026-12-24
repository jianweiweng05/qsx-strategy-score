import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_worked_examples_and_readme(tmp_path):
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "quickstart_cases.py"), "--output", str(tmp_path)],
        check=True, capture_output=True, text=True,
    )
    expected = {
        "trend": (79.6, "PROVISIONAL", "crypto", 3236, "23.47%", "-64.09%"),
        "hold": (81.5, "PROVISIONAL", "crypto", 3236, "34.74%", "-83.19%"),
        "flagged": (59.0, "FLAGGED", "other", 800, "68.58%", "-0.20%"),
    }
    row_labels = {
        "trend": "Historical BTC MA200 / BTC 趋势策略",
        "hold": "Historical BTC buy & hold / BTC 持有",
        "flagged": "Synthetic too-smooth path / 人工平滑异常曲线",
    }
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    reports = {}
    for name, (score, grade, profile, observations, annualized, mdd) in expected.items():
        report = reports[name] = json.loads((tmp_path / f"{name}.json").read_text())
        assert (report["display"], report["grade"], report["meta"]["profile"], report["meta"]["n"]) == (
            score, grade, profile, observations,
        )
        assert f"{name} | {score:.1f} | {grade} | {observations:,} | {annualized} | {mdd}" in result.stdout
        row = next(line for line in readme.splitlines() if line.startswith(f"| {row_labels[name]} |"))
        cells = [cell.strip() for cell in row.strip("|").split("|")]
        assert cells[1] == f"{score:.1f}" and cells[2].startswith(grade)
        assert cells[3:] == [annualized, mdd]
    assert reports["trend"]["meta"]["benchmark_hash"] == reports["hold"]["meta"]["benchmark_hash"]
    assert reports["hold"]["meta"]["random_p"] is None
    assert reports["flagged"]["meta"]["benchmark_hash"] is None
    assert "NEAR_MONOTONIC" in {flag["code"] for flag in reports["flagged"]["flags"]}


def test_documented_crypto_profile_matches_demo(tmp_path):
    data = ROOT / "qsx_strategy_score" / "data"
    replay = tmp_path / "replay.json"
    default = tmp_path / "default.json"
    demo = tmp_path / "demo.json"
    base = [sys.executable, "-m", "qsx_strategy_score.cli"]
    common = [str(data / "btc-ma200-returns.csv"), "--benchmark", str(data / "btc-close.csv")]
    for args in (
        ["--demo", "--lang", "en", "--json", str(demo)],
        [*common, "--profile", "crypto", "--lang", "en", "--json", str(replay)],
        [*common, "--lang", "en", "--json", str(default)],
    ):
        subprocess.run([*base, *args], check=True, capture_output=True, text=True, cwd=tmp_path)
    assert json.loads(demo.read_text()) == json.loads(replay.read_text())
    fallback = json.loads(default.read_text())
    assert (fallback["display"], fallback["meta"]["profile"]) == (78.5, "other")
