"""Formatting utilities for numbers, dates, and currency."""

from datetime import datetime
from typing import Optional


def format_currency(value: float, decimals: int = 2) -> str:
    """Format a number as currency (e.g., '$182.45')."""
    return f"${value:,.{decimals}f}"


def format_percentage(value: float, decimals: int = 2) -> str:
    """Format a percentage (e.g., '1.23%')."""
    sign = "+" if value > 0 else ""
    return f"{sign}{value:.{decimals}f}%"


def format_number(value: float, decimals: int = 2) -> str:
    """Format a number with thousands separator."""
    return f"{value:,.{decimals}f}"


def format_volume(value: int) -> str:
    """Format volume with K/M/B notation (e.g., '54.8M')."""
    if value >= 1_000_000_000:
        return f"{value / 1_000_000_000:.1f}B"
    elif value >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    elif value >= 1_000:
        return f"{value / 1_000:.1f}K"
    else:
        return str(value)


def format_market_cap(value: int) -> str:
    """Format market cap with K/M/B/T notation."""
    if value >= 1_000_000_000_000:
        return f"${value / 1_000_000_000_000:.2f}T"
    elif value >= 1_000_000_000:
        return f"${value / 1_000_000_000:.2f}B"
    elif value >= 1_000_000:
        return f"${value / 1_000_000:.2f}M"
    else:
        return f"${value:,.0f}"


def format_iso_timestamp(dt: Optional[datetime] = None) -> str:
    """
    Format a datetime to ISO 8601 string.

    Args:
        dt: datetime object; if None, uses current time in UTC

    Returns:
        ISO 8601 formatted string
    """
    if dt is None:
        dt = datetime.utcnow()
    return dt.isoformat() + "Z" if not dt.isoformat().endswith("Z") else dt.isoformat()


def format_date(dt: datetime) -> str:
    """Format a date as YYYY-MM-DD."""
    return dt.strftime("%Y-%m-%d")


def format_time_ago(seconds: int) -> str:
    """Convert seconds to human-readable 'time ago' format."""
    if seconds < 60:
        return f"{seconds}s ago"
    elif seconds < 3600:
        return f"{seconds // 60}m ago"
    elif seconds < 86400:
        return f"{seconds // 3600}h ago"
    else:
        return f"{seconds // 86400}d ago"
