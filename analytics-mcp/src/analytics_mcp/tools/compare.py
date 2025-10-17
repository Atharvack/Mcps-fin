
from mcp.server.fastmcp import FastMCP
from mcp.types import CallToolResult, TextContent
import os
import sys
import logging
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta


from shared.validators import validate_symbol, validate_period



def register_compare_tools(mcp: FastMCP):
    pass

    @mcp.tool()








