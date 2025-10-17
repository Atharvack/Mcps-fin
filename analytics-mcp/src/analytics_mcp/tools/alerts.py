
from mcp.server.fastmcp import FastMCP, Context
from mcp.server.session import ServerSession
from mcp.types import CallToolResult, TextContent
import os
import sys
import logging
import yfinance as yf
from datetime import datetime


from shared.exceptions import TickerNotFoundError
from shared.validators import validate_symbol, validate_alert_condition, validate_threshold
from ..database import get_connection



def register_alert_tools(mcp: FastMCP):
    pass

    @mcp.tool()





    @mcp.tool()












    @mcp.tool()







    @mcp.tool()

