"""Offline checks for the Nano (XNO) benchmark asset: registry entry, filename
recognition and the Binance fetch path, with the network stubbed out."""
import pandas as pd
import pytest

from qsx_strategy_score import assets
from qsx_strategy_score.asset_library import key_from_filename


def test_xno_registry_entry_uses_binance_xnousdt():
    asset = assets.ASSET_BY_KEY["XNO"]
    assert (asset.name, asset.asset_class, asset.source, asset.symbol, asset.profile) == (
        "Nano", "crypto", "binance", "XNOUSDT", "altcoin")


@pytest.mark.parametrize("filename", [
    "BINANCE_XNOUSDT.csv",
    "LuxAlgo_BINANCE_XNOUSDT.P.csv",
    "xno_strategy_returns.csv",
    "XNO1D_backtest.csv",
    "KRAKEN_NANOUSD.csv",
    "nano-usdt-daily.csv",
    "NANOUSDT_returns.tsv",
])
def test_xno_and_nano_filenames_resolve_to_xno(filename):
    assert key_from_filename(filename) == "XNO"


@pytest.mark.parametrize("filename", [
    "nanosecond_timing.csv",
    "BINANCE_XNOUSDT_vs_BTCUSDT.csv",  # two assets: left to correlation
])
def test_xno_matching_stays_exact(filename):
    assert key_from_filename(filename) is None


def test_xno_refresh_fetches_xnousdt_from_the_2022_listing(monkeypatch, tmp_path):
    monkeypatch.setenv("QSX_SCORE_DATA_DIR", str(tmp_path))
    urls = []
    day = 86_400_000
    first = 1_643_328_000_000  # 2022-01-28 00:00 UTC, the first XNOUSDT daily bar

    def fake_http_json(url, timeout=25.0, retries=2):
        urls.append(url)
        return [[first + i * day, "3.5", "3.9", "3.1", str(3.6 + i / 100), "1000",
                 first + (i + 1) * day - 1] for i in range(3)]

    monkeypatch.setattr(assets, "_http_json", fake_http_json)
    status = assets.refresh_asset(assets.ASSET_BY_KEY["XNO"], full=True)

    assert status["ok"] is True and status["rows"] == 3
    assert status["start"] == "2022-01-28"
    assert len(urls) == 1 and "symbol=XNOUSDT" in urls[0] and "interval=1d" in urls[0]
    close = pd.read_csv(tmp_path / "XNO.csv", parse_dates=["date"])["close"]
    assert list(close.round(2)) == [3.6, 3.61, 3.62]
