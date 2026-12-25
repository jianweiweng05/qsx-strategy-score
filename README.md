# QSX Strategy Score

[![Tests](https://github.com/jianweiweng05/qsx-strategy-score/actions/workflows/tests.yml/badge.svg)](https://github.com/jianweiweng05/qsx-strategy-score/actions/workflows/tests.yml)
[![PyPI](https://img.shields.io/pypi/v/qsx-score-free)](https://pypi.org/project/qsx-score-free/)
[![MIT license](https://img.shields.io/badge/License-MIT-green.svg)](https://github.com/jianweiweng05/qsx-strategy-score/blob/main/LICENSE)

Screen a trading backtest for free. See how much it fell from its peak, how its return and drawdown compare with holding the asset, and which checks your data supports.

## Get started / 快速上手

| 1 · Try online / 在线体验 | 2 · Run offline / 本地运行 | 3 · Use your data / 导入数据 |
| --- | --- | --- |
| [English demo](https://www.quantscopex.com/score?sample=btc-ma200&utm_source=github&utm_medium=readme&utm_content=hero_scorecard) · [中文样例](https://www.quantscopex.com/zh/score?sample=btc-ma200&utm_source=github&utm_medium=readme&utm_content=zh_quickstart) | [Install from PyPI](#run-locally) · [本地安装](#run-locally) | [CSV formats & commands](#use-your-own-data) · [文件格式与示例](#use-your-own-data) |

No account or installation is required on the website. Local scoring keeps strategy files on your computer.

> **Feedback / 意见与建议**
>
> Have an idea to improve the scoring method, features, results, or experience? [💡 Submit a suggestion / 提交优化建议](https://github.com/jianweiweng05/qsx-strategy-score/issues/new?template=feature_request.yml) · [Report a bug / 问题反馈](https://github.com/jianweiweng05/qsx-strategy-score/issues/new?template=bug_report.yml).
>
> GitHub sign-in required; posts are public. Please do not include private strategy files, account records or credentials.
>
> 欢迎提出合理的评分方法、功能、结果呈现和使用体验建议；点击即打开填写表单。需登录 GitHub，提交内容公开，请勿填写私有策略、实盘账户信息或密钥。

[![Actual QSX v0.4.2 BTC MA200 scorecard: 79.6, provisional; lower drawdown but no proven timing edge](assets/readme/btc-ma200-v042.png)](https://www.quantscopex.com/score?sample=btc-ma200&utm_source=github&utm_medium=readme&utm_content=hero_scorecard)

Actual local CLI PNG export, using the bundled historical BTC sample. Not a live account or a forecast.
以上是本地 CLI 实际生成的评分卡（v0.4.2），基于内置 BTC 历史样例，非实盘或未来收益。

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

## Three worked examples / 三个可复现实例

| Example / 示例 | Path score / 路径分 | Verdict / 结论 | Annualized / 年化 | Max drawdown / 回撤 |
| --- | ---: | --- | ---: | ---: |
| Historical BTC MA200 / BTC 趋势策略 | 79.6 | PROVISIONAL · 暂定 | 23.47% | -64.09% |
| Historical BTC buy & hold / BTC 持有 | 81.5 | PROVISIONAL · 暂定 | 34.74% | -83.19% |
| Synthetic too-smooth path / 人工平滑异常曲线 | 59.0 | FLAGGED · 异常 | 68.58% | -0.20% |

The BTC cases share the same 3,236 daily observations and `crypto` profile. Holding matched its benchmark; its higher score is not evidence of skill or a recommendation. The 800-day artificial example is a diagnostic fixture without a benchmark, using the `other` profile. The scorer flags suspicious smoothness and extreme Sharpe, not proven fraud. A score and its evidence grade must be read together.

前两项是同一历史区间、同一资产类别下的真实价格数据回放；持有分数较高不代表有择时能力。第三项是人工构造的测试曲线，用于验证异常识别（非真实收益），不能与前两项直接排名。[Reproduction steps / 一键复现及口径](docs/quickstart-cases.md).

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

## Use your own data

Pass account returns (`date,return`) or equity (`date,equity`). Provide a matching asset's daily closing prices (`date,close`) for the holding comparison.

```bash
# BTC example: choose the actual asset class before assessing the strategy
qsx-score my_strategy.csv --benchmark my_prices.csv --profile crypto --json result.json
```

`--profile` selects asset-class risk tolerances, not the benchmark itself. Choices: `crypto` (e.g. BTC), `altcoin`, `stock_index`, and `other` (default, if uncertain). Keep the same profile for like-for-like comparisons. The bundled BTC demo uses `crypto` and scores 79.6; replaying the same data with the default `other` scores 78.5. Set `--profile crypto` to reproduce it exactly. The JSON result records the effective setting at `meta.profile`. [Exact replay commands](docs/quickstart-cases.md#replay-the-demo-exactly).

中文：`--profile` 是资产风险口径而不是对照标的。BTC 使用 `crypto`；默认 `other` 的风险容忍度不同，同一数据会得到不同分数。比较时请保持口径相同。实际口径见 JSON 的 `meta.profile`。

For PNG and PDF exports, install the drawing extra. JSON is included in the basic installation.

```bash
python -m pip install "qsx-score-free[card]==0.4.2"
qsx-score --demo --lang zh --out card.png --pdf report.pdf
```

Excel input requires the `excel` extra. To run the optional Streamlit app, clone the repository, install `python -m pip install -e ".[app,excel]"` and run `streamlit run app/streamlit_app.py`. Select the asset-class risk profile there too; the result displays the effective setting. The [tagged source archive](https://github.com/jianweiweng05/qsx-strategy-score/archive/refs/tags/v0.4.2.tar.gz) is an alternative installation source.

## Which files work?

| Input | What you get |
| --- | --- |
| Account returns with `date,return`, or equity with `date,equity` | A historical path score, drawdown, evidence checks and available benchmark comparisons. |
| Closed trades with entry time, exit time and trade return | Win rate, trade-return statistics and concentration of the best trades. One symbol and nonoverlapping positions are required. Account drawdown needs account-level observations. |

CSV, TSV, TXT and Excel are supported. Use `0.008` for a decimal return of 0.8%, write `0.8%`, or name the column `return_pct` and enter `0.8`. Flat periods may be written as `0` or `0%`. Both `2023-01-01` and `20230101` are calendar dates.

## Reading the score

The 0–100 score summarizes the submitted history. The grade and evidence status show whether the applicable checks passed. A provisional result identifies missing evidence. Read the hold comparison separately from the random-timing check. Maximum drawdown describes the observed peak-to-trough loss. Trade concentration uses the sum of positive per-trade percentage returns.

A return history alone cannot verify execution costs, code-level look-ahead or future performance. External calibration is still pending. [Input and comparison contract](https://github.com/jianweiweng05/qsx-strategy-score/blob/main/docs/input-comparison-contract.md) · [Calibration policy](https://github.com/jianweiweng05/qsx-strategy-score/blob/main/docs/calibration.md) · [More reproducible examples](https://github.com/jianweiweng05/qsx-strategy-score/blob/main/docs/case-studies.md)

## Next steps / 下一步

- [Free QSX Crypto Risk Planner](https://jianweiweng05.github.io/qsx-crypto-risk-planner/?via=score#calculator) · [免费仓位试算](https://jianweiweng05.github.io/qsx-crypto-risk-planner/zh.html?via=score#calculator): explore how position sizing changes drawdown; opens a separate synthetic example, not the scorecard data or a recommendation.
- [Optional Pro strategy audit / 专业尽调](https://www.quantscopex.com/report?utm_source=github&utm_medium=readme&utm_campaign=qsx_strategy_score): for users who need deeper evidence, costs and stress analysis. Free screening remains available.
- [GitHub Issues / 问题与建议](https://github.com/jianweiweng05/qsx-strategy-score/issues) · [Contributing guide / 贡献指南](CONTRIBUTING.md). Share only public or synthetic examples.

## Other tools and documentation

- [Chrome extension](https://chromewebstore.google.com/detail/qsx-strategy-score/ledfoflekcjogmfnmomcnlkinfpblgck) for hosted scoring, and the [data privacy policy](https://github.com/jianweiweng05/qsx-strategy-score/blob/main/docs/privacy.md).
- [Free TradingView market indicator](https://www.tradingview.com/script/nY7jGyZu/), [optional risk overlay preview](https://www.quantscopex.com/tools).
- [Scoring model](https://github.com/jianweiweng05/qsx-strategy-score/blob/main/docs/scoring.md), [release history](https://github.com/jianweiweng05/qsx-strategy-score/releases) and [security policy](https://github.com/jianweiweng05/qsx-strategy-score/blob/main/SECURITY.md).
