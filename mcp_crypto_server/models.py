from typing import Optional, List
from pydantic import BaseModel, Field


class TickerRequest(BaseModel):
    symbol: str = Field(min_length=1)
    exchange: str = Field(default="binance")


class OrderBookRequest(BaseModel):
    symbol: str = Field(min_length=1)
    exchange: str = Field(default="binance")
    limit: int = Field(default=50, ge=1, le=5000)


class HistoricalRequest(BaseModel):
    symbol: str = Field(min_length=1)
    exchange: str = Field(default="binance")
    timeframe: str = Field(default="1h")
    since: Optional[int] = Field(default=None, description="Epoch ms")
    until: Optional[int] = Field(default=None, description="Epoch ms")
    limit: int = Field(default=1000, ge=1, le=10000)


class Ticker(BaseModel):
    symbol: str
    price: float
    timestamp: Optional[int] = None
    info: dict


class OrderBookLevel(BaseModel):
    price: float
    amount: float


class OrderBook(BaseModel):
    symbol: str
    bids: List[OrderBookLevel]
    asks: List[OrderBookLevel]
    timestamp: Optional[int] = None


class OHLCV(BaseModel):
    timestamp: int
    open: float
    high: float
    low: float
    close: float
    volume: float


class HistoricalSeries(BaseModel):
    symbol: str
    timeframe: str
    candles: List[OHLCV]