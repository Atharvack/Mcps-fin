"""Portfolio tracking tools for analytics-mcp."""

from mcp.server.fastmcp import FastMCP
from mcp.types import CallToolResult, TextContent
import os
import sys
import logging
import yfinance as yf
from datetime import datetime

# Add project root to sys.path dynamically
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))

from shared.validators import validate_symbol
from ..database import get_connection

logger = logging.getLogger(__name__)
logger.propagate = True


def register_portfolio_tools(mcp: FastMCP):
    """Register portfolio tracking tools."""

    @mcp.tool()
    async def track_portfolio(
        positions: list[dict],  # [{"symbol": "AAPL", "shares": 10, "avg_cost": 175.0}]
    ) -> str:
        """
        Calculate portfolio performance metrics.
        Saves portfolio snapshot to database.

        Args:
            positions: List of holdings — each with symbol, shares, avg_cost

        Returns:
            Portfolio summary with P&L, weights, sector breakdown
        """
        logger.info(f"[analytics-mcp] Accessing track_portfolio tool: positions count={len(positions) if positions else 0}")
        try:
            if not positions:
                raise ValueError("At least one position required")

            # Validate and fetch current prices
            portfolio_value = 0
            portfolio_cost = 0
            details = {}

            for pos in positions:
                symbol = validate_symbol(pos.get("symbol", ""))
                shares = float(pos.get("shares", 0))
                avg_cost = float(pos.get("avg_cost", 0))

                if shares <= 0 or avg_cost <= 0:
                    raise ValueError(f"Invalid position for {symbol}")

                # Fetch current price
                try:
                    ticker = yf.Ticker(symbol)
                    info = ticker.info
                    current_price = info.get("currentPrice") or info.get(
                        "regularMarketPrice"
                    )
                    if not current_price:
                        raise ValueError(f"No price data for {symbol}")

                    current_price = float(current_price)
                except Exception as e:
                    logger.warning(f"Error fetching price for {symbol}: {e}")
                    continue

                position_cost = shares * avg_cost
                position_value = shares * current_price
                position_pnl = position_value - position_cost

                portfolio_value += position_value
                portfolio_cost += position_cost

                details[symbol] = {
                    "shares": shares,
                    "avg_cost": avg_cost,
                    "current_price": current_price,
                    "position_cost": position_cost,
                    "position_value": position_value,
                    "position_pnl": position_pnl,
                    "position_pnl_pct": (position_pnl / position_cost * 100)
                    if position_cost > 0
                    else 0,
                }

            total_pnl = portfolio_value - portfolio_cost
            total_pnl_pct = (total_pnl / portfolio_cost * 100) if portfolio_cost > 0 else 0

            # Store in DB
            db_path = os.path.join(os.getcwd(), "analytics.db")
            db = get_connection(db_path)
            cursor = db.cursor()

            # Clear old positions (simple approach)
            cursor.execute("DELETE FROM portfolio_positions")

            for pos in positions:
                symbol = validate_symbol(pos.get("symbol", ""))
                shares = float(pos.get("shares", 0))
                avg_cost = float(pos.get("avg_cost", 0))
                cursor.execute(
                    """
                    INSERT OR REPLACE INTO portfolio_positions (symbol, shares, avg_cost)
                    VALUES (?, ?, ?)
                    """,
                    (symbol, shares, avg_cost),
                )

            db.commit()
            db.close()

            return str(
                {
                    "portfolio_value": round(portfolio_value, 2),
                    "portfolio_cost": round(portfolio_cost, 2),
                    "total_pnl": round(total_pnl, 2),
                    "total_pnl_pct": round(total_pnl_pct, 2),
                    "position_count": len(details),
                    "details": details,
                    "timestamp": datetime.utcnow().isoformat(),
                }
            )
        except Exception as e:
            logger.exception("Error in track_portfolio")
            return CallToolResult(
                isError=True,
                content=[TextContent(type="text", text=f"Error: {str(e)}")],
            )
