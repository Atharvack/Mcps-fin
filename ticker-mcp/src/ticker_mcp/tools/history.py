"""History tools for ticker-mcp."""

from mcp.server.fastmcp import FastMCP
from mcp.types import CallToolResult, TextContent
import os
import sys
import logging

# Add project root to sys.path dynamically
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))

from shared.exceptions import TickerNotFoundError, DataProviderError
from shared.validators import validate_symbol, validate_period, validate_interval
from ..providers import YFinanceProvider

logger = logging.getLogger(__name__)
logger.propagate = True
provider = YFinanceProvider()


def register_history_tools(mcp: FastMCP):
    """Register history-related tools."""

    @mcp.tool()
    async def get_history(
        symbol: str, period: str = "1mo", interval: str = "1d"
    ) -> str:
        """
        Get historical OHLCV price data for a stock symbol.

        Args:
            symbol: Stock ticker symbol
            period: Time period — one of: '1d','5d','1mo','3mo','6mo','1y','2y','5y','10y','ytd','max'
            interval: Bar interval — one of: '1m','5m','15m','30m','1h','1d','1wk','1mo'

        Returns:
            JSON string with OHLCV bars
        """
        logger.info(f"[ticker-mcp] Accessing get_history tool: symbol={symbol}, period={period}, interval={interval}")
        try:
            validate_symbol(symbol)
            validate_period(period)
            validate_interval(interval)

            bars = await provider.get_history(symbol, period, interval)
            return str(
                {
                    "symbol": symbol,
                    "period": period,
                    "interval": interval,
                    "data": [bar.to_dict() for bar in bars],
                    "record_count": len(bars),
                }
            )
        except TickerNotFoundError as e:
            return CallToolResult(
                isError=True,
                content=[
                    TextContent(
                        type="text",
                        text=f"No data found for {symbol}. Please check the symbol.",
                    )
                ],
            )
        except Exception as e:
            logger.exception(f"Error in get_history for {symbol}")
            return CallToolResult(
                isError=True,
                content=[TextContent(type="text", text=f"Error: {str(e)}")],
            )
