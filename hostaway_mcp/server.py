"""Hostaway MCP Server - MCP server for Hostaway Public API v1."""

import json
import os
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from .schemas import (
    ListListingsInput,
    GetListingInput,
    ListReservationsInput,
    GetReservationInput,
    GetListingCalendarInput,
    UpdateCalendarInput,
    ListConversationsInput,
    SendMessageInput,
)
from .client import HostawayClient


APP_NAME = "hostaway-mcp"
APP_VERSION = "1.0.0"

server = Server(APP_NAME)


def _check_write_enabled() -> tuple[bool, str | None]:
    """Check if write operations are enabled via environment variable."""
    allow_write = os.environ.get("HOSTAWAY_ALLOW_WRITE", "false").lower()
    if allow_write != "true":
        error_response = json.dumps({
            "error": "Write operations are disabled. Set HOSTAWAY_ALLOW_WRITE=true to enable update_calendar and send_message."
        })
        return False, error_response
    return True, None


@server.list_tools()
async def list_tools() -> list[Tool]:
    """Return the list of available tools."""
    return [
        Tool(
            name="list_listings",
            description="List all listings from Hostaway. Returns listing details including name, address, and property information.",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of listings to return",
                        "default": 50,
                        "minimum": 1,
                        "maximum": 100,
                    },
                    "offset": {
                        "type": "integer",
                        "description": "Number of listings to skip",
                        "default": 0,
                        "minimum": 0,
                    },
                },
            },
        ),
        Tool(
            name="get_listing",
            description="Get details for a specific listing by ID.",
            inputSchema={
                "type": "object",
                "properties": {
                    "id": {
                        "type": "integer",
                        "description": "The listing ID",
                    },
                },
                "required": ["id"],
            },
        ),
        Tool(
            name="list_reservations",
            description="List reservations with optional filters. Can filter by listing, arrival date range, and limit results.",
            inputSchema={
                "type": "object",
                "properties": {
                    "listing_id": {
                        "type": "integer",
                        "description": "Filter by listing ID",
                    },
                    "arrival_start_date": {
                        "type": "string",
                        "description": "Filter reservations with arrival on or after this date (YYYY-MM-DD)",
                    },
                    "arrival_end_date": {
                        "type": "string",
                        "description": "Filter reservations with arrival on or before this date (YYYY-MM-DD)",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of reservations to return",
                        "default": 50,
                        "minimum": 1,
                        "maximum": 100,
                    },
                },
            },
        ),
        Tool(
            name="get_reservation",
            description="Get details for a specific reservation by ID.",
            inputSchema={
                "type": "object",
                "properties": {
                    "id": {
                        "type": "integer",
                        "description": "The reservation ID",
                    },
                },
                "required": ["id"],
            },
        ),
        Tool(
            name="get_listing_calendar",
            description="Get calendar availability for a listing within a date range.",
            inputSchema={
                "type": "object",
                "properties": {
                    "listing_id": {
                        "type": "integer",
                        "description": "The listing ID",
                    },
                    "start_date": {
                        "type": "string",
                        "description": "Start date for calendar range (YYYY-MM-DD)",
                    },
                    "end_date": {
                        "type": "string",
                        "description": "End date for calendar range (YYYY-MM-DD)",
                    },
                },
                "required": ["listing_id", "start_date", "end_date"],
            },
        ),
        Tool(
            name="update_calendar",
            description="Update calendar availability and/or price for a listing. Requires HOSTAWAY_ALLOW_WRITE=true.",
            inputSchema={
                "type": "object",
                "properties": {
                    "listing_id": {
                        "type": "integer",
                        "description": "The listing ID",
                    },
                    "start_date": {
                        "type": "string",
                        "description": "Start date for update (YYYY-MM-DD)",
                    },
                    "end_date": {
                        "type": "string",
                        "description": "End date for update (YYYY-MM-DD)",
                    },
                    "is_available": {
                        "type": "integer",
                        "description": "Availability status (1=available, 0=unavailable)",
                    },
                    "price": {
                        "type": "number",
                        "description": "Daily price to set",
                    },
                },
                "required": ["listing_id", "start_date", "end_date"],
            },
        ),
        Tool(
            name="list_conversations",
            description="List guest conversations. Returns conversation threads with guest messages.",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of conversations to return",
                        "default": 50,
                        "minimum": 1,
                        "maximum": 100,
                    },
                    "offset": {
                        "type": "integer",
                        "description": "Number of conversations to skip",
                        "default": 0,
                        "minimum": 0,
                    },
                },
            },
        ),
        Tool(
            name="send_message",
            description="Send a message in a conversation thread. Requires HOSTAWAY_ALLOW_WRITE=true.",
            inputSchema={
                "type": "object",
                "properties": {
                    "conversation_id": {
                        "type": "integer",
                        "description": "The conversation ID",
                    },
                    "body": {
                        "type": "string",
                        "description": "Message body text",
                    },
                    "communication_type": {
                        "type": "string",
                        "description": "Communication channel type",
                        "default": "email",
                    },
                },
                "required": ["conversation_id", "body"],
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls from the MCP client."""
    client = HostawayClient()

    try:
        if name == "list_listings":
            input_data = ListListingsInput(**arguments)
            result = await client.list_listings(
                limit=input_data.limit,
                offset=input_data.offset,
            )
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "get_listing":
            input_data = GetListingInput(**arguments)
            result = await client.get_listing(id=input_data.id)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_reservations":
            input_data = ListReservationsInput(**arguments)
            result = await client.list_reservations(
                listing_id=input_data.listing_id,
                arrival_start_date=input_data.arrival_start_date,
                arrival_end_date=input_data.arrival_end_date,
                limit=input_data.limit,
            )
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "get_reservation":
            input_data = GetReservationInput(**arguments)
            result = await client.get_reservation(id=input_data.id)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "get_listing_calendar":
            input_data = GetListingCalendarInput(**arguments)
            result = await client.get_listing_calendar(
                listing_id=input_data.listing_id,
                start_date=input_data.start_date,
                end_date=input_data.end_date,
            )
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "update_calendar":
            write_enabled, error_response = _check_write_enabled()
            if not write_enabled:
                return [TextContent(type="text", text=error_response)]
            input_data = UpdateCalendarInput(**arguments)
            result = await client.update_calendar(
                listing_id=input_data.listing_id,
                start_date=input_data.start_date,
                end_date=input_data.end_date,
                is_available=input_data.is_available,
                price=input_data.price,
            )
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_conversations":
            input_data = ListConversationsInput(**arguments)
            result = await client.list_conversations(
                limit=input_data.limit,
                offset=input_data.offset,
            )
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "send_message":
            write_enabled, error_response = _check_write_enabled()
            if not write_enabled:
                return [TextContent(type="text", text=error_response)]
            input_data = SendMessageInput(**arguments)
            result = await client.send_message(
                conversation_id=input_data.conversation_id,
                body=input_data.body,
                communication_type=input_data.communication_type,
            )
            return [TextContent(type="text", text=json.dumps(result))]

        else:
            error_response = json.dumps({
                "error": f"Unknown tool: {name}"
            })
            return [TextContent(type="text", text=error_response)]

    except Exception as e:
        error_response = json.dumps({
            "error": str(e)
        })
        return [TextContent(type="text", text=error_response)]


async def main() -> None:
    """Run the MCP server."""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options(),
        )


def main_sync() -> None:
    """Synchronous entry point for the MCP server."""
    import asyncio
    asyncio.run(main())


if __name__ == "__main__":
    main_sync()
