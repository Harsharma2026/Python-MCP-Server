from typing import List, Optional

import ccxt  # type: ignore

from .config import Settings
from .errors import (
    ExchangeNotFoundError,
    MarketDataError,
    NetworkError,
    RateLimitError,
    SymbolNotFoundError,
)
from .models import (
    OrderBook,
    OrderBookLevel,
    Ticker,
    HistoricalSeries,
    OHLCV,
)
from .cache import CacheManager


class MarketDataProvider:
    def __init__(self, settings: Optional[Settings] = None):
        self.settings = settings or Settings()
        self.cache = CacheManager(self.settings)

    def _get_exchange(self, exchange_id: str):
        if not hasattr(ccxt, exchange_id):
            raise ExchangeNotFoundError(exchange_id)

        exchange_class = getattr(ccxt, exchange_id)
        exchange = exchange_class({"enableRateLimit": self.settings.exchange.enable_rate_limit})
        return exchange

    def fetch_ticker(self, symbol: str, exchange_id: Optional[str] = None) -> Ticker:
        ex_id = exchange_id or self.settings.exchange.default_exchange_id
        key = self.cache.key("ticker", ex_id, symbol)
        cached = self.cache.get_ticker(key)
        if cached is not None:
            return cached

        exchange = self._get_exchange(ex_id)
        try:
            data = exchange.fetch_ticker(symbol)
        except Exception as e:
            name = e.__class__.__name__
            if "NetworkError" in name:
                raise NetworkError(str(e))
            if "RateLimit" in name:
                raise RateLimitError(str(e))
            if "Symbol" in name:
                raise SymbolNotFoundError(symbol)
            raise MarketDataError(str(e))

        ticker = Ticker(
            symbol=symbol,
            price=float(data.get("last") or data.get("close") or data.get("ask") or data.get("bid") or 0.0),
            timestamp=data.get("timestamp"),
            info=data,
        )
        self.cache.set_ticker(key, ticker)
        return ticker

    def fetch_order_book(self, symbol: str, exchange_id: Optional[str] = None, limit: int = 50) -> OrderBook:
        ex_id = exchange_id or self.settings.exchange.default_exchange_id
        key = self.cache.key("orderbook", ex_id, symbol, limit)
        cached = self.cache.get_order_book(key)
        if cached is not None:
            return cached

        exchange = self._get_exchange(ex_id)
        try:
            data = exchange.fetch_order_book(symbol, limit=limit)
        except Exception as e:
            name = e.__class__.__name__
            if "NetworkError" in name:
                raise NetworkError(str(e))
            if "RateLimit" in name:
                raise RateLimitError(str(e))
            if "Symbol" in name:
                raise SymbolNotFoundError(symbol)
            raise MarketDataError(str(e))

        bids = [OrderBookLevel(price=float(p), amount=float(a)) for p, a in data.get("bids", [])]
        asks = [OrderBookLevel(price=float(p), amount=float(a)) for p, a in data.get("asks", [])]

        ob = OrderBook(symbol=symbol, bids=bids, asks=asks, timestamp=data.get("timestamp"))
        self.cache.set_order_book(key, ob)
        return ob

    def fetch_historical(
        self,
        symbol: str,
        exchange_id: Optional[str] = None,
        timeframe: str = "1h",
        since: Optional[int] = None,
        until: Optional[int] = None,
        limit: int = 1000,
    ) -> HistoricalSeries:
        ex_id = exchange_id or self.settings.exchange.default_exchange_id
        key = self.cache.key("ohlcv", ex_id, symbol, timeframe, since, until, limit)
        cached = self.cache.get_historical(key)
        if cached is not None:
            return cached

        exchange = self._get_exchange(ex_id)
        try:
            raw = exchange.fetch_ohlcv(symbol, timeframe=timeframe, since=since, limit=limit)
        except Exception as e:
            name = e.__class__.__name__
            if "NetworkError" in name:
                raise NetworkError(str(e))
            if "RateLimit" in name:
                raise RateLimitError(str(e))
            if "Symbol" in name:
                raise SymbolNotFoundError(symbol)
            raise MarketDataError(str(e))

        candles: List[OHLCV] = []
        for c in raw:
            ts, o, h, l, cl, v = c
            if until is not None and ts > until:
                continue
            candles.append(OHLCV(timestamp=int(ts), open=float(o), high=float(h), low=float(l), close=float(cl), volume=float(v)))

        series = HistoricalSeries(symbol=symbol, timeframe=timeframe, candles=candles)
        self.cache.set_historical(key, series)
        return series