# Three reproducible screening cases · 三个可复现实例

These cases demonstrate how the free scorer interprets a historical path; they are not a performance promise, an independently validated alpha test, or live results.

## Run all three

Clone this repository's current documentation and install the published scorer. Python 3.9–3.12 and Git are required.

```bash
git clone https://github.com/jianweiweng05/qsx-strategy-score.git
cd qsx-strategy-score
python -m venv .qsx-venv
source .qsx-venv/bin/activate
python -m pip install qsx-score-free==0.4.2
python scripts/quickstart_cases.py
```

On Windows Command Prompt, activate with `.qsx-venv\Scripts\activate.bat` instead. The script writes the hold CSV and three JSON reports under `reports/quickstart/`. No market-data download, special asset library or account is needed.

| Case / 实例 | Dates / 日期 | Observations | Profile | Score / grade | Annualized return | Max drawdown |
| --- | --- | ---: | --- | --- | ---: | ---: |
| Bundled BTC MA200 | 2017-08-17–2026-06-26 | 3,236 | crypto | 79.6 / PROVISIONAL | 23.47% | -64.09% |
| Buy & hold BTC | 2017-08-17–2026-06-26 | 3,236 | crypto | 81.5 / PROVISIONAL | 34.74% | -83.19% |
| Synthetic smooth fixture | 2021-01-01–2023-03-11 | 800 | other | 59.0 / FLAGGED | 68.58% | -0.20% |

- **Trend:** The historical sample has less drawdown but less return than holding BTC. Its Calmar is 0.366 versus 0.412 for matched fixed exposure; the random-timing test was not run.
- **Hold:** BTC close-to-close price returns with an initial 0 return, no extra costs or yield, and the same frozen BTC benchmark. The strategy matched holding; random timing is N/A. A high path score alone does not establish skill.
- **Flagged:** The artificially smooth path from [sample_flagged.csv](../examples/sample_flagged.csv) is NOT market data. Its annualized Sharpe is 32.6 and 95% of periods positive; the scorer warns about extreme smoothness and performance. It has no benchmark and does not prove fraud or the cause of an anomaly.

The first two cases use historical BTC/USDT spot closing prices from Binance and identical calendar and profile. The synthetic case differs in both data and profile; do not rank them as candidate investments. The hold return is gross price return; the example is not an execution-cost simulation. The core reports unknown strategy-search count, N/A DSR and unvalidated external calibration. Results were reproduced in a fresh Python 3.12 installation of `qsx-score-free==0.4.2` with NumPy 2.5.5 and pandas 3.1.2. See the [comparison contract](input-comparison-contract.md#reproduction) for original sample hashes.

中文：趋势例子说明降回撤不等于有择时优势；持有例子说明高路径分不等于策略有效；人工曲线说明高年化、低回撤也可能值得警惕。三者是说明工具能力的案例，不是投资排行或收益预测。

## Replay the demo exactly

```bash
qsx-score --demo --lang en --json demo.json
qsx-score qsx_strategy_score/data/btc-ma200-returns.csv --benchmark qsx_strategy_score/data/btc-close.csv --profile crypto --lang en --json replay.json
```

These two reports are identical with the same package and dependencies. Omitting `--profile crypto` uses `other`, giving 78.5 instead of 79.6 on this data. Risk profiles change the drawdown and tail-risk tolerance, among other asset-class diagnostics, not the return history. The report records `meta.profile`, `meta.input_hash` and `meta.benchmark_hash`; compare those alongside the grade and evidence status.

To regenerate the README image with the actual report renderer:

```bash
python -m pip install "qsx-score-free[card]==0.4.2"
qsx-score --demo --lang en --out assets/readme/btc-ma200-v042.png
```

复现时保持版本、数据、基准、语言及风险口径一致。以上两条 JSON 命令结果完全一致，省略 `--profile crypto` 则会使用默认 `other`；资产口径不会改变真实收益和回撤数据。
