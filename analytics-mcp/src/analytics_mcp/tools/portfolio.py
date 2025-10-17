
from mcp.server.fastmcp import FastMCP
from mcp.types import CallToolResult, TextContent
import os
import sys
import logging
import yfinance as yf
from datetime import datetime


from shared.validators import validate_symbol
from ..database import get_connection



def register_portfolio_tools(mcp: FastMCP):
    pass

    @mcp.tool()















