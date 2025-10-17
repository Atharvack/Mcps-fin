"""Ticker MCP Server - Live stock price data."""

import sys
import logging

# Create handler with explicit flushing
class FlushingHandler(logging.StreamHandler):
    def emit(self, record):
        super().emit(record)
        self.flush()

handler = FlushingHandler(sys.stderr)
handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))

logging.basicConfig(level=logging.INFO, handlers=[handler], force=True)
logger = logging.getLogger(__name__)

from mcp.server.fastmcp import FastMCP
from .tools.quote import register_quote_tools
from .tools.history import register_history_tools
from .tools.info import register_info_tools
from .tools.search import register_search_tools

mcp = FastMCP(
    "ticker-mcp",
    instructions=(
        "This server provides live US stock price, volume, bid/ask, and historical OHLCV data. "
        "Use get_quote for current prices, get_history for historical data, "
        "get_ticker_info for company information."
    ),
)

# Register all tools
register_quote_tools(mcp)
register_history_tools(mcp)
register_info_tools(mcp)
register_search_tools(mcp)


def main():
    """Run the ticker MCP server."""
    logger.info("Starting ticker-mcp server")
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
