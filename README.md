# QSX Strategy Score

[![Tests](https://github.com/jianweiweng05/qsx-strategy-score/actions/workflows/tests.yml/badge.svg)](https://github.com/jianweiweng05/qsx-strategy-score/actions/workflows/tests.yml)
[![PyPI](https://img.shields.io/pypi/v/qsx-score-free)](https://pypi.org/project/qsx-score-free/)
[![MIT license](https://img.shields.io/badge/License-MIT-green.svg)](https://github.com/jianweiweng05/qsx-strategy-score/blob/main/LICENSE)

Screen a trading backtest for free. See how much it fell from its peak, how its return and drawdown compare with holding the asset, and which checks your data supports.

**[Open the free web example](https://www.quantscopex.com/score?sample=btc-ma200&utm_source=github&utm_medium=readme&utm_content=hero_scorecard) · [打开中文免费样例](https://www.quantscopex.com/zh/score?sample=btc-ma200&utm_source=github&utm_medium=readme&utm_content=zh_quickstart) · [Run locally / 本地运行](#run-locally)**

No account or installation is required on the website. Local scoring keeps strategy files on your computer.

Questions, bugs, or ideas? [GitHub Issues](https://github.com/jianweiweng05/qsx-strategy-score/issues) · [Contributing guide](CONTRIBUTING.md)

使用问题、报错或建议请到 [GitHub Issues](https://github.com/jianweiweng05/qsx-strategy-score/issues) · [贡献指南](CONTRIBUTING.md)

## BTC MA200 vs holding BTC · 均线策略与持有的实测对照

<!-- demo:start -->
**Lower return and smaller drawdown than holding. Fixed exposure matched or beat the strategy on Calmar. Random timing was not tested.**

收益低于持有，回撤更小。策略的收益回撤比未超过固定敞口组合。随机择时未检验。

| Historical comparison / 历史对照 | Strategy / 策略 | Holding BTC / 持有 BTC |
| --- | ---: | ---: |
| Annualized return / 年化收益 | 23.47% | 34.74% |
| Maximum drawdown / 最大回撤 | -64.09% | -83.19% |

Strategy Calmar / 策略收益回撤比 **0.366** · fixed-exposure Calmar / 固定敞口组合 **0.412**.

Historical path score / 历史路径分 **79.6/100 · PROVISIONAL** · v0.4.2.

2017-08-17 – 2026-06-26 · 3,236 daily returns.
<!-- demo:end -->

The public BTC MA200 example uses daily strategy returns and a frozen BTC/USDT spot closing-price series from Binance. The annualized returns and drawdowns above refer to the common comparison window. Search trials are unknown. [Strategy CSV](https://github.com/jianweiweng05/qsx-strategy-score/blob/main/qsx_strategy_score/data/btc-ma200-returns.csv) · [Benchmark CSV](https://github.com/jianweiweng05/qsx-strategy-score/blob/main/qsx_strategy_score/data/btc-close.csv) · [File checksums](https://github.com/jianweiweng05/qsx-strategy-score/blob/main/docs/input-comparison-contract.md#reproduction)

[Try the BTC calculator in QSX Crypto Risk Planner](https://jianweiweng05.github.io/qsx-crypto-risk-planner/?via=score#calculator). It opens a synthetic example. Import your own daily closing prices to test your data. The example uses a different period and rule from the score above.

[直接打开 BTC 仓位试算](https://jianweiweng05.github.io/qsx-crypto-risk-planner/zh.html?via=score#calculator)。默认使用合成示例，也可导入自己的日收盘价 CSV。这里的规则和数据区间与上面的评分案例不同。

## Run locally

With Python 3.9–3.12, run the following in a terminal on macOS or Linux. The first two commands create and activate a local environment.

```bash
python3 -m venv .qsx-venv
source .qsx-venv/bin/activate
python -m pip install qsx-score-free==0.4.2
qsx-score --demo --lang zh
```

On Windows, run `py -m venv .qsx-venv` in Command Prompt, then `.qsx-venv\Scripts\activate.bat`. Follow with the same install and demo commands.

For English, use `qsx-score --demo`. Other supported languages are `ja`, `ko`, `es` and `pt-BR`. 本地样例已经包含策略收益和 BTC 对照价格，安装后无须下载数据或克隆仓库。

For your own file, pass daily returns or account equity. To compare against holding, supply an overlapping price file with `date,close`.

```bash
qsx-score my_strategy.csv --benchmark my_prices.csv --json result.json
```

For PNG and PDF exports, install the drawing extra. JSON is included in the basic installation.

```bash
python -m pip install "qsx-score-free[card]==0.4.2"
qsx-score --demo --lang zh --out card.png --pdf report.pdf
```

Excel input requires the `excel` extra. To run the optional Streamlit app, clone the repository, install `python -m pip install -e ".[app,excel]"` and run `streamlit run app/streamlit_app.py`. The [tagged source archive](https://github.com/jianweiweng05/qsx-strategy-score/archive/refs/tags/v0.4.2.tar.gz) is an alternative installation source.

## Which files work?

| Input | What you get |
| --- | --- |
| Account returns with `date,return`, or equity with `date,equity` | A historical path score, drawdown, evidence checks and available benchmark comparisons. |
| Closed trades with entry time, exit time and trade return | Win rate, trade-return statistics and concentration of the best trades. One symbol and nonoverlapping positions are required. Account drawdown needs account-level observations. |

CSV, TSV, TXT and Excel are supported. Use `0.008` for a decimal return of 0.8%, write `0.8%`, or name the column `return_pct` and enter `0.8`. Flat periods may be written as `0` or `0%`. Both `2023-01-01` and `20230101` are calendar dates.

## Reading the score

The 0–100 score summarizes the submitted history. The grade and evidence status show whether the applicable checks passed. A provisional result identifies missing evidence. Read the hold comparison separately from the random-timing check. Maximum drawdown describes the observed peak-to-trough loss. Trade concentration uses the sum of positive per-trade percentage returns.

A return history alone cannot verify execution costs, code-level look-ahead or future performance. External calibration is still pending. [Input and comparison contract](https://github.com/jianweiweng05/qsx-strategy-score/blob/main/docs/input-comparison-contract.md) · [Calibration policy](https://github.com/jianweiweng05/qsx-strategy-score/blob/main/docs/calibration.md) · [More reproducible examples](https://github.com/jianweiweng05/qsx-strategy-score/blob/main/docs/case-studies.md)

## Other tools and documentation

- [Chrome extension](https://chromewebstore.google.com/detail/qsx-strategy-score/ledfoflekcjogmfnmomcnlkinfpblgck) for hosted scoring, and the [data privacy policy](https://github.com/jianweiweng05/qsx-strategy-score/blob/main/docs/privacy.md).
- [Free TradingView market indicator](https://www.tradingview.com/script/nY7jGyZu/), [optional risk overlay preview](https://www.quantscopex.com/tools) and [full strategy audit](https://www.quantscopex.com/report).
- [Scoring model](https://github.com/jianweiweng05/qsx-strategy-score/blob/main/docs/scoring.md), [release history](https://github.com/jianweiweng05/qsx-strategy-score/releases) and [security policy](https://github.com/jianweiweng05/qsx-strategy-score/blob/main/SECURITY.md).
