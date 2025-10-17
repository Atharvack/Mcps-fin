"""Performance analysis tools for analytics-mcp."""

from mcp.server.fastmcp import FastMCP
from mcp.types import CallToolResult, TextContent
import os
import sys
import logging
import yfinance as yf
import numpy as np
from datetime import datetime

# Add project root to sys.path dynamically
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))

from shared.validators import validate_symbol, validate_period

logger = logging.getLogger(__name__)
logger.propagate = True


def register_performance_tools(mcp: FastMCP):
    """Register performance analysis tools."""

    @mcp.tool()
    async def get_performance(
        symbol: str, benchmark: str = "SPY", period: str = "1y"
    ) -> str:
        """
        Analyze stock performance vs a benchmark.

        Args:
            symbol: Stock to analyze
            benchmark: Benchmark ticker (default 'SPY' = S&P 500 ETF)
            period: Analysis period ('1mo','3mo','6mo','1y','2y','5y')

        Returns:
            Alpha, beta, correlation, outperformance statistics
        """
        logger.info(f"[analytics-mcp] Accessing get_performance tool: symbol={symbol}, benchmark={benchmark}, period={period}")
        try:
            symbol = validate_symbol(symbol)
            benchmark = validate_symbol(benchmark)
            validate_period(period)

            # Fetch data
            ticker = yf.Ticker(symbol)
            bench = yf.Ticker(benchmark)

            hist = ticker.history(period=period)
            bench_hist = bench.history(period=period)

            if hist.empty or bench_hist.empty:
                raise ValueError(f"No data for {symbol} or {benchmark}")

            # Calculate returns
            returns = hist["Close"].pct_change().dropna()
            bench_returns = bench_hist["Close"].pct_change().dropna()

            # Align series
            common_dates = returns.index.intersection(bench_returns.index)
            returns = returns[common_dates]
            bench_returns = bench_returns[common_dates]

            # Calculate metrics
            total_return = (hist["Close"].iloc[-1] - hist["Close"].iloc[0]) / hist["Close"].iloc[0] * 100
            bench_total_return = (
                (bench_hist["Close"].iloc[-1] - bench_hist["Close"].iloc[0]) / bench_hist["Close"].iloc[0] * 100
            )

            # Beta
            covariance = np.cov(returns, bench_returns)[0][1]
            bench_variance = np.var(bench_returns)
            beta = covariance / bench_variance if bench_variance != 0 else 0

            # Correlation
            correlation = returns.corr(bench_returns)

            return str(
                {
                    "symbol": symbol,
                    "benchmark": benchmark,
                    "period": period,
                    "total_return_pct": round(total_return, 2),
                    "benchmark_return_pct": round(bench_total_return, 2),
                    "outperformance_pct": round(total_return - bench_total_return, 2),
                    "beta": round(beta, 4),
                    "correlation": round(correlation, 4),
                    "volatility_annualized": round(returns.std() * np.sqrt(252), 4),
                    "sharpe_ratio": round((returns.mean() * 252) / (returns.std() * np.sqrt(252)), 4),
                }
            )
        except Exception as e:
            logger.exception(f"Error in get_performance for {symbol}")
            return CallToolResult(
                isError=True,
                content=[TextContent(type="text", text=f"Error: {str(e)}")],
            )

    @mcp.tool()
    async def get_analytics_summary(symbol: str) -> str:
        """
        Get a full analytics summary for a symbol including
        stored historical snapshots, triggered alerts, and performance metrics.

        Args:
            symbol: Stock ticker symbol

        Returns:
            Aggregated analytics data from the local database
        """
        logger.info(f"[analytics-mcp] Accessing get_analytics_summary tool: symbol={symbol}")
        try:
            symbol = validate_symbol(symbol)

            from ..database import get_connection

            db_path = os.path.join(os.getcwd(), "analytics.db")
            db = get_connection(db_path)
            cursor = db.cursor()

            # Fetch alerts
            cursor.execute(
                "SELECT * FROM price_alerts WHERE symbol = ? ORDER BY created_at DESC",
                (symbol,),
            )
            alerts = [dict(row) for row in cursor.fetchall()]

            # Fetch price snapshots
            cursor.execute(
                "SELECT * FROM price_snapshots WHERE symbol = ? ORDER BY date DESC LIMIT 30",
                (symbol,),
            )
            snapshots = [dict(row) for row in cursor.fetchall()]

            db.close()

            # Fetch current performance
            ticker = yf.Ticker(symbol)
            info = ticker.info
            current_price = info.get("currentPrice") or info.get("regularMarketPrice")

            return str(
                {
                    "symbol": symbol,
                    "current_price": float(current_price) if current_price else None,
                    "alerts_count": len(alerts),
                    "alerts": alerts[:5],  # Last 5 alerts
                    "price_snapshots_count": len(snapshots),
                    "recent_snapshots": snapshots,
                    "timestamp": datetime.utcnow().isoformat(),
                }
            )
        except Exception as e:
            logger.exception(f"Error in get_analytics_summary for {symbol}")
            return CallToolResult(
                isError=True,
                content=[TextContent(type="text", text=f"Error: {str(e)}")],
            )
