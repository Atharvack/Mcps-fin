"""Input validation utilities."""

import re
from .exceptions import InvalidSymbolError, InvalidPeriodError

VALID_SYMBOL_RE = re.compile(r"^[A-Z]{1,5}([.\-][A-Z]{1,2})?$")

VALID_PERIODS = {"1d", "5d", "1mo", "3mo", "6mo", "1y", "2y", "5y", "10y", "ytd", "max"}
VALID_INTERVALS = {
    "1m",
    "2m",
    "5m",
    "15m",
    "30m",
    "60m",
    "90m",
    "1h",
    "1d",
    "5d",
    "1wk",
    "1mo",
    "3mo",
}

ALERT_CONDITIONS = {"above", "below", "change_pct_above", "change_pct_below"}


def validate_symbol(symbol: str) -> str:
    """
    Validate and normalize a US stock ticker symbol.

    Args:
        symbol: Ticker symbol to validate

    Returns:
        Normalized (uppercase) symbol

    Raises:
        InvalidSymbolError: If symbol format is invalid
    """
    if not symbol:
        raise InvalidSymbolError("Symbol cannot be empty")

    normalized = symbol.strip().upper()

    if not VALID_SYMBOL_RE.match(normalized):
        raise InvalidSymbolError(
            f"Invalid ticker symbol '{normalized}'. "
            f"Expected 1-5 uppercase letters, optionally followed by . or - and 1-2 letters."
        )

    return normalized


def validate_period(period: str) -> str:
    """
    Validate a yfinance period string.

    Args:
        period: Period string (e.g., '1mo', '1y')

    Returns:
        Validated period string

    Raises:
        InvalidPeriodError: If period is invalid
    """
    if period not in VALID_PERIODS:
        raise InvalidPeriodError(
            f"Invalid period '{period}'. Must be one of: {sorted(VALID_PERIODS)}"
        )
    return period


def validate_interval(interval: str) -> str:
    """
    Validate a yfinance interval string.

    Args:
        interval: Interval string (e.g., '1d', '1h')

    Returns:
        Validated interval string

    Raises:
        InvalidPeriodError: If interval is invalid
    """
    if interval not in VALID_INTERVALS:
        raise InvalidPeriodError(
            f"Invalid interval '{interval}'. Must be one of: {sorted(VALID_INTERVALS)}"
        )
    return interval


def validate_alert_condition(condition: str) -> str:
    """
    Validate alert condition.

    Args:
        condition: Condition string

    Returns:
        Validated condition string

    Raises:
        ValueError: If condition is invalid
    """
    if condition not in ALERT_CONDITIONS:
        raise ValueError(
            f"Invalid condition '{condition}'. Must be one of: {sorted(ALERT_CONDITIONS)}"
        )
    return condition


def validate_threshold(threshold: float) -> float:
    """
    Validate alert threshold value.

    Args:
        threshold: Threshold value (price or percentage)

    Returns:
        Validated threshold

    Raises:
        ValueError: If threshold is invalid
    """
    if not isinstance(threshold, (int, float)):
        raise ValueError(f"Threshold must be numeric, got {type(threshold)}")
    if threshold <= 0:
        raise ValueError(f"Threshold must be positive, got {threshold}")
    return float(threshold)
