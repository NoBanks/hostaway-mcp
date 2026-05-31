import asyncio
import os
import time
from typing import Any

import httpx


class HostawayAPIError(Exception):
    """Raised when the Hostaway API returns a non-2xx status code."""

    def __init__(self, status: int, body: str):
        self.status = status
        self.body = body
        super().__init__(f"Hostaway API error: {status} - {body}")


class HostawayClient:
    """Async client for the Hostaway Public API v1.

    Handles OAuth 2.0 client-credentials authentication with lazy token
    fetching and caching.
    """

    def __init__(
        self,
        client_id: str | None = None,
        client_secret: str | None = None,
        base_url: str | None = None,
    ):
        self.client_id = client_id or os.getenv("HOSTAWAY_CLIENT_ID")
        self.client_secret = client_secret or os.getenv("HOSTAWAY_CLIENT_SECRET")
        self.base_url = base_url or os.getenv("HOSTAWAY_API_BASE", "https://api.hostaway.com/v1")

        if not self.client_id or not self.client_secret:
            raise ValueError("HOSTAWAY_CLIENT_ID and HOSTAWAY_CLIENT_SECRET must be set")

        self._access_token: str | None = None
        self._token_acquired_at: float | None = None
        self._client = httpx.AsyncClient(timeout=60.0)

    async def _ensure_token(self) -> None:
        """Fetch and cache an access token if needed."""
        if self._access_token is None:
            await self._fetch_token()

    async def _fetch_token(self) -> None:
        """Exchange client credentials for an access token."""
        response = await self._client.post(
            f"{self.base_url}/accessTokens",
            data={
                "grant_type": "client_credentials",
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "scope": "general",
            },
        )
        if not response.is_success:
            raise HostawayAPIError(response.status_code, response.text)

        token_data = response.json()
        self._access_token = token_data["access_token"]
        self._token_acquired_at = time.time()
        await asyncio.sleep(1)

    async def _request(
        self,
        method: str,
        path: str,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Make an authenticated request to the API."""
        await self._ensure_token()

        headers = kwargs.pop("headers", {})
        headers["Authorization"] = f"Bearer {self._access_token}"

        response = await self._client.request(
            method,
            f"{self.base_url}{path}",
            headers=headers,
            **kwargs,
        )

        if not response.is_success:
            raise HostawayAPIError(response.status_code, response.text)

        return response.json()

    async def get(self, path: str, **kwargs: Any) -> dict[str, Any]:
        """Make a GET request."""
        return await self._request("GET", path, **kwargs)

    async def post(self, path: str, **kwargs: Any) -> dict[str, Any]:
        """Make a POST request."""
        return await self._request("POST", path, **kwargs)

    async def put(self, path: str, **kwargs: Any) -> dict[str, Any]:
        """Make a PUT request."""
        return await self._request("PUT", path, **kwargs)

    async def close(self) -> None:
        """Close the underlying HTTP client."""
        await self._client.aclose()

    async def list_listings(
        self,
        limit: int = 50,
        offset: int = 0,
    ) -> dict[str, Any]:
        """List all listings."""
        return await self.get(
            "/listings",
            params={"limit": limit, "offset": offset},
        )

    async def get_listing(self, id: int) -> dict[str, Any]:
        """Get a specific listing by ID."""
        return await self.get(f"/listings/{id}")

    async def list_reservations(
        self,
        listing_id: int | None = None,
        arrival_start_date: str | None = None,
        arrival_end_date: str | None = None,
        limit: int = 50,
    ) -> dict[str, Any]:
        """List reservations with optional filters."""
        params: dict[str, Any] = {"limit": limit}
        if listing_id is not None:
            params["listingId"] = listing_id
        if arrival_start_date is not None:
            params["arrivalStartDate"] = arrival_start_date
        if arrival_end_date is not None:
            params["arrivalEndDate"] = arrival_end_date
        return await self.get("/reservations", params=params)

    async def get_reservation(self, id: int) -> dict[str, Any]:
        """Get a specific reservation by ID."""
        return await self.get(f"/reservations/{id}")

    async def get_listing_calendar(
        self,
        listing_id: int,
        start_date: str,
        end_date: str,
    ) -> dict[str, Any]:
        """Get calendar availability for a listing."""
        return await self.get(
            f"/listings/{listing_id}/calendar",
            params={"startDate": start_date, "endDate": end_date},
        )

    async def update_calendar(
        self,
        listing_id: int,
        start_date: str,
        end_date: str,
        is_available: int | None = None,
        price: float | None = None,
    ) -> dict[str, Any]:
        """Update calendar availability and pricing for a listing."""
        data: dict[str, Any] = {
            "startDate": start_date,
            "endDate": end_date,
        }
        if is_available is not None:
            data["isAvailable"] = is_available
        if price is not None:
            data["price"] = price
        return await self.put(
            f"/listings/{listing_id}/calendar",
            json=data,
        )

    async def list_conversations(
        self,
        limit: int = 50,
        offset: int = 0,
    ) -> dict[str, Any]:
        """List all conversations."""
        return await self.get(
            "/conversations",
            params={"limit": limit, "offset": offset},
        )

    async def send_message(
        self,
        conversation_id: int,
        body: str,
        communication_type: str = "email",
    ) -> dict[str, Any]:
        """Send a message in a conversation."""
        return await self.post(
            f"/conversations/{conversation_id}/messages",
            json={
                "body": body,
                "communicationType": communication_type,
            },
        )
