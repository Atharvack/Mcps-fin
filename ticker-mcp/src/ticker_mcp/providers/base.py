"""Abstract base class for stock data providers."""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional, Any


class QuoteData:
    """Structured quote data."""

    def __init__(
        self,
        symbol: str,
        price: float,
        volume: int,
        bid: Optional[float] = None,
        ask: Optional[float] = None,
        bid_size: Optional[int] = None,
        ask_size: Optional[int] = None,
        day_high: Optional[float] = None,
        day_low: Optional[float] = None,
        open_price: Optional[float] = None,
        prev_close: Optional[float] = None,
        change: Optional[float] = None,
        change_pct: Optional[float] = None,
        market_cap: Optional[int] = None,
        currency: str = "USD",
        exchange: Optional[str] = None,
        timestamp: Optional[datetime] = None,
        data_source: str = "unknown",
    ):
        self.symbol = symbol
        self.price = price
        self.volume = volume
        self.bid = bid
        self.ask = ask
        self.bid_size = bid_size
        self.ask_size = ask_size
        self.day_high = day_high
        self.day_low = day_low
        self.open_price = open_price
        self.prev_close = prev_close
        self.change = change
        self.change_pct = change_pct
        self.market_cap = market_cap
        self.currency = currency
        self.exchange = exchange
        self.timestamp = timestamp or datetime.utcnow()
        self.data_source = data_source

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "symbol": self.symbol,
            "price": self.price,
            "volume": self.volume,
            "bid": self.bid,
            "ask": self.ask,
            "bid_size": self.bid_size,
            "ask_size": self.ask_size,
            "day_high": self.day_high,
            "day_low": self.day_low,
            "open": self.open_price,
            "prev_close": self.prev_close,
            "change": self.change,
            "change_pct": self.change_pct,
            "market_cap": self.market_cap,
            "currency": self.currency,
            "exchange": self.exchange,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "data_source": self.data_source,
        }


class OHLCVBar:
    """Structured OHLCV bar."""

    def __init__(
        self,
        date: str,
        open_price: float,
        high: float,
        low: float,
        close: float,
        volume: int,
        adj_close: Optional[float] = None,
    ):
        self.date = date
        self.open = open_price
        self.high = high
        self.low = low
        self.close = close
        self.volume = volume
        self.adj_close = adj_close or close

    def to_dict(self) -> dict:
        return {
            "date": self.date,
            "open": self.open,
            "high": self.high,
            "low": self.low,
            "close": self.close,
            "volume": self.volume,
            "adj_close": self.adj_close,
        }


class TickerInfo:
    """Structured ticker information."""

    def __init__(
        self,
        symbol: str,
        company_name: str,
        sector: Optional[str] = None,
        industry: Optional[str] = None,
        market_cap: Optional[int] = None,
        pe_ratio: Optional[float] = None,
        eps: Optional[float] = None,
        dividend_yield: Optional[float] = None,
        beta: Optional[float] = None,
        fifty_two_week_high: Optional[float] = None,
        fifty_two_week_low: Optional[float] = None,
        avg_volume: Optional[int] = None,
        description: Optional[str] = None,
        website: Optional[str] = None,
        exchange: Optional[str] = None,
    ):
        self.symbol = symbol
        self.company_name = company_name
        self.sector = sector
        self.industry = industry
        self.market_cap = market_cap
        self.pe_ratio = pe_ratio
        self.eps = eps
        self.dividend_yield = dividend_yield
        self.beta = beta
        self.fifty_two_week_high = fifty_two_week_high
        self.fifty_two_week_low = fifty_two_week_low
        self.avg_volume = avg_volume
        self.description = description
        self.website = website
        self.exchange = exchange

    def to_dict(self) -> dict:
        return {
            "symbol": self.symbol,
            "company_name": self.company_name,
            "sector": self.sector,
            "industry": self.industry,
            "market_cap": self.market_cap,
            "pe_ratio": self.pe_ratio,
            "eps": self.eps,
            "dividend_yield": self.dividend_yield,
            "beta": self.beta,
            "fifty_two_week_high": self.fifty_two_week_high,
            "fifty_two_week_low": self.fifty_two_week_low,
            "avg_volume": self.avg_volume,
            "description": self.description,
            "website": self.website,
            "exchange": self.exchange,
        }


class BaseProvider(ABC):
    """Abstract base for data providers."""

    @abstractmethod
    async def get_quote(self, symbol: str) -> QuoteData:
        """Fetch current quote data."""
        pass

    @abstractmethod
    async def get_batch_quotes(self, symbols: list[str]) -> dict[str, Any]:
        """Fetch quotes for multiple symbols."""
        pass

    @abstractmethod
    async def get_history(
        self, symbol: str, period: str, interval: str
    ) -> list[OHLCVBar]:
        """Fetch historical OHLCV data."""
        pass

    @abstractmethod
    async def get_ticker_info(self, symbol: str) -> TickerInfo:
        """Fetch company information."""
        pass

    @abstractmethod
    async def search_ticker(self, query: str) -> list[dict]:
        """Search for ticker symbols."""
        pass
