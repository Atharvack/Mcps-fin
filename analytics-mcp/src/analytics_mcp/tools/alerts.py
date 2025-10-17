"""Price alert tools for analytics-mcp."""

from mcp.server.fastmcp import FastMCP, Context
from mcp.server.session import ServerSession
from mcp.types import CallToolResult, TextContent
import os
import sys
import logging
import yfinance as yf
from datetime import datetime

# Add project root to sys.path dynamically
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))

from shared.exceptions import TickerNotFoundError
from shared.validators import validate_symbol, validate_alert_condition, validate_threshold
from ..database import get_connection

logger = logging.getLogger(__name__)
logger.propagate = True


def register_alert_tools(mcp: FastMCP):
    """Register price alert tools."""

    @mcp.tool()
    async def set_price_alert(
        symbol: str, condition: str, threshold: float, note: str = ""
    ) -> str:
        """
        Create a price alert for a stock symbol.

        Args:
            symbol: Stock ticker symbol
            condition: Trigger condition — 'above', 'below', 'change_pct_above', 'change_pct_below'
            threshold: Price level (for 'above'/'below') or percentage (for 'change_pct_*')
            note: Optional note or label for this alert

        Returns:
            Confirmation with alert_id
        """
        logger.info(f"[analytics-mcp] Accessing set_price_alert tool: symbol={symbol}, condition={condition}, threshold={threshold}, note={note}")
        try:
            symbol = validate_symbol(symbol)
            condition = validate_alert_condition(condition)
            threshold = validate_threshold(threshold)

            db_path = os.path.join(os.getcwd(), "analytics.db")
            db = get_connection(db_path)
            cursor = db.cursor()
            cursor.execute(
                """
                INSERT INTO price_alerts (symbol, condition, threshold, note, status)
                VALUES (?, ?, ?, ?, 'active')
                """,
                (symbol, condition, threshold, note),
            )
            db.commit()
            alert_id = cursor.lastrowid
            db.close()

            return str(
                {
                    "alert_id": alert_id,
                    "symbol": symbol,
                    "condition": condition,
                    "threshold": threshold,
                    "status": "active",
                    "created_at": datetime.utcnow().isoformat(),
                }
            )
        except Exception as e:
            logger.exception("Error in set_price_alert")
            return CallToolResult(
                isError=True,
                content=[TextContent(type="text", text=f"Error: {str(e)}")],
            )

    @mcp.tool()
    async def check_alerts(symbol: str = "") -> str:
        """
        Check which price alerts have been triggered.
        Fetches current prices and evaluates all active alert conditions.

        Args:
            symbol: Optional — filter alerts for a specific symbol.
                    Leave empty to check all active alerts.

        Returns:
            List of triggered alerts with current vs threshold values
        """
        logger.info(f"[analytics-mcp] Accessing check_alerts tool: symbol={symbol if symbol else 'all'}")
        try:
            db_path = os.path.join(os.getcwd(), "analytics.db")
            db = get_connection(db_path)
            cursor = db.cursor()

            # Fetch active alerts
            query = "SELECT * FROM price_alerts WHERE status = 'active'"
            params = []
            if symbol:
                symbol = validate_symbol(symbol)
                query += " AND symbol = ?"
                params.append(symbol)

            cursor.execute(query, params)
            alerts = cursor.fetchall()

            # Deduplicate symbols
            symbols_to_check = list({row["symbol"] for row in alerts})

            # Fetch current prices
            prices = {}
            for sym in symbols_to_check:
                try:
                    ticker = yf.Ticker(sym)
                    info = ticker.info
                    current_price = info.get("currentPrice") or info.get("regularMarketPrice")
                    if current_price:
                        prices[sym] = float(current_price)
                except Exception as e:
                    logger.warning(f"Could not fetch price for {sym}: {e}")

            triggered = []
            for alert in alerts:
                current = prices.get(alert["symbol"])
                if not current:
                    continue

                is_triggered = False
                if alert["condition"] == "above":
                    is_triggered = current > alert["threshold"]
                elif alert["condition"] == "below":
                    is_triggered = current < alert["threshold"]

                if is_triggered:
                    cursor.execute(
                        """
                        UPDATE price_alerts
                        SET status='triggered', triggered_at=datetime('now'), triggered_price=?
                        WHERE id=?
                        """,
                        (current, alert["id"]),
                    )
                    triggered.append(
                        {
                            "alert_id": alert["id"],
                            "symbol": alert["symbol"],
                            "condition": alert["condition"],
                            "threshold": alert["threshold"],
                            "current_price": current,
                            "triggered": True,
                        }
                    )

            db.commit()
            db.close()

            return str(
                {
                    "triggered_count": len(triggered),
                    "checked_count": len(alerts),
                    "triggered_alerts": triggered,
                }
            )
        except Exception as e:
            logger.exception("Error in check_alerts")
            return CallToolResult(
                isError=True,
                content=[TextContent(type="text", text=f"Error: {str(e)}")],
            )

    @mcp.tool()
    async def list_alerts(status: str = "active", symbol: str = "") -> str:
        """
        List price alerts from the database.

        Args:
            status: Filter by status — 'active', 'triggered', 'disabled', 'all'
            symbol: Optional symbol filter

        Returns:
            List of alerts with their conditions and status
        """
        logger.info(f"[analytics-mcp] Accessing list_alerts tool: status={status}, symbol={symbol if symbol else 'all'}")
        try:
            db_path = os.path.join(os.getcwd(), "analytics.db")
            db = get_connection(db_path)
            cursor = db.cursor()

            query = "SELECT * FROM price_alerts WHERE 1=1"
            params = []

            if status != "all":
                query += " AND status = ?"
                params.append(status)
            if symbol:
                symbol = validate_symbol(symbol)
                query += " AND symbol = ?"
                params.append(symbol)

            query += " ORDER BY created_at DESC"
            cursor.execute(query, params)
            rows = cursor.fetchall()
            db.close()

            alerts = [dict(row) for row in rows]
            return str({"alerts": alerts, "count": len(alerts)})
        except Exception as e:
            logger.exception("Error in list_alerts")
            return CallToolResult(
                isError=True,
                content=[TextContent(type="text", text=f"Error: {str(e)}")],
            )

    @mcp.tool()
    async def delete_alert(alert_id: int) -> str:
        """
        Delete a price alert by its ID.

        Args:
            alert_id: Numeric alert ID
        """
        logger.info(f"[analytics-mcp] Accessing delete_alert tool: alert_id={alert_id}")
        try:
            db_path = os.path.join(os.getcwd(), "analytics.db")
            db = get_connection(db_path)
            cursor = db.cursor()
            cursor.execute("DELETE FROM price_alerts WHERE id = ?", (alert_id,))
            db.commit()
            db.close()

            return str(
                {
                    "alert_id": alert_id,
                    "deleted": True,
                    "timestamp": datetime.utcnow().isoformat(),
                }
            )
        except Exception as e:
            logger.exception(f"Error in delete_alert for {alert_id}")
            return CallToolResult(
                isError=True,
                content=[TextContent(type="text", text=f"Error: {str(e)}")],
            )
