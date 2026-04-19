"""Google Hotels client."""

import os
from datetime import datetime
from typing import Any
from urllib.parse import urlparse

from ..base_tool_async import BaseToolAsync


class HotelsTool(BaseToolAsync):
    """
    Tool for searching hotels using the Hotel Search API.
    """

    def __init__(
        self,
        base_url: str | None = None,
        timeout: int = 3600,
        env_file: str | None = None,
        zyte_api_key: str | None = None,
    ):
        """
        Initialize the Hotel search tool.

        Args:
            base_url: Base URL for the Hotel API
            timeout: Request timeout in seconds
            env_file: Path to .env file
            zyte_api_key: Optional Zyte API key; if not provided, will read from env var ZYTE_API_KEY
        """
        # Get base URL from environment variable if not provided
        if base_url is None:
            base_url = os.environ.get("HOTELS_BASE_URL", "http://78.47.100.16:9283")
        
        # Initialize base class (this will load environment variables)
        super().__init__(base_url, timeout, env_file)

        # Resolve Zyte API key from parameter or environment
        self.zyte_api_key = zyte_api_key or os.environ.get("ZYTE_API_KEY")

    async def search(
        self,
        destination: str,
        check_in: str,
        check_out: str,
        adults: int = 1,
        children: int = 0,
        currency: str = "USD",
        include_providers: bool = False,
        debug: bool = False,
        zyte_api_key: str | None = None,
        **kwargs,
    ) -> dict[str, Any]:
        """
        Search for hotels.

        Args:
            destination: Destination (city, region, etc.)
            check_in: Check-in date (YYYY-MM-DD)
            check_out: Check-out date (YYYY-MM-DD)
            adults: Number of adults
            children: Number of children
            currency: Currency code (e.g., USD, EUR)
            include_providers: Include provider details for each hotel
            debug: Enable debug mode
            zyte_api_key: Optional Zyte API key to forward to the backend (overrides instance key)
            **kwargs: Additional search parameters

        Returns:
            Hotel search results
        """
        # Validate date format
        try:
            datetime.strptime(check_in, "%Y-%m-%d")
            datetime.strptime(check_out, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Dates must be in YYYY-MM-DD format")

        # Prepare request parameters
        params: dict[str, Any] = {
            "destination": destination,
            "check_in": check_in,
            "check_out": check_out,
            "adults": adults,
            "children": children,
            "currency": currency,
            "include_providers": include_providers,
            "debug": debug
        }

        # Add Zyte API key if available
        api_key = zyte_api_key or self.zyte_api_key
        if api_key:
            params["zyte_api_key"] = api_key

        # Add any additional parameters
        params.update(kwargs)

        # Make the request
        return await self._make_request("GET", "/hotels/search", params=params)

    async def get_hotel_details(
        self,
        hotel_id: str,
        check_in: str,
        check_out: str,
        adults: int = 1,
        children: int = 0,
        currency: str = "USD",
        debug: bool = False,
        zyte_api_key: str | None = None,
        **kwargs,
    ) -> dict[str, Any]:
        """
        Get detailed information about a specific hotel.

        Args:
            hotel_id: Hotel ID
            check_in: Check-in date (YYYY-MM-DD)
            check_out: Check-out date (YYYY-MM-DD)
            adults: Number of adults
            children: Number of children
            currency: Currency code (e.g., USD, EUR)
            debug: Enable debug mode
            zyte_api_key: Optional Zyte API key to forward to the backend (overrides instance key)
            **kwargs: Additional parameters

        Returns:
            Hotel details
        """
        # Validate date format
        try:
            datetime.strptime(check_in, "%Y-%m-%d")
            datetime.strptime(check_out, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Dates must be in YYYY-MM-DD format")

        # Prepare request parameters
        params: dict[str, Any] = {
            "checkin": check_in,
            "checkout": check_out,
            "adults": adults,
            "children": children,
            "currency": currency,
            "debug": debug
        }

        # Add Zyte API key if available
        api_key = zyte_api_key or self.zyte_api_key
        if api_key:
            params["zyte_api_key"] = api_key

        # Add any additional parameters
        params.update(kwargs)

        # Make the request
        return await self._make_request("GET", f"/hotels/details/{hotel_id}", params=params)

    async def get_providers(
        self,
        booking_link: str,
        debug: bool = False,
        zyte_api_key: str | None = None,
        **kwargs,
    ) -> dict[str, Any]:
        """
        Get booking providers for a hotel.

        Args:
            booking_link: Hotel booking link
            debug: Enable debug mode
            zyte_api_key: Optional Zyte API key to forward to the backend (overrides instance key)
            **kwargs: Additional parameters

        Returns:
            Booking providers
        """
        # Prepare request parameters
        params: dict[str, Any] = {
            "booking_link": booking_link,
            "debug": debug
        }

        # Add Zyte API key if available
        api_key = zyte_api_key or self.zyte_api_key
        if api_key:
            params["zyte_api_key"] = api_key

        # Add any additional parameters
        params.update(kwargs)

        return await self._make_request("GET", "/hotels/providers", params=params)


def _hotel_id_from_booking_link(link: str) -> str | None:
    parsed = urlparse(link)
    parts = [p for p in parsed.path.split("/") if p]
    if "entity" not in parts:
        return None
    idx = parts.index("entity")
    if idx + 1 >= len(parts):
        return None
    return parts[idx + 1]


def _normalize_hotels_search_result(result: object) -> object:
    if not isinstance(result, dict):
        return result

    hotels = result.get("hotels")
    if not isinstance(hotels, list):
        return result

    normalized_hotels: list[object] = []
    for hotel in hotels:
        if not isinstance(hotel, dict):
            normalized_hotels.append(hotel)
            continue

        if "hotel_id" in hotel and isinstance(hotel["hotel_id"], str) and hotel["hotel_id"]:
            normalized_hotels.append(hotel)
            continue

        booking_link = hotel.get("booking_link")
        if not isinstance(booking_link, str) or not booking_link:
            normalized_hotels.append(hotel)
            continue

        hotel_id = _hotel_id_from_booking_link(booking_link)
        if not hotel_id:
            normalized_hotels.append(hotel)
            continue

        updated = dict(hotel)
        updated.setdefault("hotel_id", hotel_id)
        updated.setdefault("id", hotel_id)
        normalized_hotels.append(updated)

    updated_result = dict(result)
    updated_result["hotels"] = normalized_hotels
    return updated_result


def _find_lat_lng(obj: object, *, max_depth: int = 4) -> tuple[float | None, float | None]:
    if max_depth < 0:
        return None, None

    if isinstance(obj, dict):
        lat = obj.get("lat")
        lng = obj.get("lng")
        if isinstance(lat, (int, float)) and isinstance(lng, (int, float)):
            return float(lat), float(lng)

        lat2 = obj.get("latitude")
        lng2 = obj.get("longitude")
        if isinstance(lat2, (int, float)) and isinstance(lng2, (int, float)):
            return float(lat2), float(lng2)

        for key in ("location", "geometry", "place", "hotel", "data"):
            nested = obj.get(key)
            found_lat, found_lng = _find_lat_lng(nested, max_depth=max_depth - 1)
            if found_lat is not None and found_lng is not None:
                return found_lat, found_lng

        for value in obj.values():
            found_lat, found_lng = _find_lat_lng(value, max_depth=max_depth - 1)
            if found_lat is not None and found_lng is not None:
                return found_lat, found_lng

    if isinstance(obj, list):
        for value in obj:
            found_lat, found_lng = _find_lat_lng(value, max_depth=max_depth - 1)
            if found_lat is not None and found_lng is not None:
                return found_lat, found_lng

    return None, None


def _normalize_hotel_details_result(result: object) -> object:
    if not isinstance(result, dict):
        return result

    if "lat" in result and "lng" in result:
        return result

    lat, lng = _find_lat_lng(result)
    if lat is None or lng is None:
        return result

    updated = dict(result)
    updated.setdefault("lat", lat)
    updated.setdefault("lng", lng)
    return updated

# Create a default instance for the functional interface
_default_tool = HotelsTool()

async def search(
    destination: str,
    check_in: str,
    check_out: str,
    adults: int = 1,
    children: int = 0,
    currency: str = "USD",
    include_providers: bool = False,
    debug: bool = False,
    zyte_api_key: str | None = None,
    **kwargs,
):
    result = await _default_tool.search(
        destination=destination,
        check_in=check_in,
        check_out=check_out,
        adults=adults,
        children=children,
        currency=currency,
        include_providers=include_providers,
        debug=debug,
        zyte_api_key=zyte_api_key,
        **kwargs
    )
    return _normalize_hotels_search_result(result)


async def details(
    hotel_id: str,
    check_in: str,
    check_out: str,
    adults: int = 1,
    children: int = 0,
    currency: str = "USD",
    debug: bool = False,
    zyte_api_key: str | None = None,
    **kwargs,
):
    result = await _default_tool.get_hotel_details(
        hotel_id=hotel_id,
        check_in=check_in,
        check_out=check_out,
        adults=adults,
        children=children,
        currency=currency,
        debug=debug,
        zyte_api_key=zyte_api_key,
        **kwargs,
    )
    return _normalize_hotel_details_result(result)


async def providers(
    booking_link: str,
    debug: bool = False,
    zyte_api_key: str | None = None,
    **kwargs,
):
    return await _default_tool.get_providers(
        booking_link=booking_link,
        debug=debug,
        zyte_api_key=zyte_api_key,
        **kwargs,
    )


async def call(**kwargs):
    if "hotel_id" in kwargs and kwargs.get("hotel_id") is not None:
        return await details(**kwargs)

    destination = kwargs.get("destination")
    if isinstance(kwargs.get("booking_link"), str) and not destination:
        return await providers(**kwargs)

    return await search(**kwargs)


# Alias for backward compatibility
Hotels = HotelsTool

__all__ = ["call", "details", "providers", "search", "HotelsTool", "Hotels"]
