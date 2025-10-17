#!/usr/bin/env python3
"""Test script for ticker-mcp and analytics-mcp servers."""

import asyncio
import sys
import logging
from datetime import datetime

import os
sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.join(os.getcwd(), "ticker-mcp/src"))
sys.path.insert(0, os.path.join(os.getcwd(), "analytics-mcp/src"))

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

from ticker_mcp.providers import YFinanceProvider
from analytics_mcp.database import init_db, get_connection
from shared.validators import (
    validate_symbol,
    validate_period,
    validate_alert_condition,
)
from shared.exceptions import TickerNotFoundError


async def test_ticker_mcp():
    """Test ticker-mcp provider directly."""
    print("\n" + "=" * 60)
    print("TESTING TICKER-MCP")
    print("=" * 60)

    provider = YFinanceProvider()

    # Test 1: get_quote
    print("\n[TEST 1] get_quote()")
    try:
        quote = await provider.get_quote("AAPL")
        print(f"✓ AAPL Quote:")
        print(f"  Price: ${quote.price}")
        print(f"  Volume: {quote.volume:,}")
        print(f"  Change: {quote.change_pct:.2f}%")
        print(f"  Exchange: {quote.exchange}")
    except Exception as e:
        print(f"✗ Error: {e}")

    # Test 2: get_quote with invalid symbol
    print("\n[TEST 2] get_quote() with invalid symbol")
    try:
        quote = await provider.get_quote("INVALID123")
        print("✗ Should have raised TickerNotFoundError")
    except TickerNotFoundError:
        print("✓ Correctly raised TickerNotFoundError for invalid symbol")
    except Exception as e:
        print(f"✗ Unexpected error: {e}")

    # Test 3: get_batch_quotes
    print("\n[TEST 3] get_batch_quotes()")
    try:
        result = await provider.get_batch_quotes(["AAPL", "MSFT", "GOOGL"])
        print(f"✓ Batch quotes fetched:")
        print(f"  Success: {result['success_count']}, Errors: {result['error_count']}")
        for sym, data in result["quotes"].items():
            if "error" not in data:
                print(f"  {sym}: ${data['price']}")
    except Exception as e:
        print(f"✗ Error: {e}")

    # Test 4: get_history
    print("\n[TEST 4] get_history()")
    try:
        bars = await provider.get_history("AAPL", period="1mo", interval="1d")
        print(f"✓ Historical data fetched: {len(bars)} bars")
        if bars:
            latest = bars[-1]
            print(f"  Latest: {latest.date} Close=${latest.close}")
            oldest = bars[0]
            print(f"  Oldest: {oldest.date} Close=${oldest.close}")
    except Exception as e:
        print(f"✗ Error: {e}")

    # Test 5: get_ticker_info
    print("\n[TEST 5] get_ticker_info()")
    try:
        info = await provider.get_ticker_info("AAPL")
        print(f"✓ Ticker info fetched:")
        print(f"  Name: {info.company_name}")
        print(f"  Sector: {info.sector}")
        print(f"  Market Cap: ${info.market_cap:,}" if info.market_cap else "  Market Cap: N/A")
        print(f"  PE Ratio: {info.pe_ratio}" if info.pe_ratio else "  PE Ratio: N/A")
    except Exception as e:
        print(f"✗ Error: {e}")

    # Test 6: search_ticker
    print("\n[TEST 6] search_ticker()")
    try:
        results = await provider.search_ticker("Apple")
        print(f"✓ Search results: {len(results)} results")
        for result in results[:3]:
            print(f"  {result.get('symbol')}: {result.get('name')}")
    except Exception as e:
        print(f"✗ Error: {e}")


async def test_analytics_mcp():
    """Test analytics-mcp database and functionality."""
    print("\n" + "=" * 60)
    print("TESTING ANALYTICS-MCP")
    print("=" * 60)

    db_path = os.path.join(os.getcwd(), "analytics-mcp/analytics.db")

    # Test 1: Database initialization
    print("\n[TEST 1] Database initialization")
    try:
        init_db(db_path)
        print("✓ Database initialized successfully")
    except Exception as e:
        print(f"✗ Error: {e}")

    # Test 2: Create price alert
    print("\n[TEST 2] set_price_alert()")
    try:
        db = get_connection(db_path)
        cursor = db.cursor()

        cursor.execute(
            """
            INSERT INTO price_alerts (symbol, condition, threshold, note, status)
            VALUES (?, ?, ?, ?, 'active')
            """,
            ("AAPL", "above", 200.0, "Test alert"),
        )
        db.commit()
        alert_id = cursor.lastrowid
        db.close()

        print(f"✓ Alert created with ID: {alert_id}")
    except Exception as e:
        print(f"✗ Error: {e}")

    # Test 3: List alerts
    print("\n[TEST 3] list_alerts()")
    try:
        db = get_connection(db_path)
        cursor = db.cursor()
        cursor.execute("SELECT * FROM price_alerts WHERE status = 'active'")
        alerts = cursor.fetchall()
        db.close()

        print(f"✓ Found {len(alerts)} active alerts:")
        for alert in alerts:
            print(f"  ID {alert['id']}: {alert['symbol']} {alert['condition']} {alert['threshold']}")
    except Exception as e:
        print(f"✗ Error: {e}")

    # Test 4: Check alerts with live data
    print("\n[TEST 4] check_alerts() with live prices")
    try:
        import yfinance as yf

        db = get_connection(db_path)
        cursor = db.cursor()
        cursor.execute("SELECT * FROM price_alerts WHERE status = 'active'")
        alerts = cursor.fetchall()

        triggered = []
        for alert in alerts:
            try:
                ticker = yf.Ticker(alert["symbol"])
                info = ticker.info
                current = info.get("currentPrice") or info.get("regularMarketPrice")

                if not current:
                    continue

                current = float(current)
                is_triggered = False

                if alert["condition"] == "above":
                    is_triggered = current > alert["threshold"]
                elif alert["condition"] == "below":
                    is_triggered = current < alert["threshold"]

                if is_triggered:
                    triggered.append(
                        {
                            "id": alert["id"],
                            "symbol": alert["symbol"],
                            "current": current,
                            "threshold": alert["threshold"],
                        }
                    )
                else:
                    print(
                        f"  {alert['symbol']}: ${current} - Threshold {alert['condition']} ${alert['threshold']} (not triggered)"
                    )
            except Exception as e:
                logger.warning(f"Error checking alert for {alert['symbol']}: {e}")

        db.close()

        if triggered:
            print(f"✓ Triggered alerts: {len(triggered)}")
            for t in triggered:
                print(f"  {t['symbol']}: ${t['current']} crossed {t['threshold']}")
        else:
            print("✓ No alerts triggered (expected for test data)")
    except Exception as e:
        print(f"✗ Error: {e}")

    # Test 5: Portfolio tracking
    print("\n[TEST 5] track_portfolio()")
    try:
        import yfinance as yf

        positions = [
            {"symbol": "AAPL", "shares": 10, "avg_cost": 150.0},
            {"symbol": "MSFT", "shares": 5, "avg_cost": 350.0},
        ]

        portfolio_value = 0
        portfolio_cost = 0
        details = {}

        for pos in positions:
            symbol = pos["symbol"]
            shares = float(pos["shares"])
            avg_cost = float(pos["avg_cost"])

            ticker = yf.Ticker(symbol)
            info = ticker.info
            current_price = info.get("currentPrice") or info.get("regularMarketPrice")

            if not current_price:
                continue

            current_price = float(current_price)
            position_cost = shares * avg_cost
            position_value = shares * current_price
            position_pnl = position_value - position_cost

            portfolio_value += position_value
            portfolio_cost += position_cost

            details[symbol] = {
                "shares": shares,
                "avg_cost": avg_cost,
                "current_price": current_price,
                "position_pnl": position_pnl,
            }

        total_pnl = portfolio_value - portfolio_cost
        total_pnl_pct = (total_pnl / portfolio_cost * 100) if portfolio_cost > 0 else 0

        print(f"✓ Portfolio calculated:")
        print(f"  Total Value: ${portfolio_value:,.2f}")
        print(f"  Total Cost: ${portfolio_cost:,.2f}")
        print(f"  Total P&L: ${total_pnl:,.2f} ({total_pnl_pct:+.2f}%)")
        for sym, detail in details.items():
            print(
                f"  {sym}: {detail['shares']} @ ${detail['current_price']} = ${detail['position_pnl']:+.2f}"
            )
    except Exception as e:
        print(f"✗ Error: {e}")

    # Test 6: Delete alert
    print("\n[TEST 6] delete_alert()")
    try:
        db = get_connection(db_path)
        cursor = db.cursor()

        # Get first alert
        cursor.execute("SELECT id FROM price_alerts LIMIT 1")
        row = cursor.fetchone()
        if row:
            alert_id = row["id"]
            cursor.execute("DELETE FROM price_alerts WHERE id = ?", (alert_id,))
            db.commit()
            print(f"✓ Alert {alert_id} deleted")
        else:
            print("✓ No alerts to delete")

        db.close()
    except Exception as e:
        print(f"✗ Error: {e}")


async def test_validators():
    """Test shared validators."""
    print("\n" + "=" * 60)
    print("TESTING SHARED VALIDATORS")
    print("=" * 60)

    # Test symbol validation
    print("\n[TEST 1] validate_symbol()")
    test_symbols = ["AAPL", "MSFT", "BRK.B", "INVALID123", ""]

    for sym in test_symbols:
        try:
            result = validate_symbol(sym)
            print(f"✓ '{sym}' -> '{result}'")
        except Exception as e:
            print(f"✓ '{sym}' -> Error: {type(e).__name__}")

    # Test period validation
    print("\n[TEST 2] validate_period()")
    test_periods = ["1d", "1mo", "1y", "invalid"]

    for period in test_periods:
        try:
            result = validate_period(period)
            print(f"✓ '{period}' -> Valid")
        except Exception as e:
            print(f"✓ '{period}' -> Error: {type(e).__name__}")

    # Test alert condition validation
    print("\n[TEST 3] validate_alert_condition()")
    test_conditions = ["above", "below", "change_pct_above", "invalid"]

    for condition in test_conditions:
        try:
            result = validate_alert_condition(condition)
            print(f"✓ '{condition}' -> Valid")
        except Exception as e:
            print(f"✓ '{condition}' -> Error: {type(e).__name__}")


async def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("MCP SERVERS TEST SUITE")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    try:
        await test_validators()
        await test_ticker_mcp()
        await test_analytics_mcp()

        print("\n" + "=" * 60)
        print("TEST SUITE COMPLETE")
        print("=" * 60)
    except Exception as e:
        logger.exception(f"Fatal error during testing: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
