"""YFinance data provider implementation."""

import os
import sys
import logging
from datetime import datetime
import yfinance as yf
from ..providers.base import (
    BaseProvider,
    QuoteData,
    OHLCVBar,
    TickerInfo,
)
import sys

# Add project root to sys.path dynamically
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))
from shared.exceptions import TickerNotFoundError, DataProviderError
from shared.validators import validate_symbol, validate_period, validate_interval

logger = logging.getLogger(__name__)


class YFinanceProvider(BaseProvider):
    """YFinance data provider (no API key required)."""

    async def get_quote(self, symbol: str) -> QuoteData:
        """Fetch current quote from yfinance."""
        symbol = validate_symbol(symbol)

        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info

            if not info or info.get("regularMarketPrice") is None:
                raise TickerNotFoundError(f"Ticker '{symbol}' not found or has no data")

            price = info.get("currentPrice") or info.get("regularMarketPrice", 0)
            if price == 0:
                raise TickerNotFoundError(f"Ticker '{symbol}' not found or has no data")

            return QuoteData(
                symbol=symbol,
                price=float(price),
                volume=int(info.get("volume", 0) or 0),
                bid=info.get("bid"),
                ask=info.get("ask"),
                bid_size=info.get("bidSize"),
                ask_size=info.get("askSize"),
                day_high=info.get("dayHigh"),
                day_low=info.get("dayLow"),
                open_price=info.get("open"),
                prev_close=info.get("previousClose"),
                change=float(price) - float(info.get("previousClose", price)),
                change_pct=100
                * (float(price) - float(info.get("previousClose", price)))
                / float(info.get("previousClose", price))
                if info.get("previousClose")
                else 0,
                market_cap=info.get("marketCap"),
                currency=info.get("currency", "USD"),
                exchange=info.get("exchange"),
                timestamp=datetime.utcnow(),
                data_source="yfinance",
            )
        except TickerNotFoundError:
            raise
        except Exception as e:
            logger.exception(f"Error fetching quote for {symbol}")
            raise DataProviderError(f"Failed to fetch quote for {symbol}: {str(e)}")

    async def get_batch_quotes(self, symbols: list[str]) -> dict:
        """Fetch quotes for multiple symbols."""
        if len(symbols) > 20:
            raise ValueError("Maximum 20 symbols per request")

        results = {"quotes": {}, "success_count": 0, "error_count": 0}

        for sym in symbols:
            try:
                quote = await self.get_quote(sym)
                results["quotes"][sym] = quote.to_dict()
                results["success_count"] += 1
            except TickerNotFoundError:
                results["quotes"][sym] = {"error": f"Ticker '{sym}' not found"}
                results["error_count"] += 1
            except Exception as e:
                results["quotes"][sym] = {"error": str(e)}
                results["error_count"] += 1

        results["timestamp"] = datetime.utcnow().isoformat()
        return results

    async def get_history(
        self, symbol: str, period: str = "1mo", interval: str = "1d"
    ) -> list[OHLCVBar]:
        """Fetch historical data from yfinance."""
        symbol = validate_symbol(symbol)
        period = validate_period(period)
        interval = validate_interval(interval)

        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(
                period=period, interval=interval, auto_adjust=True, prepost=False
            )

            if df.empty:
                raise TickerNotFoundError(f"No historical data for {symbol}")

            bars = []
            for date, row in df.iterrows():
                date_str = date.strftime("%Y-%m-%d")
                bar = OHLCVBar(
                    date=date_str,
                    open_price=float(row["Open"]),
                    high=float(row["High"]),
                    low=float(row["Low"]),
                    close=float(row["Close"]),
                    volume=int(row["Volume"]),
                    adj_close=float(row.get("Adj Close", row["Close"])),
                )
                bars.append(bar)

            return bars
        except TickerNotFoundError:
            raise
        except Exception as e:
            logger.exception(f"Error fetching history for {symbol}")
            raise DataProviderError(
                f"Failed to fetch history for {symbol}: {str(e)}"
            )

    async def get_ticker_info(self, symbol: str) -> TickerInfo:
        """Fetch ticker info from yfinance."""
        symbol = validate_symbol(symbol)

        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info

            if not info or info.get("regularMarketPrice") is None:
                raise TickerNotFoundError(f"Ticker '{symbol}' not found")

            return TickerInfo(
                symbol=symbol,
                company_name=info.get("longName", symbol),
                sector=info.get("sector"),
                industry=info.get("industry"),
                market_cap=info.get("marketCap"),
                pe_ratio=info.get("trailingPE"),
                eps=info.get("trailingEps"),
                dividend_yield=info.get("dividendYield"),
                beta=info.get("beta"),
                fifty_two_week_high=info.get("fiftyTwoWeekHigh"),
                fifty_two_week_low=info.get("fiftyTwoWeekLow"),
                avg_volume=info.get("averageVolume"),
                description=info.get("longBusinessSummary"),
                website=info.get("website"),
                exchange=info.get("exchange"),
            )
        except TickerNotFoundError:
            raise
        except Exception as e:
            logger.exception(f"Error fetching info for {symbol}")
            raise DataProviderError(f"Failed to fetch info for {symbol}: {str(e)}")

    async def search_ticker(self, query: str) -> list[dict]:
        """
        Search for ticker symbols.
        Note: yfinance doesn't have a search API, so we return a basic result.
        """
        if not query or len(query) < 1:
            raise ValueError("Search query must be at least 1 character")

        # yfinance doesn't have a search endpoint; return a placeholder
        logger.warning(
            "yfinance search_ticker not fully implemented; recommend Finnhub for search"
        )
        return [
            {
                "symbol": query.upper(),
                "name": f"Unable to fetch full search results (yfinance limitation)",
                "exchange": "Unknown",
            }
        ]
