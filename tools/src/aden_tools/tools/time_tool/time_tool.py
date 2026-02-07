"""Time utility tool - get and manipulate datetime information."""

from fastmcp import FastMCP

from .time_utils import (
    get_current_time,
    time_difference,
    format_datetime,
    parse_datetime,
    add_time,
    list_timezones,
)


def register_tools(mcp: FastMCP):
    """Register time utility tools with MCP server."""
    
    @mcp.tool()
    def get_current_time_tool(timezone: str = "UTC") -> dict:
        """Get the current date and time in the specified timezone.
        
        Useful for long-running sessions where the initial datetime context becomes stale,
        or when you need precise time information for scheduling and time-sensitive operations.
        
        Args:
            timezone: IANA timezone name (e.g., 'UTC', 'America/New_York', 'Europe/London')
        
        Returns:
            Dictionary with datetime, date, time, timezone, day_of_week, and unix_timestamp
        """
        return get_current_time(timezone)

    @mcp.tool()
    def time_difference_tool(
        datetime1: str,
        datetime2: str,
        timezone: str = "UTC"
    ) -> dict:
        """Calculate the duration between two datetimes.
        
        Useful for measuring elapsed time, calculating deadlines, or determining
        time intervals between events.
        
        Args:
            datetime1: First datetime in ISO format (e.g., "2024-01-15T10:30:00")
            datetime2: Second datetime in ISO format
            timezone: Timezone for parsing if not included in datetime strings
        
        Returns:
            Dictionary with total_seconds, breakdown (days/hours/minutes/seconds), 
            and human_readable duration
        
        Examples:
            time_difference_tool("2024-01-15T10:00:00", "2024-01-15T12:30:00")
            → {"total_seconds": 9000, "breakdown": {"hours": 2, "minutes": 30, ...}}
        """
        return time_difference(datetime1, datetime2, timezone)

    @mcp.tool()
    def format_datetime_tool(
        datetime_str: str,
        style: str = "long",
        timezone: str = "UTC",
        target_timezone: str | None = None
    ) -> dict:
        """Format a datetime in various styles.
        
        Useful for displaying dates and times in user-friendly formats,
        or converting between timezones.
        
        Args:
            datetime_str: Datetime in ISO format (e.g., "2024-01-15T10:30:00")
            style: Format style - "iso", "short", "long", "date", "time", "relative"
            timezone: Timezone for parsing the input datetime
            target_timezone: Optional timezone to convert to before formatting
        
        Returns:
            Dictionary with formatted datetime string
        
        Examples:
            format_datetime_tool("2024-01-15T10:30:00", style="long")
            → {"formatted": "Monday, January 15, 2024 at 10:30 AM"}
            
            format_datetime_tool("2024-01-15T10:30:00", style="relative")
            → {"formatted": "3 days ago"}
        """
        return format_datetime(datetime_str, style, timezone, target_timezone)

    @mcp.tool()
    def parse_datetime_tool(
        expression: str,
        timezone: str = "UTC",
        reference_time: str | None = None
    ) -> dict:
        """Parse a datetime string or relative expression.
        
        Useful for converting human-friendly time expressions to precise datetimes,
        or for calculating future/past times relative to now.
        
        Args:
            expression: ISO datetime string or relative expression:
                       - ISO: "2024-01-15T10:30:00"
                       - Keywords: "now", "today", "yesterday", "tomorrow"
                       - Relative: "+2 hours", "-30 minutes", "+1 day", "-1 week"
            timezone: Timezone for the result
            reference_time: Optional reference datetime for relative expressions
        
        Returns:
            Dictionary with parsed datetime, date, time, timezone, etc.
        
        Examples:
            parse_datetime_tool("tomorrow")
            → {"datetime": "2024-01-16T00:00:00+00:00", ...}
            
            parse_datetime_tool("+2 hours")
            → {"datetime": "2024-01-15T12:30:00+00:00", ...}
        """
        return parse_datetime(expression, timezone, reference_time)

    @mcp.tool()
    def add_time_tool(
        datetime_str: str,
        days: int = 0,
        hours: int = 0,
        minutes: int = 0,
        seconds: int = 0,
        timezone: str = "UTC"
    ) -> dict:
        """Add or subtract duration from a datetime.
        
        Useful for calculating future deadlines, scheduling, or date arithmetic.
        Use negative values to subtract time.
        
        Args:
            datetime_str: Base datetime in ISO format
            days: Number of days to add (negative to subtract)
            hours: Number of hours to add (negative to subtract)
            minutes: Number of minutes to add (negative to subtract)
            seconds: Number of seconds to add (negative to subtract)
            timezone: Timezone for parsing the datetime
        
        Returns:
            Dictionary with original and resulting datetime
        
        Examples:
            add_time_tool("2024-01-15T10:00:00", days=7)
            → {"result": "2024-01-22T10:00:00+00:00", ...}
            
            add_time_tool("2024-01-15T10:00:00", hours=-2, minutes=30)
            → {"result": "2024-01-15T08:30:00+00:00", ...}
        """
        return add_time(datetime_str, days, hours, minutes, seconds, timezone)

    @mcp.tool()
    def list_timezones_tool(
        search: str | None = None,
        region: str | None = None,
        limit: int = 50
    ) -> dict:
        """List available IANA timezone names.
        
        Useful for discovering valid timezone identifiers or helping users
        find their timezone.
        
        Args:
            search: Optional search term to filter timezones (case-insensitive)
            region: Optional region filter (e.g., "America", "Europe", "Asia")
            limit: Maximum number of results to return (default: 50)
        
        Returns:
            Dictionary with matching timezone names
        
        Examples:
            list_timezones_tool(region="Europe")
            → {"timezones": ["Europe/Amsterdam", "Europe/Berlin", ...]}
            
            list_timezones_tool(search="york")
            → {"timezones": ["America/New_York"]}
        """
        return list_timezones(search, region, limit)


__all__ = ["register_tools"]
