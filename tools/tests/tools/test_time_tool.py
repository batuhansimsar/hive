"""Tests for time_tool - Get and manipulate datetime information."""

from datetime import datetime, timedelta
from unittest.mock import patch
from zoneinfo import ZoneInfo

import pytest
from fastmcp import FastMCP

from aden_tools.tools.time_tool.time_tool import register_tools
from aden_tools.tools.time_tool.time_utils import (
    get_current_time,
    time_difference,
    format_datetime,
    parse_datetime,
    add_time,
    list_timezones,
)


@pytest.fixture
def mcp() -> FastMCP:
    """Create a fresh FastMCP instance for testing."""
    return FastMCP("test-server")


@pytest.fixture
def time_tools(mcp: FastMCP):
    """Register all time tools and return them as a dict."""
    register_tools(mcp)
    return {
        "get_current_time": mcp._tool_manager._tools["get_current_time_tool"].fn,
        "time_difference": mcp._tool_manager._tools["time_difference_tool"].fn,
        "format_datetime": mcp._tool_manager._tools["format_datetime_tool"].fn,
        "parse_datetime": mcp._tool_manager._tools["parse_datetime_tool"].fn,
        "add_time": mcp._tool_manager._tools["add_time_tool"].fn,
        "list_timezones": mcp._tool_manager._tools["list_timezones_tool"].fn,
    }


class TestGetCurrentTime:
    """Tests for get_current_time function."""

    def test_get_current_time_utc(self):
        """Get current time in UTC."""
        result = get_current_time("UTC")
        
        assert "datetime" in result
        assert "date" in result
        assert "time" in result
        assert result["timezone"] == "UTC"
        assert "day_of_week" in result
        assert "unix_timestamp" in result
        assert "error" not in result

    def test_get_current_time_different_timezone(self):
        """Get current time in a different timezone."""
        result = get_current_time("America/New_York")
        
        assert result["timezone"] == "America/New_York"
        assert "error" not in result

    def test_get_current_time_invalid_timezone(self):
        """Invalid timezone should fallback to UTC with error message."""
        result = get_current_time("Invalid/Timezone")
        
        assert result["timezone"] == "UTC"
        assert "error" in result
        assert "Invalid timezone" in result["error"]

    def test_get_current_time_tool(self, time_tools):
        """Test the MCP tool wrapper."""
        result = time_tools["get_current_time"]("Europe/London")
        
        assert result["timezone"] == "Europe/London"
        assert "datetime" in result


class TestTimeDifference:
    """Tests for time_difference function."""

    def test_time_difference_positive(self):
        """Calculate positive time difference."""
        result = time_difference(
            "2024-01-15T10:00:00",
            "2024-01-15T12:30:00",
            "UTC"
        )
        
        assert result["success"] is True
        assert result["total_seconds"] == 9000  # 2.5 hours
        assert result["is_negative"] is False
        assert result["breakdown"]["hours"] == 2
        assert result["breakdown"]["minutes"] == 30

    def test_time_difference_negative(self):
        """Calculate negative time difference."""
        result = time_difference(
            "2024-01-15T12:00:00",
            "2024-01-15T10:00:00",
            "UTC"
        )
        
        assert result["success"] is True
        assert result["total_seconds"] == -7200
        assert result["is_negative"] is True

    def test_time_difference_days(self):
        """Calculate time difference spanning multiple days."""
        result = time_difference(
            "2024-01-15T10:00:00",
            "2024-01-18T10:00:00",
            "UTC"
        )
        
        assert result["success"] is True
        assert result["breakdown"]["days"] == 3
        assert "3 days" in result["human_readable"]

    def test_time_difference_invalid_format(self):
        """Invalid datetime format should return error."""
        result = time_difference("invalid", "2024-01-15T10:00:00", "UTC")
        
        assert "error" in result

    def test_time_difference_tool(self, time_tools):
        """Test the MCP tool wrapper."""
        result = time_tools["time_difference"](
            "2024-01-15T10:00:00",
            "2024-01-15T11:00:00",
            "UTC"
        )
        
        assert result["success"] is True
        assert result["total_seconds"] == 3600


class TestFormatDatetime:
    """Tests for format_datetime function."""

    def test_format_iso(self):
        """Format as ISO."""
        result = format_datetime("2024-01-15T10:30:00", style="iso", timezone="UTC")
        
        assert result["success"] is True
        assert "2024-01-15" in result["formatted"]

    def test_format_short(self):
        """Format as short."""
        result = format_datetime("2024-01-15T10:30:00", style="short", timezone="UTC")
        
        assert result["success"] is True
        assert result["formatted"] == "2024-01-15 10:30"

    def test_format_long(self):
        """Format as long."""
        result = format_datetime("2024-01-15T10:30:00", style="long", timezone="UTC")
        
        assert result["success"] is True
        assert "January" in result["formatted"]
        assert "2024" in result["formatted"]

    def test_format_date_only(self):
        """Format date only."""
        result = format_datetime("2024-01-15T10:30:00", style="date", timezone="UTC")
        
        assert result["success"] is True
        assert result["formatted"] == "2024-01-15"

    def test_format_time_only(self):
        """Format time only."""
        result = format_datetime("2024-01-15T10:30:00", style="time", timezone="UTC")
        
        assert result["success"] is True
        assert result["formatted"] == "10:30:00"

    def test_format_timezone_conversion(self):
        """Format with timezone conversion."""
        result = format_datetime(
            "2024-01-15T10:30:00",
            style="short",
            timezone="UTC",
            target_timezone="America/New_York"
        )
        
        assert result["success"] is True
        assert result["timezone"] == "America/New_York"

    def test_format_invalid_style(self):
        """Invalid style should return error."""
        result = format_datetime("2024-01-15T10:30:00", style="invalid", timezone="UTC")
        
        assert "error" in result

    def test_format_datetime_tool(self, time_tools):
        """Test the MCP tool wrapper."""
        result = time_tools["format_datetime"]("2024-01-15T10:30:00", "short", "UTC", None)
        
        assert result["success"] is True


class TestParseDatetime:
    """Tests for parse_datetime function."""

    def test_parse_iso_format(self):
        """Parse ISO format datetime."""
        result = parse_datetime("2024-01-15T10:30:00", "UTC")
        
        assert result["success"] is True
        assert "2024-01-15" in result["date"]
        assert result["time"] == "10:30:00"

    def test_parse_now(self):
        """Parse 'now' keyword."""
        result = parse_datetime("now", "UTC")
        
        assert result["success"] is True
        assert result["expression"] == "now"

    def test_parse_today(self):
        """Parse 'today' keyword."""
        result = parse_datetime("today", "UTC")
        
        assert result["success"] is True
        assert result["time"] == "00:00:00"

    def test_parse_yesterday(self):
        """Parse 'yesterday' keyword."""
        result = parse_datetime("yesterday", "UTC")
        
        assert result["success"] is True
        today = datetime.now(ZoneInfo("UTC")).date()
        yesterday = today - timedelta(days=1)
        assert result["date"] == str(yesterday)

    def test_parse_tomorrow(self):
        """Parse 'tomorrow' keyword."""
        result = parse_datetime("tomorrow", "UTC")
        
        assert result["success"] is True
        today = datetime.now(ZoneInfo("UTC")).date()
        tomorrow = today + timedelta(days=1)
        assert result["date"] == str(tomorrow)

    def test_parse_relative_positive(self):
        """Parse positive relative expression."""
        ref_time = "2024-01-15T10:00:00"
        result = parse_datetime("+2 hours", "UTC", ref_time)
        
        assert result["success"] is True
        assert result["time"] == "12:00:00"

    def test_parse_relative_negative(self):
        """Parse negative relative expression."""
        ref_time = "2024-01-15T10:00:00"
        result = parse_datetime("-30 minutes", "UTC", ref_time)
        
        assert result["success"] is True
        assert result["time"] == "09:30:00"

    def test_parse_relative_days(self):
        """Parse relative days expression."""
        ref_time = "2024-01-15T10:00:00"
        result = parse_datetime("+7 days", "UTC", ref_time)
        
        assert result["success"] is True
        assert result["date"] == "2024-01-22"

    def test_parse_invalid_expression(self):
        """Invalid expression should return error."""
        result = parse_datetime("invalid expression here", "UTC")
        
        assert "error" in result

    def test_parse_datetime_tool(self, time_tools):
        """Test the MCP tool wrapper."""
        result = time_tools["parse_datetime"]("now", "UTC", None)
        
        assert result["success"] is True


class TestAddTime:
    """Tests for add_time function."""

    def test_add_days(self):
        """Add days to datetime."""
        result = add_time("2024-01-15T10:00:00", days=7, timezone="UTC")
        
        assert result["success"] is True
        assert "2024-01-22" in result["result"]

    def test_add_hours(self):
        """Add hours to datetime."""
        result = add_time("2024-01-15T10:00:00", hours=5, timezone="UTC")
        
        assert result["success"] is True
        assert "15:00:00" in result["result"]

    def test_add_multiple_units(self):
        """Add multiple time units."""
        result = add_time(
            "2024-01-15T10:00:00",
            days=1,
            hours=2,
            minutes=30,
            timezone="UTC"
        )
        
        assert result["success"] is True
        assert result["added"]["days"] == 1
        assert result["added"]["hours"] == 2
        assert result["added"]["minutes"] == 30

    def test_subtract_time(self):
        """Subtract time using negative values."""
        result = add_time("2024-01-15T10:00:00", hours=-2, timezone="UTC")
        
        assert result["success"] is True
        assert "08:00:00" in result["result"]

    def test_add_time_invalid_datetime(self):
        """Invalid datetime should return error."""
        result = add_time("invalid", days=1, timezone="UTC")
        
        assert "error" in result

    def test_add_time_tool(self, time_tools):
        """Test the MCP tool wrapper."""
        result = time_tools["add_time"]("2024-01-15T10:00:00", 1, 0, 0, 0, "UTC")
        
        assert result["success"] is True


class TestListTimezones:
    """Tests for list_timezones function."""

    def test_list_all_timezones(self):
        """List all timezones with default limit."""
        result = list_timezones()
        
        assert result["success"] is True
        assert len(result["timezones"]) <= 50
        assert result["count"] <= 50

    def test_list_timezones_by_region(self):
        """Filter timezones by region."""
        result = list_timezones(region="Europe")
        
        assert result["success"] is True
        assert all(tz.startswith("Europe") for tz in result["timezones"])

    def test_list_timezones_by_search(self):
        """Search timezones by term."""
        result = list_timezones(search="york")
        
        assert result["success"] is True
        assert any("York" in tz for tz in result["timezones"])

    def test_list_timezones_with_limit(self):
        """Limit the number of results."""
        result = list_timezones(limit=5)
        
        assert result["success"] is True
        assert len(result["timezones"]) <= 5

    def test_list_timezones_combined_filters(self):
        """Combine region and search filters."""
        result = list_timezones(region="America", search="los")
        
        assert result["success"] is True
        for tz in result["timezones"]:
            assert tz.startswith("America")
            assert "los" in tz.lower()

    def test_list_timezones_tool(self, time_tools):
        """Test the MCP tool wrapper."""
        result = time_tools["list_timezones"](None, "Asia", 10)
        
        assert result["success"] is True
        assert all(tz.startswith("Asia") for tz in result["timezones"])


class TestToolRegistration:
    """Tests for tool registration."""

    def test_all_tools_registered(self, mcp: FastMCP):
        """Verify all tools are registered."""
        register_tools(mcp)
        
        expected_tools = [
            "get_current_time_tool",
            "time_difference_tool",
            "format_datetime_tool",
            "parse_datetime_tool",
            "add_time_tool",
            "list_timezones_tool",
        ]
        
        for tool_name in expected_tools:
            assert tool_name in mcp._tool_manager._tools
