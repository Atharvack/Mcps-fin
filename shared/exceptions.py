"""Custom exceptions for MCP servers."""


class TickerNotFoundError(Exception):
    """Raised when a ticker symbol doesn't exist."""
    pass


class RateLimitError(Exception):
    """Raised when API rate limit is exceeded."""
    pass


class DataProviderError(Exception):
    """Generic data provider failure."""
    pass


class InvalidSymbolError(Exception):
    """Raised when ticker symbol format is invalid."""
    pass


class InvalidPeriodError(Exception):
    """Raised when time period is invalid."""
    pass


class MarketClosedError(Exception):
    """Raised when requesting intraday data outside market hours."""
    pass
