class MarketDataError(Exception):
    pass


class ValidationError(MarketDataError):
    pass


class ExchangeNotFoundError(MarketDataError):
    def __init__(self, exchange_id: str):
        super().__init__(f"Exchange not found: {exchange_id}")


class NetworkError(MarketDataError):
    pass


class RateLimitError(MarketDataError):
    pass


class SymbolNotFoundError(MarketDataError):
    def __init__(self, symbol: str):
        super().__init__(f"Symbol not found: {symbol}")


def error_to_dict(err: Exception) -> dict:
    name = err.__class__.__name__
    return {"error": name, "message": str(err)}