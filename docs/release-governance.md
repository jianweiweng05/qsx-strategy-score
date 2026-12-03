# Release governance

QSX Strategy Score is pre-v1.0. A release can change scoring behavior, but it must make the change visible and reproducible.

## When this policy applies

Follow this process for changes to score thresholds, caps, grades, tier eligibility, evidence rules, public headlines, or JSON semantics.

## Required release checks

1. Update [CHANGELOG.md](../CHANGELOG.md) with behavior and migration impact.
2. Update [calibration policy](calibration.md) if scoring or evidence semantics change.
3. Keep JSON changes additive where possible; document any changed meaning of an existing field.
4. Run `pytest -q` across the supported Python versions in CI.
5. Smoke-test CLI text, JSON, and PNG output for both benchmarked and unbenchmarked inputs.
6. Smoke-test each supported language and ensure no translation key falls back to its raw identifier.
7. Verify the Streamlit result path shows the right evidence state and next action.
8. Build source and wheel artifacts with `python -m build`.

## Release procedure

1. Merge the reviewed release commit to `main`.
2. Update the package version and changelog.
3. Create an annotated tag, for example `v0.2.0`.
4. Push the tag.
5. The tag workflow reruns tests, builds artifacts, uploads them to the workflow run, and creates the GitHub Release using the matching changelog section.
6. If the release workflow fails, do not retag silently. Fix the cause in a new commit, document the result, then create a corrective tag.

## Distribution status and PyPI prerequisites

The tag workflow tests and builds the versioned GitHub Release. The separate manually dispatched PyPI workflow checks out the approved tag, verifies it is reachable from main, checks distribution contents and requires a version that does not already exist. The project-bound publisher then uploads those exact build artifacts. Verify the PyPI file hashes and the offline demo from a fresh installation before directing users to the new version. Earlier published releases remain accessible by version.

Select the new stable tag in the PyPI workflow's `tag` input. Production checks
for a tested stable GitHub release every Monday at 04:00 Asia/Shanghai and requires the same runtime
files to be available on PyPI. It builds the website examples from that release,
then switches the website and scoring service together. The checked source tag and
file checksums are recorded on the deployment host. Website deployment and rollback
are maintained in `quantscopex-site/ops/sync_free_scorer.py` and its deployment script.

Core version (`qsx-score --version`), scoring-rule version and Chrome extension version are separate identities. Read the core version from the scoring response and the extension version from `chrome-extension/manifest.json`; verify the store listing separately.

## Proposed GitHub topics

Prepare these as separate topics, not one concatenated value: `python`, `quantitative-finance`, `algorithmic-trading`, `backtesting`, `strategy-analysis`, `risk-management`, `overfitting`, `deflated-sharpe-ratio`, `monte-carlo`, `tradingview`. This is a candidate list; changing repository metadata is a separate publishing action.

## Rollback

If a released scoring rule is materially wrong, publish a corrective release with clear migration notes. Do not hide the previous result: preserve its tag, explain the correction in the changelog, and add a regression case before reissuing the rule.
