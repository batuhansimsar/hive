"""Time utility functions."""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo, available_timezones


def get_current_time(timezone: str = "UTC") -> dict:
    """Get the current date and time in the specified timezone.
    
    Args:
        timezone: IANA timezone name (default: "UTC")
    
    Returns:
        Dictionary containing datetime, date, time, timezone, day of week, and unix timestamp
    """
    try:
        tz = ZoneInfo(timezone)
        now = datetime.now(tz)
        
        return {
            "datetime": now.isoformat(),
            "date": now.strftime("%Y-%m-%d"),
            "time": now.strftime("%H:%M:%S"),
            "timezone": timezone,
            "day_of_week": now.strftime("%A"),
            "unix_timestamp": int(now.timestamp()),
        }
    except Exception as e:
        # Fallback to UTC if timezone is invalid
        now = datetime.now(ZoneInfo("UTC"))
        return {
            "datetime": now.isoformat(),
            "date": now.strftime("%Y-%m-%d"),
            "time": now.strftime("%H:%M:%S"),
            "timezone": "UTC",
            "day_of_week": now.strftime("%A"),
            "unix_timestamp": int(now.timestamp()),
            "error": f"Invalid timezone '{timezone}', fallback to UTC: {str(e)}"
        }


def time_difference(
    datetime1: str,
    datetime2: str,
    timezone: str = "UTC"
) -> dict:
    """Calculate the duration between two datetimes.
    
    Args:
        datetime1: First datetime in ISO format (e.g., "2024-01-15T10:30:00")
        datetime2: Second datetime in ISO format
        timezone: Timezone for parsing if not included in datetime strings
    
    Returns:
        Dictionary with total seconds, days, hours, minutes, seconds breakdown
    """
    try:
        tz = ZoneInfo(timezone)
        
        # Parse datetimes
        dt1 = _parse_iso_datetime(datetime1, tz)
        dt2 = _parse_iso_datetime(datetime2, tz)
        
        # Calculate difference
        diff = dt2 - dt1
        total_seconds = int(diff.total_seconds())
        is_negative = total_seconds < 0
        abs_seconds = abs(total_seconds)
        
        days = abs_seconds // 86400
        remaining = abs_seconds % 86400
        hours = remaining // 3600
        remaining = remaining % 3600
        minutes = remaining // 60
        seconds = remaining % 60
        
        return {
            "success": True,
            "datetime1": dt1.isoformat(),
            "datetime2": dt2.isoformat(),
            "total_seconds": total_seconds,
            "is_negative": is_negative,
            "breakdown": {
                "days": days,
                "hours": hours,
                "minutes": minutes,
                "seconds": seconds,
            },
            "human_readable": _format_duration(abs_seconds, is_negative),
        }
    except ValueError as e:
        return {"error": f"Invalid datetime format: {str(e)}"}
    except Exception as e:
        return {"error": f"Failed to calculate time difference: {str(e)}"}


def format_datetime(
    datetime_str: str,
    style: str = "long",
    timezone: str = "UTC",
    target_timezone: str | None = None
) -> dict:
    """Format a datetime in various styles.
    
    Args:
        datetime_str: Datetime in ISO format
        style: Format style - "iso", "short", "long", "date", "time", "relative"
        timezone: Timezone for parsing the input datetime
        target_timezone: Optional timezone to convert to before formatting
    
    Returns:
        Dictionary with formatted datetime
    """
    try:
        tz = ZoneInfo(timezone)
        dt = _parse_iso_datetime(datetime_str, tz)
        
        # Convert to target timezone if specified
        if target_timezone:
            target_tz = ZoneInfo(target_timezone)
            dt = dt.astimezone(target_tz)
        
        formatted = _format_by_style(dt, style)
        
        return {
            "success": True,
            "original": datetime_str,
            "formatted": formatted,
            "style": style,
            "timezone": target_timezone or timezone,
        }
    except ValueError as e:
        return {"error": f"Invalid datetime or style: {str(e)}"}
    except Exception as e:
        return {"error": f"Failed to format datetime: {str(e)}"}


def parse_datetime(
    expression: str,
    timezone: str = "UTC",
    reference_time: str | None = None
) -> dict:
    """Parse a datetime string or relative expression.
    
    Args:
        expression: ISO datetime string or relative expression 
                   (e.g., "2024-01-15T10:30:00", "now", "today", "yesterday",
                    "tomorrow", "+2 hours", "-30 minutes", "+1 day")
        timezone: Timezone for the result
        reference_time: Optional reference datetime for relative expressions (ISO format)
    
    Returns:
        Dictionary with parsed datetime information
    """
    try:
        tz = ZoneInfo(timezone)
        
        # Determine reference time
        if reference_time:
            ref = _parse_iso_datetime(reference_time, tz)
        else:
            ref = datetime.now(tz)
        
        # Parse the expression
        dt = _parse_expression(expression, ref, tz)
        
        return {
            "success": True,
            "expression": expression,
            "datetime": dt.isoformat(),
            "date": dt.strftime("%Y-%m-%d"),
            "time": dt.strftime("%H:%M:%S"),
            "timezone": timezone,
            "day_of_week": dt.strftime("%A"),
            "unix_timestamp": int(dt.timestamp()),
        }
    except ValueError as e:
        return {"error": f"Invalid expression: {str(e)}"}
    except Exception as e:
        return {"error": f"Failed to parse datetime: {str(e)}"}


def add_time(
    datetime_str: str,
    days: int = 0,
    hours: int = 0,
    minutes: int = 0,
    seconds: int = 0,
    timezone: str = "UTC"
) -> dict:
    """Add or subtract duration from a datetime.
    
    Args:
        datetime_str: Base datetime in ISO format
        days: Number of days to add (negative to subtract)
        hours: Number of hours to add (negative to subtract)
        minutes: Number of minutes to add (negative to subtract)
        seconds: Number of seconds to add (negative to subtract)
        timezone: Timezone for parsing the datetime
    
    Returns:
        Dictionary with the resulting datetime
    """
    try:
        tz = ZoneInfo(timezone)
        dt = _parse_iso_datetime(datetime_str, tz)
        
        delta = timedelta(days=days, hours=hours, minutes=minutes, seconds=seconds)
        result = dt + delta
        
        return {
            "success": True,
            "original": dt.isoformat(),
            "result": result.isoformat(),
            "added": {
                "days": days,
                "hours": hours,
                "minutes": minutes,
                "seconds": seconds,
            },
            "date": result.strftime("%Y-%m-%d"),
            "time": result.strftime("%H:%M:%S"),
            "timezone": timezone,
            "day_of_week": result.strftime("%A"),
        }
    except ValueError as e:
        return {"error": f"Invalid datetime format: {str(e)}"}
    except Exception as e:
        return {"error": f"Failed to add time: {str(e)}"}


def list_timezones(
    search: str | None = None,
    region: str | None = None,
    limit: int = 50
) -> dict:
    """List available IANA timezone names.
    
    Args:
        search: Optional search term to filter timezones (case-insensitive)
        region: Optional region filter (e.g., "America", "Europe", "Asia")
        limit: Maximum number of results to return (default: 50)
    
    Returns:
        Dictionary with matching timezones
    """
    try:
        all_zones = sorted(available_timezones())
        
        # Filter by region
        if region:
            all_zones = [z for z in all_zones if z.startswith(region)]
        
        # Filter by search term
        if search:
            search_lower = search.lower()
            all_zones = [z for z in all_zones if search_lower in z.lower()]
        
        # Apply limit
        total = len(all_zones)
        zones = all_zones[:limit]
        
        return {
            "success": True,
            "timezones": zones,
            "count": len(zones),
            "total_matching": total,
            "search": search,
            "region": region,
        }
    except Exception as e:
        return {"error": f"Failed to list timezones: {str(e)}"}


# --- Private helper functions ---

def _parse_iso_datetime(dt_str: str, default_tz: ZoneInfo) -> datetime:
    """Parse an ISO format datetime string."""
    # Try parsing with timezone info
    try:
        dt = datetime.fromisoformat(dt_str)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=default_tz)
        return dt
    except ValueError:
        pass
    
    # Try common formats
    formats = [
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%Y-%m-%d",
    ]
    for fmt in formats:
        try:
            dt = datetime.strptime(dt_str, fmt)
            return dt.replace(tzinfo=default_tz)
        except ValueError:
            continue
    
    raise ValueError(f"Cannot parse datetime: {dt_str}")


def _parse_expression(expr: str, ref: datetime, tz: ZoneInfo) -> datetime:
    """Parse a datetime expression relative to a reference time."""
    expr = expr.strip().lower()
    
    # Special keywords
    if expr == "now":
        return ref
    elif expr == "today":
        return ref.replace(hour=0, minute=0, second=0, microsecond=0)
    elif expr == "yesterday":
        return (ref - timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    elif expr == "tomorrow":
        return (ref + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    
    # Relative expressions: +2 hours, -30 minutes, +1 day
    if expr.startswith("+") or expr.startswith("-"):
        return _parse_relative_expression(expr, ref)
    
    # Try ISO format
    return _parse_iso_datetime(expr, tz)


def _parse_relative_expression(expr: str, ref: datetime) -> datetime:
    """Parse relative time expressions like '+2 hours' or '-30 minutes'."""
    import re
    
    pattern = r"([+-]?\d+)\s*(second|minute|hour|day|week)s?"
    match = re.match(pattern, expr.strip(), re.IGNORECASE)
    
    if not match:
        raise ValueError(f"Invalid relative expression: {expr}")
    
    amount = int(match.group(1))
    unit = match.group(2).lower()
    
    if unit == "second":
        delta = timedelta(seconds=amount)
    elif unit == "minute":
        delta = timedelta(minutes=amount)
    elif unit == "hour":
        delta = timedelta(hours=amount)
    elif unit == "day":
        delta = timedelta(days=amount)
    elif unit == "week":
        delta = timedelta(weeks=amount)
    else:
        raise ValueError(f"Unknown time unit: {unit}")
    
    return ref + delta


def _format_duration(total_seconds: int, is_negative: bool = False) -> str:
    """Format a duration in seconds to human-readable string."""
    days = total_seconds // 86400
    remaining = total_seconds % 86400
    hours = remaining // 3600
    remaining = remaining % 3600
    minutes = remaining // 60
    seconds = remaining % 60
    
    parts = []
    if days > 0:
        parts.append(f"{days} day{'s' if days != 1 else ''}")
    if hours > 0:
        parts.append(f"{hours} hour{'s' if hours != 1 else ''}")
    if minutes > 0:
        parts.append(f"{minutes} minute{'s' if minutes != 1 else ''}")
    if seconds > 0 or not parts:
        parts.append(f"{seconds} second{'s' if seconds != 1 else ''}")
    
    result = ", ".join(parts)
    if is_negative:
        result = f"-{result}"
    return result


def _format_by_style(dt: datetime, style: str) -> str:
    """Format a datetime according to the specified style."""
    style = style.lower()
    
    if style == "iso":
        return dt.isoformat()
    elif style == "short":
        return dt.strftime("%Y-%m-%d %H:%M")
    elif style == "long":
        return dt.strftime("%A, %B %d, %Y at %I:%M %p")
    elif style == "date":
        return dt.strftime("%Y-%m-%d")
    elif style == "time":
        return dt.strftime("%H:%M:%S")
    elif style == "relative":
        return _format_relative(dt)
    else:
        raise ValueError(f"Unknown style: {style}. Valid styles: iso, short, long, date, time, relative")


def _format_relative(dt: datetime) -> str:
    """Format a datetime as a relative time string."""
    now = datetime.now(dt.tzinfo)
    diff = now - dt
    seconds = int(diff.total_seconds())
    
    if seconds < 0:
        # Future
        seconds = abs(seconds)
        suffix = "from now"
    else:
        suffix = "ago"
    
    if seconds < 60:
        return f"{seconds} seconds {suffix}"
    elif seconds < 3600:
        minutes = seconds // 60
        return f"{minutes} minute{'s' if minutes != 1 else ''} {suffix}"
    elif seconds < 86400:
        hours = seconds // 3600
        return f"{hours} hour{'s' if hours != 1 else ''} {suffix}"
    elif seconds < 604800:
        days = seconds // 86400
        return f"{days} day{'s' if days != 1 else ''} {suffix}"
    else:
        weeks = seconds // 604800
        return f"{weeks} week{'s' if weeks != 1 else ''} {suffix}"


__all__ = [
    "get_current_time",
    "time_difference",
    "format_datetime",
    "parse_datetime",
    "add_time",
    "list_timezones",
]
