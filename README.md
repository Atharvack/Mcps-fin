# 📈 MCP FinTech Suite

A comprehensive financial analysis toolkit built on the **Model Context Protocol (MCP)**. This project provides two specialized MCP servers that empower AI assistants with real-time market data, technical analysis, and portfolio management capabilities.

## 🚀 Overview

This suite allows LLMs (like Claude, Gemini) to directly interact with financial markets. It consists of two modular servers:

1.  **Ticker MCP (`ticker-mcp`)**: The data feed. connect to real-time stock quotes, historical OHLCV data, and company fundamentals.
2.  **Analytics MCP (`analytics-mcp`)**: The brain. Handles persistent state, price alerts, portfolio tracking, and performance metrics (Alpha, Beta, Sharpe Ratio).

## 🛠️ Tech Stack

-   **Core Framework**: [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) SDK (Python)
-   **Server**: `FastMCP` for rapid server development
-   **Data Provider**: `yfinance` (Yahoo Finance API)
-   **Analysis**: `pandas`, `numpy` for vectorised calculations
-   **Database**: `SQLite` with `Peewee` ORM for persistent alerts and portfolio snapshots
-   **Language**: Python 3.10+

## ✨ Features

### Ticker MCP
-   **Live Quotes**: Real-time price, volume, and change %.
-   **Historical Data**: Fetch OHLCV bars for any timeframe (1d to 5y).
-   **Smart Search**: fuzzy search for tickers by company name.
-   **Fundamentals**: Market cap, PE ratio, sector, and industry data.

### Analytics MCP
-   **Price Alerts**: Set persistent alerts (e.g., "Alert me if AAPL goes above $250") that are checked against live data.
-   **Portfolio Tracking**: Track P&L, cost basis, and daily changes for custom portfolios.
-   **Stock Comparison**: Compare multiple assets side-by-side (volatility, returns).
-   **Performance Metrics**: Calculate Beta, Correlation, and Sharpe Ratio against benchmarks like SPY.

## 📦 Installation & Usage

1.  **Clone the repository**:
    ```bash
    git clone <repository-url>
    cd Mcps
    ```

2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run the Servers**:
    You can run servers individually or use an MCP client (like Claude Desktop) to orchestrate them.

    **Example `claude_desktop_config.json`**:
    ```json
    {
      "mcpServers": {
        "ticker": {
          "command": "Your command either uv or Venv",
          "args": ["run", "--project", "ticker-mcp", "ticker-mcp"]
        },
        "analytics": {
          "command": "Your command either uv or Venv",
          "args": ["run", "--project", "analytics-mcp", "analytics-mcp"]
        }
      }
    }
    ```

## 🏗️ Architecture

```mermaid
graph LR
    User[AI Assistant] -- MCP Protocol --> Ticker[Ticker MCP]
    User -- MCP Protocol --> Analytics[Analytics MCP]
    
    Ticker -- Fetch --> YF[YFinance API]
    Analytics -- Read/Write --> DB[(SQLite DB)]
    Analytics -- Calc --> Pandas[Pandas Engine]
```

## 📜 License

MIT License. See [LICENSE](LICENSE) for details.
