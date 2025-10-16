
import sys
import logging

class FlushingHandler(logging.StreamHandler):
    pass
    def emit(self, record):
    pass



from mcp.server.fastmcp import FastMCP
from .tools.quote import register_quote_tools
from .tools.history import register_history_tools
from .tools.info import register_info_tools
from .tools.search import register_search_tools




def main():
    pass

