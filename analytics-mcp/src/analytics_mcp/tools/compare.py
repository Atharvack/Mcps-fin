"""Stock comparison tools for analytics-mcp."""

from mcp.server.fastmcp import FastMCP
from mcp.types import CallToolResult, TextContent
import os
import sys
import logging
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Add project root to sys.path dynamically
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))

from shared.validators import validate_symbol, validate_period

logger = logging.getLogger(__name__)
logger.propagate = True


def register_compare_tools(mcp: FastMCP):
    """Register stock comparison tools."""

    @mcp.tool()
    async def compare_stocks(
        symbols: list[str],
        period: str = "3mo",
        metrics: list[str] = ["return", "volatility", "volume"],
    ) -> str:
        """
        Compare multiple stocks across performance metrics.

        Args:
            symbols: 2–10 stock symbols to compare
            period: Comparison period ('1mo','3mo','6mo','1y','2y','5y')
            metrics: Metrics to compute — any of: 'return', 'volatility', 'sharpe', 'volume'

        Returns:
            Side-by-side comparison table with rankings
        """
        logger.info(f"[analytics-mcp] Accessing compare_stocks tool: symbols={symbols}, period={period}, metrics={metrics}")
        try:
            if not symbols or len(symbols) < 2:
                raise ValueError("At least 2 symbols required")
            if len(symbols) > 10:
                raise ValueError("Maximum 10 symbols per comparison")

            validate_period(period)
            for sym in symbols:
                validate_symbol(sym)

            # Fetch historical data
            comparison = {"period": period, "symbols": symbols, "comparison": {}}

            for symbol in symbols:
                try:
                    ticker = yf.Ticker(symbol)
                    hist = ticker.history(period=period)

                    if hist.empty:
                        comparison["comparison"][symbol] = {"error": "No data"}
                        continue

                    # Calculate metrics
                    closes = hist["Close"]
                    returns = closes.pct_change().dropna()
                    total_return = (
                        (closes.iloc[-1] - closes.iloc[0]) / closes.iloc[0] * 100
                    )
                    volatility = returns.std() * np.sqrt(252)  # annualized

                    comparison["comparison"][symbol] = {
                        "current_price": float(closes.iloc[-1]),
                        "total_return_pct": round(total_return, 2),
                        "volatility_annualized": round(volatility, 4),
                        "avg_volume": int(hist["Volume"].mean()),
                        "high": float(hist["Close"].max()),
                        "low": float(hist["Close"].min()),
                    }
                except Exception as e:
                    logger.warning(f"Error fetching data for {symbol}: {e}")
                    comparison["comparison"][symbol] = {"error": str(e)}

            return str(comparison)
        except Exception as e:
            logger.exception("Error in compare_stocks")
            return CallToolResult(
                isError=True,
                content=[TextContent(type="text", text=f"Error: {str(e)}")],
            )
