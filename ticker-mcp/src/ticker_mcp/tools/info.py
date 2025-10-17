"""Info tools for ticker-mcp."""

from mcp.server.fastmcp import FastMCP
from mcp.types import CallToolResult, TextContent
import os
import sys
import logging

# Add project root to sys.path dynamically
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))

from shared.exceptions import TickerNotFoundError
from shared.validators import validate_symbol
from ..providers import YFinanceProvider

logger = logging.getLogger(__name__)
logger.propagate = True
provider = YFinanceProvider()


def register_info_tools(mcp: FastMCP):
    """Register info-related tools."""

    @mcp.tool()
    async def get_ticker_info(symbol: str) -> str:
        """
        Get company fundamentals and metadata for a stock symbol.
        Includes sector, industry, market cap, PE ratio, 52-week range.

        Args:
            symbol: Stock ticker symbol
        """
        logger.info(f"[ticker-mcp] Accessing get_ticker_info tool: symbol={symbol}")
        try:
            validate_symbol(symbol)
            info = await provider.get_ticker_info(symbol)
            return str(info.to_dict())
        except TickerNotFoundError as e:
            return CallToolResult(
                isError=True,
                content=[
                    TextContent(
                        type="text",
                        text=f"Ticker '{symbol}' not found. Please check the symbol.",
                    )
                ],
            )
        except Exception as e:
            logger.exception(f"Error in get_ticker_info for {symbol}")
            return CallToolResult(
                isError=True,
                content=[TextContent(type="text", text=f"Error: {str(e)}")],
            )
