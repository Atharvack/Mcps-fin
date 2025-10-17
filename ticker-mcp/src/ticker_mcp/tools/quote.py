"""Quote tools for ticker-mcp."""

from mcp.server.fastmcp import FastMCP
from mcp.types import CallToolResult, TextContent
import os
import sys
import logging

# Add project root to sys.path dynamically
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))

from shared.exceptions import TickerNotFoundError, DataProviderError
from ..providers import YFinanceProvider

logger = logging.getLogger(__name__)
# Ensure logger propagates to root
logger.propagate = True
provider = YFinanceProvider()


def register_quote_tools(mcp: FastMCP):
    """Register quote-related tools."""

    @mcp.tool()
    async def get_quote(symbol: str) -> str:
        """
        Get the current stock quote for a US equity symbol.
        Returns price, volume, bid, ask, daily range, and change data.

        Args:
            symbol: US stock ticker symbol (e.g. 'AAPL', 'MSFT', 'TSLA')

        Returns:
            JSON string with quote data
        """
        logger.info(f"[ticker-mcp] Accessing get_quote tool: symbol={symbol}")
        print(f"DEBUG: get_quote called with symbol={symbol}", file=sys.stderr, flush=True)
        try:
            quote = await provider.get_quote(symbol)
            return str(quote.to_dict())
        except TickerNotFoundError as e:
            return CallToolResult(
                isError=True,
                content=[
                    TextContent(
                        type="text",
                        text=f"Ticker '{symbol}' not found. Please check the symbol and try again.",
                    )
                ],
            )
        except Exception as e:
            logger.exception(f"Error in get_quote for {symbol}")
            return CallToolResult(
                isError=True,
                content=[TextContent(type="text", text=f"Error: {str(e)}")],
            )

    @mcp.tool()
    async def get_batch_quotes(symbols: list[str]) -> str:
        """
        Get current quotes for multiple stock symbols in one call.
        Maximum 20 symbols per request.

        Args:
            symbols: List of US stock ticker symbols (max 20)

        Returns:
            JSON string with quotes and error information
        """
        logger.info(f"[ticker-mcp] Accessing get_batch_quotes tool: symbols={symbols}")
        try:
            if not symbols:
                raise ValueError("At least one symbol required")
            if len(symbols) > 20:
                raise ValueError("Maximum 20 symbols per request")

            result = await provider.get_batch_quotes(symbols)
            return str(result)
        except Exception as e:
            logger.exception(f"Error in get_batch_quotes")
            return CallToolResult(
                isError=True,
                content=[TextContent(type="text", text=f"Error: {str(e)}")],
            )
