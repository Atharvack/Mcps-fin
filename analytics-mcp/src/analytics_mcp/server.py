"""Analytics MCP Server - Stock analytics, alerts, and performance tracking."""

import sys
import logging
from contextlib import asynccontextmanager
from collections.abc import AsyncIterator
from dataclasses import dataclass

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
from .database import init_db
from .tools.alerts import register_alert_tools
from .tools.compare import register_compare_tools
from .tools.portfolio import register_portfolio_tools
from .tools.performance import register_performance_tools

import os

# ... imports ...

# Determine DB path relative to the current working directory or package
# Default to creating the DB in the current directory if not specified
DB_PATH = os.path.join(os.getcwd(), "analytics.db")


@dataclass
class ServerContext:
    db_path: str


@asynccontextmanager
async def lifespan(server: FastMCP) -> AsyncIterator[ServerContext]:
    """Initialize and teardown server resources."""
    logger.info(f"Initializing analytics DB at {DB_PATH}")
    init_db(DB_PATH)
    try:
        yield ServerContext(db_path=DB_PATH)
    finally:
        logger.info("Analytics server shutting down")


mcp = FastMCP(
    "analytics-mcp",
    lifespan=lifespan,
    instructions=(
        "This server provides stock analytics: compare multiple stocks, "
        "set price alerts, track portfolio performance, and analyze performance vs benchmarks. "
        "Use check_alerts to see if any price thresholds have been crossed."
    ),
)

register_alert_tools(mcp)
register_compare_tools(mcp)
register_portfolio_tools(mcp)
register_performance_tools(mcp)


def main():
    """Run the analytics MCP server."""
    logger.info("Starting analytics-mcp server")
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
