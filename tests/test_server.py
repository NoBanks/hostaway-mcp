import pytest
import json
import os
from unittest.mock import AsyncMock, patch, MagicMock
from hostaway_mcp.server import list_tools, call_tool
from hostaway_mcp.client import HostawayAPIError


@pytest.fixture
def mock_client():
    """Create a mock HostawayClient."""
    client = AsyncMock()
    return client


@pytest.fixture
def mock_env():
    """Mock environment variables."""
    with patch.dict(os.environ, {
        "HOSTAWAY_CLIENT_ID": "test_client_id",
        "HOSTAWAY_CLIENT_SECRET": "test_client_secret",
        "HOSTAWAY_API_BASE": "https://api.hostaway.com/v1"
    }, clear=True):
        yield


class TestListTools:
    """Tests for list_tools function."""

    @pytest.mark.asyncio
    async def test_list_tools_returns_list(self):
        """list_tools should return a list."""
        result = await list_tools()
        assert isinstance(result, list)

    @pytest.mark.asyncio
    async def test_list_tools_returns_8_tools(self):
        """list_tools should return exactly 8 tools."""
        result = await list_tools()
        assert len(result) == 8

    @pytest.mark.asyncio
    async def test_list_tools_has_expected_names(self):
        """list_tools should return tools with expected names."""
        result = await list_tools()
        tool_names = [tool.name for tool in result]
        expected = [
            "list_listings",
            "get_listing",
            "list_reservations",
            "get_reservation",
            "get_listing_calendar",
            "update_calendar",
            "list_conversations",
            "send_message",
        ]
        for name in expected:
            assert name in tool_names


class TestListListings:
    """Tests for list_listings tool."""

    @pytest.mark.asyncio
    async def test_list_listings_returns_expected_shape(self, mock_env):
        """list_listings should return a list with TextContent containing JSON."""
        mock_response = {
            "status": 200,
            "result": [
                {"id": 1, "listingName": "Beach House"},
                {"id": 2, "listingName": "Mountain Cabin"},
            ]
        }
        with patch("hostaway_mcp.server.HostawayClient") as MockClient:
            mock_client = AsyncMock()
            mock_client.list_listings = AsyncMock(return_value=mock_response)
            MockClient.return_value = mock_client

            result = await call_tool("list_listings", {"limit": 50, "offset": 0})

            assert isinstance(result, list)
            assert len(result) == 1
            assert result[0].type == "text"
            parsed = json.loads(result[0].text)
            assert "result" in parsed
            assert len(parsed["result"]) == 2

    @pytest.mark.asyncio
    async def test_list_listings_with_default_params(self, mock_env):
        """list_listings should work with no params."""
        mock_response = {"status": 200, "result": []}
        with patch("hostaway_mcp.server.HostawayClient") as MockClient:
            mock_client = AsyncMock()
            mock_client.list_listings = AsyncMock(return_value=mock_response)
            MockClient.return_value = mock_client

            result = await call_tool("list_listings", {})

            mock_client.list_listings.assert_called_once_with(limit=50, offset=0)


class TestGetListing:
    """Tests for get_listing tool."""

    @pytest.mark.asyncio
    async def test_get_listing_returns_expected_shape(self, mock_env):
        """get_listing should return listing details."""
        mock_response = {
            "status": 200,
            "result": {"id": 123, "listingName": "Test Property"}
        }
        with patch("hostaway_mcp.server.HostawayClient") as MockClient:
            mock_client = AsyncMock()
            mock_client.get_listing = AsyncMock(return_value=mock_response)
            MockClient.return_value = mock_client

            result = await call_tool("get_listing", {"id": 123})

            assert isinstance(result, list)
            assert len(result) == 1
            parsed = json.loads(result[0].text)
            assert parsed["result"]["id"] == 123


class TestListReservations:
    """Tests for list_reservations tool."""

    @pytest.mark.asyncio
    async def test_list_reservations_returns_expected_shape(self, mock_env):
        """list_reservations should return reservations list."""
        mock_response = {
            "status": 200,
            "result": [
                {"id": 1, "listingId": 10, "arrivalDate": "2025-01-01"},
                {"id": 2, "listingId": 10, "arrivalDate": "2025-01-15"},
            ]
        }
        with patch("hostaway_mcp.server.HostawayClient") as MockClient:
            mock_client = AsyncMock()
            mock_client.list_reservations = AsyncMock(return_value=mock_response)
            MockClient.return_value = mock_client

            result = await call_tool("list_reservations", {"limit": 50})

            parsed = json.loads(result[0].text)
            assert "result" in parsed
            assert len(parsed["result"]) == 2

    @pytest.mark.asyncio
    async def test_list_reservations_with_filters(self, mock_env):
        """list_reservations should pass filters to client."""
        mock_response = {"status": 200, "result": []}
        with patch("hostaway_mcp.server.HostawayClient") as MockClient:
            mock_client = AsyncMock()
            mock_client.list_reservations = AsyncMock(return_value=mock_response)
            MockClient.return_value = mock_client

            await call_tool("list_reservations", {
                "listing_id": 10,
                "arrival_start_date": "2025-01-01",
                "arrival_end_date": "2025-01-31",
                "limit": 25,
            })

            mock_client.list_reservations.assert_called_once_with(
                listing_id=10,
                arrival_start_date="2025-01-01",
                arrival_end_date="2025-01-31",
                limit=25,
            )


class TestGetReservation:
    """Tests for get_reservation tool."""

    @pytest.mark.asyncio
    async def test_get_reservation_returns_expected_shape(self, mock_env):
        """get_reservation should return reservation details."""
        mock_response = {
            "status": 200,
            "result": {"id": 456, "listingId": 10, "guestName": "John Doe"}
        }
        with patch("hostaway_mcp.server.HostawayClient") as MockClient:
            mock_client = AsyncMock()
            mock_client.get_reservation = AsyncMock(return_value=mock_response)
            MockClient.return_value = mock_client

            result = await call_tool("get_reservation", {"id": 456})

            parsed = json.loads(result[0].text)
            assert parsed["result"]["id"] == 456
            assert parsed["result"]["guestName"] == "John Doe"


class TestGetListingCalendar:
    """Tests for get_listing_calendar tool."""

    @pytest.mark.asyncio
    async def test_get_listing_calendar_returns_expected_shape(self, mock_env):
        """get_listing_calendar should return calendar data."""
        mock_response = {
            "status": 200,
            "result": [
                {"date": "2025-01-01", "isAvailable": 1, "price": 150.0},
                {"date": "2025-01-02", "isAvailable": 1, "price": 160.0},
            ]
        }
        with patch("hostaway_mcp.server.HostawayClient") as MockClient:
            mock_client = AsyncMock()
            mock_client.get_listing_calendar = AsyncMock(return_value=mock_response)
            MockClient.return_value = mock_client

            result = await call_tool("get_listing_calendar", {
                "listing_id": 10,
                "start_date": "2025-01-01",
                "end_date": "2025-01-31",
            })

            parsed = json.loads(result[0].text)
            assert "result" in parsed
            assert len(parsed["result"]) == 2


class TestUpdateCalendar:
    """Tests for update_calendar tool."""

    @pytest.mark.asyncio
    async def test_update_calendar_blocked_without_write_env(self, mock_env):
        """update_calendar should be blocked when HOSTAWAY_ALLOW_WRITE is not set."""
        with patch.dict(os.environ, {"HOSTAWAY_ALLOW_WRITE": "false"}, clear=False):
            result = await call_tool("update_calendar", {
                "listing_id": 10,
                "start_date": "2025-01-01",
                "end_date": "2025-01-01",
                "is_available": 0,
            })

            assert isinstance(result, list)
            assert len(result) == 1
            parsed = json.loads(result[0].text)
            assert "error" in parsed
            assert "write" in parsed["error"].lower()

    @pytest.mark.asyncio
    async def test_update_calendar_allowed_with_write_env(self, mock_env):
        """update_calendar should work when HOSTAWAY_ALLOW_WRITE is true."""
        mock_response = {"status": 200, "result": {"success": True}}
        with patch.dict(os.environ, {"HOSTAWAY_ALLOW_WRITE": "true"}, clear=False):
            with patch("hostaway_mcp.server.HostawayClient") as MockClient:
                mock_client = AsyncMock()
                mock_client.update_calendar = AsyncMock(return_value=mock_response)
                MockClient.return_value = mock_client

                result = await call_tool("update_calendar", {
                    "listing_id": 10,
                    "start_date": "2025-01-01",
                    "end_date": "2025-01-01",
                    "is_available": 0,
                    "price": 200.0,
                })

                parsed = json.loads(result[0].text)
                assert parsed["result"]["success"] is True


class TestListConversations:
    """Tests for list_conversations tool."""

    @pytest.mark.asyncio
    async def test_list_conversations_returns_expected_shape(self, mock_env):
        """list_conversations should return conversations list."""
        mock_response = {
            "status": 200,
            "result": [
                {"id": 1, "guestName": "Alice", "lastMessage": "Hello"},
                {"id": 2, "guestName": "Bob", "lastMessage": "Hi there"},
            ]
        }
        with patch("hostaway_mcp.server.HostawayClient") as MockClient:
            mock_client = AsyncMock()
            mock_client.list_conversations = AsyncMock(return_value=mock_response)
            MockClient.return_value = mock_client

            result = await call_tool("list_conversations", {"limit": 50, "offset": 0})

            parsed = json.loads(result[0].text)
            assert "result" in parsed
            assert len(parsed["result"]) == 2


class TestSendMessage:
    """Tests for send_message tool."""

    @pytest.mark.asyncio
    async def test_send_message_blocked_without_write_env(self, mock_env):
        """send_message should be blocked when HOSTAWAY_ALLOW_WRITE is not set."""
        with patch.dict(os.environ, {"HOSTAWAY_ALLOW_WRITE": "false"}, clear=False):
            result = await call_tool("send_message", {
                "conversation_id": 123,
                "body": "Hello, guest!",
                "communication_type": "email",
            })

            assert isinstance(result, list)
            assert len(result) == 1
            parsed = json.loads(result[0].text)
            assert "error" in parsed
            assert "write" in parsed["error"].lower()

    @pytest.mark.asyncio
    async def test_send_message_allowed_with_write_env(self, mock_env):
        """send_message should work when HOSTAWAY_ALLOW_WRITE is true."""
        mock_response = {"status": 200, "result": {"messageId": 999}}
        with patch.dict(os.environ, {"HOSTAWAY_ALLOW_WRITE": "true"}, clear=False):
            with patch("hostaway_mcp.server.HostawayClient") as MockClient:
                mock_client = AsyncMock()
                mock_client.send_message = AsyncMock(return_value=mock_response)
                MockClient.return_value = mock_client

                result = await call_tool("send_message", {
                    "conversation_id": 123,
                    "body": "Hello, guest!",
                    "communication_type": "email",
                })

                parsed = json.loads(result[0].text)
                assert parsed["result"]["messageId"] == 999


class TestAPIErrorHandling:
    """Tests for API error handling."""

    @pytest.mark.asyncio
    async def test_api_error_surfaces_structured_error(self, mock_env):
        """API errors should return structured error response."""
        with patch("hostaway_mcp.server.HostawayClient") as MockClient:
            mock_client = AsyncMock()
            mock_client.list_listings = AsyncMock(side_effect=HostawayAPIError(
                status=401,
                body="Unauthorized: Invalid token"
            ))
            MockClient.return_value = mock_client

            result = await call_tool("list_listings", {})

            assert isinstance(result, list)
            assert len(result) == 1
            parsed = json.loads(result[0].text)
            assert "error" in parsed
            assert "401" in parsed["error"]

    @pytest.mark.asyncio
    async def test_unknown_tool_returns_error(self, mock_env):
        """Unknown tool names should return an error."""
        result = await call_tool("nonexistent_tool", {})

        assert isinstance(result, list)
        assert len(result) == 1
        parsed = json.loads(result[0].text)
        assert "error" in parsed
