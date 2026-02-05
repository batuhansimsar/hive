"""Time utility tool - get current datetime information."""

from fastmcp import FastMCP

from .time_utils import get_current_time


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


__all__ = ["register_tools"]
