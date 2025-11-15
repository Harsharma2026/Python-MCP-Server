import asyncio
from typing import AsyncGenerator, Optional

from .config import Settings
from .data_provider import MarketDataProvider
from .errors import error_to_dict, MarketDataError


def _maybe_import_mcp():
    # Try fastmcp first (commonly used implementation), then fallback to mcp
    try:
        from fastmcp import FastMCP  # type: ignore
        return FastMCP, None
    except Exception:
        pass
    try:
        from mcp.server.fastmcp import FastMCP  # type: ignore
        from mcp.types import TextContent  # type: ignore
        return FastMCP, TextContent
    except Exception:
        return None, None


async def subscribe_ticker_stream(
    provider: MarketDataProvider,
    symbol: str,
    exchange: Optional[str],
    interval_seconds: int,
    duration_seconds: int,
) -> AsyncGenerator[dict, None]:
    elapsed = 0
    while elapsed < duration_seconds:
        try:
            t = provider.fetch_ticker(symbol, exchange)
            yield {"symbol": t.symbol, "price": t.price, "timestamp": t.timestamp}
        except MarketDataError as e:
            yield error_to_dict(e)
        await asyncio.sleep(interval_seconds)
        elapsed += interval_seconds


def main():
    FastMCP, TextContent = _maybe_import_mcp()
    if FastMCP is None:
        print("MCP library not available. Install 'fastmcp' or 'mcp' to run the server.")
        return

    settings = Settings()
    provider = MarketDataProvider(settings)
    app = FastMCP(name="mcp-crypto-server")

    def out(text: str):
        if TextContent is not None:
            return TextContent(text=text)
        return text

    @app.tool()
    def fetch_ticker(symbol: str, exchange: str = settings.exchange.default_exchange_id):
        try:
            t = provider.fetch_ticker(symbol, exchange)
            return out(f"{t.symbol} {t.price}")
        except MarketDataError as e:
            return out(str(error_to_dict(e)))

    @app.tool()
    def fetch_order_book(symbol: str, exchange: str = settings.exchange.default_exchange_id, limit: int = 50):
        try:
            ob = provider.fetch_order_book(symbol, exchange, limit)
            best_bid = ob.bids[0].price if ob.bids else None
            best_ask = ob.asks[0].price if ob.asks else None
            return out(f"{symbol} bid {best_bid} ask {best_ask}")
        except MarketDataError as e:
            return out(str(error_to_dict(e)))

    @app.tool()
    def fetch_historical(
        symbol: str,
        exchange: str = settings.exchange.default_exchange_id,
        timeframe: str = "1h",
        since: Optional[int] = None,
        until: Optional[int] = None,
        limit: int = 1000,
    ):
        try:
            series = provider.fetch_historical(symbol, exchange, timeframe, since, until, limit)
            count = len(series.candles)
            return out(f"{symbol} {timeframe} candles: {count}")
        except MarketDataError as e:
            return out(str(error_to_dict(e)))

    @app.tool()
    async def subscribe_ticker(
        symbol: str,
        exchange: str = settings.exchange.default_exchange_id,
        interval_seconds: int = 1,
        duration_seconds: int = 30,
    ):
        async for event in subscribe_ticker_stream(provider, symbol, exchange, interval_seconds, duration_seconds):
            yield out(str(event))

    app.run()


if __name__ == "__main__":
    main()