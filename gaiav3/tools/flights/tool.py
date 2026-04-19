"""
Flights Tool

This module provides the Flights and a functional interface.
"""

#!/usr/bin/env python3
"""
Flight search tool consumer.
"""

import os
from datetime import datetime
from typing import Any, Optional, Union

try:
    # When imported as a module
    from ..base_tool_async import BaseToolAsync
except ImportError:
    # When run directly
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(__file__)))
    from base_tool_async import BaseToolAsync


class FlightsTool(BaseToolAsync):
    """
    Tool for searching flights using the Flight Search API.
    """

    def __init__(self,
                base_url: str = None,
                timeout: int = 3600,
                env_file: str = None):
        """
        Initialize the Flight search tool.

        Args:
            base_url: Base URL for the Flight API
            timeout: Request timeout in seconds
            env_file: Path to .env file
        """
        # Get base URL from environment variable if not provided
        if base_url is None:
            base_url = os.environ.get("FLIGHTS_BASE_URL", "http://78.47.100.16:9282")
        
                # Initialize base class (this will load environment variables)
        super().__init__(base_url, timeout, env_file)

    async def search(self,
              from_airport: str,
              to_airport: str,
              date: str,
              return_date: Optional[str] = None,
              trip: str = "one-way",
              adults: int = 1,
              children: int = 0,
              infants_in_seat: int = 0,
              infants_on_lap: int = 0,
              seat: str = "economy",
              max_stops: int = 5,
              max_results: int = 50,
              debug: bool = False,
              **kwargs) -> dict[str, Any]:
        """
        Search for flights.

        Args:
            from_airport (str): Departure airport code (e.g., 'JFK')
            to_airport (str): Arrival airport code (e.g., 'LAX')
            date (str): Date of departure (YYYY-MM-DD)
            return_date (str, optional): Date of return for round trips (YYYY-MM-DD)
            trip (str, optional): Trip type: 'one-way' or 'round-trip'. Defaults to "one-way".
            adults (int, optional): Number of adult passengers (1-9). Defaults to 1.
            children (int, optional): Number of child passengers (0-8). Defaults to 0.
            infants_in_seat (int, optional): Number of infants with seats (0-4). Defaults to 0.
            infants_on_lap (int, optional): Number of infants on lap (0-4). Defaults to 0.
            seat (str, optional): Seat class (economy, premium_economy, business, first). Defaults to "economy".
            max_stops (int, optional): Maximum number of stops (0-5). Defaults to 5.
            max_results (int, optional): Maximum number of results to return (1-200). Defaults to 50.
            debug (bool, optional): Enable debug mode. Defaults to False.
            **kwargs: Additional search parameters

        Returns:
            dict[str, Any]: Flight search results
        """
        # Validate date format
        try:
            datetime.strptime(date, "%Y-%m-%d")
            if return_date:
                datetime.strptime(return_date, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Dates must be in YYYY-MM-DD format")

        # Prepare request parameters
        params = {
            "from_airport": from_airport,
            "to_airport": to_airport,
            "date": date,
            "trip": trip,
            "adults": adults,
            "children": children,
            "infants_in_seat": infants_in_seat,
            "infants_on_lap": infants_on_lap,
            "seat": seat,
            "max_stops": max_stops,
            "max_results": max_results,
            "debug": debug
        }

        if params['trip'][0] == 'r':
            params['trip'] = 'round-trip'
        elif params['trip'][0] == 'o':
            params['trip'] = 'one-way'

        # Add return date if provided
        if return_date:
            params["return_date"] = return_date

        # Add any additional parameters
        params.update(kwargs)

        # Make the request
        return await self._make_request("GET", "/flights/search", params=params)


# Example usage
if __name__ == "__main__":
    # Create the Flight search tool
    flights_tool = FlightsTool()

    try:
        # Check if the API is healthy
        health = flights_tool.check_health()
        print(f"API Health: {health}")

        # Perform a search
        results = flights_tool.search(
            from_airport="JFK",
            to_airport="LAX",
            date="2025-12-01",
            return_date="2025-12-10",
            trip="one-way",
            adults=2
        )

        # Print search results
        print(f"\nSearch results for flights from JFK to LAX:")

        # Print flights
        flights = results.get('flights', [])
        print(f"Flights found: {len(flights)}")

        # Print first few flights
        for i, flight in enumerate(flights[:3]):
            print(f"\nFlight {i+1}:")
            print(f"Airline: {flight.get('airline')}")
            print(f"Price: {flight.get('price')}")
            print(f"Duration: {flight.get('duration')}")
            print(f"Stops: {flight.get('stops')}")

    except Exception as e:
        print(f"Error: {e}")


# Create a default instance for the functional interface
_default_tool = FlightsTool()

async def search(from_airport: str,
               to_airport: str,
               date: str,
               return_date: Optional[str] = None,
               trip: str = "one-way",
               adults: int = 1,
               children: int = 0,
               infants_in_seat: int = 0,
               infants_on_lap: int = 0,
               seat: str = "economy",
               max_stops: int = 5,
               max_results: int = 50,
               debug: bool = False,
               **kwargs):
    return await _default_tool.search(
        from_airport=from_airport,
        to_airport=to_airport,
        date=date,
        return_date=return_date,
        trip=trip,
        adults=adults,
        children=children,
        infants_in_seat=infants_in_seat,
        infants_on_lap=infants_on_lap,
        seat=seat,
        max_stops=max_stops,
        max_results=max_results,
        debug=debug,
        **kwargs
    )


# Alias for backward compatibility
Flights = FlightsTool

__all__ = ["search", "FlightsTool", "Flights"]
