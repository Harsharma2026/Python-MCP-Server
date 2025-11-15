from typing import Any, Tuple
from cachetools import TTLCache
from .config import Settings


class CacheManager:
    def __init__(self, settings: Settings):
        self.settings = settings
        self._ticker = TTLCache(maxsize=settings.cache.max_cache_size, ttl=settings.cache.ticker_ttl_seconds)
        self._order_book = TTLCache(maxsize=settings.cache.max_cache_size, ttl=settings.cache.order_book_ttl_seconds)
        self._historical = TTLCache(maxsize=settings.cache.max_cache_size, ttl=settings.cache.historical_ttl_seconds)

    @staticmethod
    def key(*parts: Any) -> Tuple[Any, ...]:
        return tuple(parts)

    def get_ticker(self, key: Tuple[Any, ...]):
        return self._ticker.get(key)

    def set_ticker(self, key: Tuple[Any, ...], value: Any):
        self._ticker[key] = value

    def get_order_book(self, key: Tuple[Any, ...]):
        return self._order_book.get(key)

    def set_order_book(self, key: Tuple[Any, ...], value: Any):
        self._order_book[key] = value

    def get_historical(self, key: Tuple[Any, ...]):
        return self._historical.get(key)

    def set_historical(self, key: Tuple[Any, ...], value: Any):
        self._historical[key] = value