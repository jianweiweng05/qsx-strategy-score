"""Reproduce the three README cases with the public QSX CLI and bundled inputs."""

from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "qsx_strategy_score" / "data"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "reports" / "quickstart")
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    hold = output / "btc-hold-returns.csv"

    # Close-to-close price returns, with zero initial return at the first close,
    # matching the MA200 example's calendar. No costs, yield or cash flows.
    with (DATA / "btc-close.csv").open(newline="", encoding="utf-8") as source, hold.open(
        "w", newline="", encoding="utf-8"
    ) as target:
        writer = csv.writer(target)
        writer.writerow(["date", "return"])
        previous = None
        for row in csv.DictReader(source):
            current = float(row["close"])
            writer.writerow([row["date"], 0.0 if previous is None else current / previous - 1.0])
            previous = current

    cases = [
        ("trend", ["--demo"]),
        ("hold", [str(hold), "--profile", "crypto", "--benchmark", str(DATA / "btc-close.csv")]),
        ("flagged", [str(ROOT / "examples" / "sample_flagged.csv"), "--profile", "other", "--no-auto-asset"]),
    ]
    print("Case | Score | Grade | Observations | Annualized return | Max drawdown", flush=True)
    for name, cli_args in cases:
        result_path = output / f"{name}.json"
        subprocess.run(
            [sys.executable, "-m", "qsx_strategy_score.cli", *cli_args, "--lang", "en", "--json", str(result_path)],
            check=True, cwd=output, stdout=subprocess.DEVNULL,
        )
        result = json.loads(result_path.read_text(encoding="utf-8"))
        meta = result["meta"]
        # Performance numbers are the observed strategy path. The demo's
        # same-period benchmark comparison is separately included in its JSON.
        mdd = result["pillars"]["Drawdown risk"]["raw"]["mdd"]
        print(
            f"{name} | {result['display']:.1f} | {result['grade']} | {meta['n']:,}"
            f" | {meta['cagr']:.2%} | {mdd:.2%}", flush=True,
        )


if __name__ == "__main__":
    main()
