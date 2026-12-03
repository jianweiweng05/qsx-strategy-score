"""Refresh the bilingual README case using the same offline demo as the CLI."""
import argparse
import contextlib
import io
import json
import tempfile
from pathlib import Path

from qsx_strategy_score.cli import main as score

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        output = Path(temp) / "report.json"
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            if score(["--demo", "--json", str(output)]):
                raise SystemExit("Cannot compute the bundled demo")
        result = json.loads(output.read_text())
    meta = result["meta"]
    raw = result["pillars"]["Edge vs hold/random"]["raw"]
    body = (
        f"**{result['display']:.1f}/100 · {result['grade']} · v{meta['core_version']}**\n\n"
        f"{result['headline']}\n\n"
        f"**为什么评分接近 80，历史上却跌过 64%？** {meta['headline_zh']} "
        "分数概括整段历史，最大回撤记录从高点到低点的跌幅。\n\n"
        "| Historical comparison / 历史对照 | Strategy / 策略 | Holding BTC / 持有 BTC |\n"
        "| --- | ---: | ---: |\n"
        f"| Annualized return / 年化收益 | {raw['strat_cagr']:.2%} | {raw['bnh_cagr']:.2%} |\n"
        f"| Maximum drawdown / 最大回撤 | {raw['strat_mdd']:.2%} | {raw['bnh_mdd']:.2%} |\n\n"
        f"{meta['start'][:10]} – {meta['end'][:10]} · {meta['n']:,} daily returns."
    )
    path = ROOT / "README.md"
    original = path.read_text(encoding="utf-8")
    before, remainder = original.split("<!-- demo:start -->")
    _, after = remainder.split("<!-- demo:end -->")
    updated = before + "<!-- demo:start -->\n" + body + "\n<!-- demo:end -->" + after
    if args.check and updated != original:
        raise SystemExit("README sample has drifted. Run python scripts/update_demo.py")
    if not args.check:
        path.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
