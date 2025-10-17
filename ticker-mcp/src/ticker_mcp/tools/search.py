"""Search tools for ticker-mcp."""

from mcp.server.fastmcp import FastMCP
from mcp.types import CallToolResult, TextContent
import os
import sys
import logging

# Add project root to sys.path dynamically
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))

from ..providers import YFinanceProvider

logger = logging.getLogger(__name__)
logger.propagate = True
provider = YFinanceProvider()


def register_search_tools(mcp: FastMCP):
    """Register search-related tools."""

    @mcp.tool()
    async def search_ticker(query: str) -> str:
        """
        Search for stock ticker symbols by company name or partial symbol.

        Args:
            query: Company name or partial ticker (e.g. 'Apple', 'AAPL', 'Microsoft')

        Returns:
            JSON string with matching tickers and company names
        """
        logger.info(f"[ticker-mcp] Accessing search_ticker tool: query={query}")
        try:
            if not query or len(query) < 1:
                raise ValueError("Search query must be at least 1 character")

            results = await provider.search_ticker(query)
            return str({"query": query, "results": results})
        except Exception as e:
            logger.exception(f"Error in search_ticker")
            return CallToolResult(
                isError=True,
                content=[TextContent(type="text", text=f"Error: {str(e)}")],
            )
