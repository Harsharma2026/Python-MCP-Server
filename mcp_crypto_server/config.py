from pydantic import BaseModel, Field


class CacheSettings(BaseModel):
    ticker_ttl_seconds: int = Field(default=5)
    order_book_ttl_seconds: int = Field(default=3)
    historical_ttl_seconds: int = Field(default=300)
    max_cache_size: int = Field(default=1024)


class ExchangeSettings(BaseModel):
    default_exchange_id: str = Field(default="binance")
    enable_rate_limit: bool = Field(default=True)


class Settings(BaseModel):
    cache: CacheSettings = Field(default_factory=CacheSettings)
    exchange: ExchangeSettings = Field(default_factory=ExchangeSettings)