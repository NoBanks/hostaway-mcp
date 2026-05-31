"""Pydantic input schemas for the 8 Hostaway MCP tools."""

from typing import Annotated, Optional

from pydantic import BaseModel, Field


class ListListingsInput(BaseModel):
    """Input for list_listings tool."""

    limit: Annotated[int, Field(ge=1, le=100, description="Maximum number of results to return")] = 50
    offset: Annotated[int, Field(ge=0, description="Number of results to skip")] = 0


class GetListingInput(BaseModel):
    """Input for get_listing tool."""

    id: Annotated[int, Field(gt=0, description="The listing ID")]


class ListReservationsInput(BaseModel):
    """Input for list_reservations tool."""

    listing_id: Annotated[Optional[int], Field(gt=0, description="Filter by listing ID")] = None
    arrival_start_date: Annotated[Optional[str], Field(description="Filter by arrival start date (YYYY-MM-DD)")] = None
    arrival_end_date: Annotated[Optional[str], Field(description="Filter by arrival end date (YYYY-MM-DD)")] = None
    limit: Annotated[int, Field(ge=1, le=100, description="Maximum number of results to return")] = 50


class GetReservationInput(BaseModel):
    """Input for get_reservation tool."""

    id: Annotated[int, Field(gt=0, description="The reservation ID")]


class GetListingCalendarInput(BaseModel):
    """Input for get_listing_calendar tool."""

    listing_id: Annotated[int, Field(gt=0, description="The listing ID")]
    start_date: Annotated[str, Field(description="Start date (YYYY-MM-DD)")]
    end_date: Annotated[str, Field(description="End date (YYYY-MM-DD)")]


class UpdateCalendarInput(BaseModel):
    """Input for update_calendar tool."""

    listing_id: Annotated[int, Field(gt=0, description="The listing ID")]
    start_date: Annotated[str, Field(description="Start date (YYYY-MM-DD)")]
    end_date: Annotated[str, Field(description="End date (YYYY-MM-DD)")]
    is_available: Annotated[Optional[int], Field(ge=0, le=1, description="Availability status (0 or 1)")] = None
    price: Annotated[Optional[float], Field(gt=0, description="Price per night")] = None


class ListConversationsInput(BaseModel):
    """Input for list_conversations tool."""

    limit: Annotated[int, Field(ge=1, le=100, description="Maximum number of results to return")] = 50
    offset: Annotated[int, Field(ge=0, description="Number of results to skip")] = 0


class SendMessageInput(BaseModel):
    """Input for send_message tool."""

    conversation_id: Annotated[int, Field(gt=0, description="The conversation ID")]
    body: Annotated[str, Field(min_length=1, description="Message body")]
    communication_type: Annotated[str, Field(description="Communication type (e.g. email)")] = "email"
