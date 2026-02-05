"""Time utility functions."""

from datetime import datetime
from zoneinfo import ZoneInfo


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


__all__ = ["get_current_time"]
