from unittest.mock import MagicMock, patch
import pytest

from mcp_crypto_server.data_provider import MarketDataProvider
from mcp_crypto_server.config import Settings
from mcp_crypto_server.errors import ExchangeNotFoundError, SymbolNotFoundError


@patch("mcp_crypto_server.data_provider.ccxt")
def test_fetch_ticker_success(mock_ccxt):
    class Exchange:
        def __init__(self, *_args, **_kwargs):
            pass

        def fetch_ticker(self, symbol):
            return {"symbol": symbol, "last": 123.45, "timestamp": 1700000000000}

    mock_ccxt.binance = Exchange

    p = MarketDataProvider(Settings())
    t = p.fetch_ticker("BTC/USDT", "binance")
    assert t.symbol == "BTC/USDT"
    assert t.price == 123.45


@patch("mcp_crypto_server.data_provider.ccxt")
def test_fetch_order_book_success_and_cache(mock_ccxt):
    class Exchange:
        def __init__(self, *_args, **_kwargs):
            pass

        def fetch_order_book(self, symbol, limit=50):
            return {"bids": [[100, 1.0]], "asks": [[101, 2.0]], "timestamp": 1700000000001}

    mock_ccxt.binance = Exchange

    p = MarketDataProvider(Settings())
    ob1 = p.fetch_order_book("ETH/USDT", "binance", limit=50)
    ob2 = p.fetch_order_book("ETH/USDT", "binance", limit=50)
    assert ob1.bids[0].price == 100
    assert ob1.asks[0].price == 101
    assert ob1 is ob2


@patch("mcp_crypto_server.data_provider.ccxt")
def test_fetch_historical_filters_until_and_cache(mock_ccxt):
    class Exchange:
        def __init__(self, *_args, **_kwargs):
            pass

        def fetch_ohlcv(self, symbol, timeframe="1h", since=None, limit=1000):
            return [
                [1700000000000, 1, 2, 0.5, 1.5, 100],
                [1700003600000, 1.6, 2.1, 1.2, 1.9, 120],
                [1700007200000, 2.0, 2.5, 1.8, 2.2, 130],
            ]

    mock_ccxt.binance = Exchange

    p = MarketDataProvider(Settings())
    series = p.fetch_historical("SOL/USDT", "binance", timeframe="1h", until=1700003600000)
    assert len(series.candles) == 2
    series2 = p.fetch_historical("SOL/USDT", "binance", timeframe="1h", until=1700003600000)
    assert series is series2


def test_exchange_not_found():
    p = MarketDataProvider(Settings())
    with pytest.raises(ExchangeNotFoundError):
        p.fetch_ticker("BTC/USDT", "nonexistent")


@patch("mcp_crypto_server.data_provider.ccxt")
def test_symbol_error_mapping(mock_ccxt):
    class Exchange:
        def __init__(self, *_args, **_kwargs):
            pass

        def fetch_ticker(self, symbol):
            class SymbolError(Exception):
                pass

            raise SymbolError("unknown symbol")

    mock_ccxt.binance = Exchange

    p = MarketDataProvider(Settings())
    with pytest.raises(SymbolNotFoundError):
        p.fetch_ticker("BAD/PAIR", "binance")