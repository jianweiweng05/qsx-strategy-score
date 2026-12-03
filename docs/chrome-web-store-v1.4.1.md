# Chrome extension 1.4.1

## Package

Run `bash scripts/package_chrome_extension.sh` to build
`dist/qsx-strategy-score-chrome-v1.4.1.zip`.

## User-visible changes

- The toolbar popup and TradingView launch button use the official scoring API
  through the Manifest V3 worker. TradingView's page-origin network policy is
  handled at the extension boundary.
- File format, date and return-unit checks use the website's preflight endpoint.
  Each strategy or benchmark file can be up to 8 MB.
- Return/drawdown comparisons and next-step recommendations come from the same
  scoring core as the website. Unsupported timing checks keep their N/A explanation.
- Closed trades display trade count, win rate, mean/median return and concentration.
  Account scores and ratings display N/A for those files.
- Six interface languages have localized proxy and input-error explanations.
- The TradingView launch button uses DOM notifications. The worker sends
  requests when the user opens the asset selector or requests scoring.
- The popup's version is read from the manifest, and the core version is read
  from each result. Share links use the available website language routes.

## Verification

`node --test tests/test_chrome_contract.cjs tests/test_chrome_transport.cjs`
checks binary upload fidelity, preflight failures, size limits, message routing,
missing results and server-owned guidance for all six languages.

The `Chrome extension` GitHub workflow generates fixtures with the public core
and tests an installed extension in an isolated Chromium profile. It exercises
both the popup and the actual TradingView content script. The test page permits
same-origin connections, and all scoring requests must come from the worker.

The packaged permissions cover storage, the official QSX website and TradingView.
The privacy policy describes preflight, scoring and optional artifact delivery.

## Distribution

Publish the package under `chrome-v1.4.1` with `--latest=false`. This preserves
the scoring-core release selected by the website's weekly synchronization.
Upload the same ZIP to the existing Chrome Web Store item and submit it for review.
Record the store's resulting submission status separately from the GitHub release.

## Reviewer test steps

1. Open the toolbar popup and choose English or Chinese.
2. Upload `qsx_strategy_score/data/btc-ma200-returns.csv` from the repository.
3. Run scoring and compare the result with the public website example.
4. Open TradingView's Strategy Tester, use its QSX button and score the same file.
5. Upload an accepted closed-trade log to inspect descriptive statistics and N/A
   account metrics. PNG and PDF downloads use the corresponding report type.
