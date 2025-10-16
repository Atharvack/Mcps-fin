

class TickerNotFoundError(Exception):
    pass


class RateLimitError(Exception):
    pass


class DataProviderError(Exception):
    pass


class InvalidSymbolError(Exception):
    pass


class InvalidPeriodError(Exception):
    pass


class MarketClosedError(Exception):
    pass