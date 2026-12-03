"""Generate browser fixtures using the public scorer and its bundled example."""
import io
import json
from pathlib import Path
import sys

import pandas as pd
import qsx_strategy_score
from qsx_strategy_score import build_triage_diagnostics, load_returns, metrics, score_unified
from qsx_strategy_score.io import load_prices
from qsx_strategy_score.report import _localized_headline
from qsx_strategy_score.i18n import localize_flag_message


destination = Path(sys.argv[1])
destination.mkdir(parents=True, exist_ok=True)
data = Path(qsx_strategy_score.__file__).with_name("data")
raw = (data / "btc-ma200-returns.csv").read_bytes()
(destination / "account.csv").write_bytes(raw)
returns, meta = load_returns(io.BytesIO(raw))
benchmark = metrics.benchmark_compare(returns, load_prices(data / "btc-close.csv"))
account = score_unified(returns, "crypto", meta=meta, benchmark=benchmark)
dates = pd.date_range("2024-01-01", periods=30)
trade_csv = pd.DataFrame({
    "entry_time": dates, "exit_time": dates + pd.Timedelta(hours=12),
    "pnl_pct": [.5] * 20 + [-.15] * 10, "symbol": "BTC",
}).to_csv(index=False).encode()
(destination / "trade.csv").write_bytes(trade_csv)
trade_returns, trade_meta = load_returns(io.BytesIO(trade_csv))
trade = score_unified(trade_returns, meta=trade_meta)
for lang in ("en", "zh"):
    for name, report, series, input_meta, comparison in (
        ("account", account, returns, meta, benchmark),
        ("trade", trade, trade_returns, trade_meta, None),
    ):
        result = report.to_dict()
        result["headline_local"] = _localized_headline(report, lang)
        result["flags"] = [{**flag, "msg_local": localize_flag_message(flag.get("code"), flag.get("msg"), lang)}
                           for flag in report.flags]
        payload = {"report": result, "resolved_asset": "BTC" if comparison else None,
                   "benchmark": {"present": True} if comparison else None,
                   "triage": build_triage_diagnostics(series, report, meta=input_meta,
                                                       benchmark=comparison, lang=lang).to_dict()}
        (destination / f"{name}-{lang}.json").write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False))
