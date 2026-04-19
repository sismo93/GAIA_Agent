"""
Cars Tool

This module provides the Cars and a functional interface.
"""

#!/usr/bin/env python3
"""
Cars search tool consumer.
"""

import os
from typing import Any, Optional

try:
    # When imported as a module
    from ..base_tool_async import BaseToolAsync
except ImportError:
    # When run directly
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(__file__)))
    from base_tool_async import BaseToolAsync


class CarsTool(BaseToolAsync):
    """
    Tool for searching cars using the Cars Search API.
    """

    def __init__(self,
                base_url: str = None,
                timeout: int = 3600,  # Longer timeout as car search may take time
                env_file: str = None):
        """
        Initialize the Cars search tool.

        Args:
            base_url: Base URL for the Cars API
            timeout: Request timeout in seconds
            env_file: Path to .env file
        """
        # Get base URL from environment variable if not provided
        if base_url is None:
            base_url = os.environ.get("CARS_BASE_URL", "http://78.47.100.16:9290")
        
                # Initialize base class (this will load environment variables)
        super().__init__(base_url, timeout, env_file)

    async def search(self, 
               query: str = None,
               make: str = None, 
               model: str = None,
               price_from: int = None,
               price_to: int = None,
               year_from: int = None,
               year_to: int = None,
               mileage_to: int = None,
               fuel_type: str = None,
               transmission: str = None,
               body_type: str = None,
               condition: str = None,
               sort: str = "price",
               limit: int = 10,
               zyte_api_key: str = None,
               openai_api_key: str = None,
               use_llm_search: bool = None,
               **kwargs) -> dict[str, Any]:
        """
        Search for cars using either direct parameters or natural language query.

        Args:
            query (str, optional): Natural language search query (e.g., "family car under 20000")
            make (str, optional): Car make (e.g., "bmw", "audi", "mercedes")
            model (str, optional): Car model (e.g., "x5", "a4", "c-class")
            price_from (int, optional): Minimum price in EUR
            price_to (int, optional): Maximum price in EUR
            year_from (int, optional): Minimum year
            year_to (int, optional): Maximum year
            mileage_to (int, optional): Maximum mileage in km
            fuel_type (str, optional): Fuel type (petrol, diesel, electric, hybrid)
            transmission (str, optional): Transmission (manual, automatic)
            body_type (str, optional): Body type (sedan, suv, hatchback, coupe, convertible, wagon)
            condition (str, optional): Condition (new, used)
            sort (str, optional): Sort order (price, year, mileage). Defaults to "price".
            limit (int, optional): Number of results to return (1-20). Defaults to 10.
            zyte_api_key (str, optional): Override Zyte API key
            openai_api_key (str, optional): Override OpenAI API key
            use_llm_search (bool, optional): Force LLM search mode. If None, auto-detects based on parameters.
            **kwargs: Additional search parameters

        Returns:
            dict[str, Any]: Car search results
        """
        try:
            # Auto-detect search mode if not specified
            if use_llm_search is None:
                # Use LLM search if only query is provided or if query looks like natural language
                has_specific_params = any([
                    make, model, price_from, price_to, year_from, year_to, 
                    mileage_to, fuel_type, transmission, body_type, condition
                ])
                use_llm_search = query and not has_specific_params
            
            if use_llm_search and query:
                # Use LLM search endpoint
                data = {
                    "query": query,
                    "limit": limit
                }
                if zyte_api_key:
                    data["zyte_api_key"] = zyte_api_key
                if openai_api_key:
                    data["openai_api_key"] = openai_api_key
                
                # Add any additional parameters
                data.update(kwargs)
                
                return await self._make_request("POST", "/search/llm", data=data)
            
            else:
                # Use direct parameter search
                data = {}
                
                # Add parameters if provided
                if make:
                    data["make"] = make
                if model:
                    data["model"] = model
                if price_from is not None:
                    data["price_from"] = price_from
                if price_to is not None:
                    data["price_to"] = price_to
                if year_from is not None:
                    data["year_from"] = year_from
                if year_to is not None:
                    data["year_to"] = year_to
                if mileage_to is not None:
                    data["mileage_to"] = mileage_to
                if fuel_type:
                    data["fuel_type"] = fuel_type
                if transmission:
                    data["transmission"] = transmission
                if body_type:
                    data["body_type"] = body_type
                if condition:
                    data["condition"] = condition
                if sort:
                    data["sort"] = sort
                if limit:
                    data["limit"] = limit
                if zyte_api_key:
                    data["zyte_api_key"] = zyte_api_key
                if openai_api_key:
                    data["openai_api_key"] = openai_api_key
                
                # Add any additional parameters
                data.update(kwargs)
                
                return await self._make_request("POST", "/search", data=data)
                
        except Exception as e:
            return {
                'error': f"Car search failed: {str(e)}",
                'query': query or 'direct_search'
            }


# Example usage
if __name__ == "__main__":
    # Create the Cars search tool
    cars_tool = CarsTool()

    try:
        # Check if the API is healthy
        health = cars_tool.check_health()
        print(f"API Health: {health}")

        # Perform a search
        results = cars_tool.search(
            query="toyota"
        )

        # Print search results
        print(f"\nSearch results for 'toyota':")
        print(f"Query: {results.get('query')}")
        
        # Print cars if available
        cars = results.get('cars', [])
        if cars:
            print(f"Cars found: {len(cars)}")
            
            # Print first few cars
            for i, car in enumerate(cars[:3]):
                print(f"\nCar {i+1}:")
                print(f"Title: {car.get('title')}")
                print(f"Price: {car.get('price')}")
                print(f"Year: {car.get('year')}")
                print(f"Mileage: {car.get('mileage')}")
                print(f"URL: {car.get('url')}")
        else:
            print("No cars found or different response structure")
            print(f"Full response: {results}")

    except Exception as e:
        print(f"Error: {e}")

# Create a default instance for the functional interface
_default_tool = CarsTool()

async def search(query: str = None, 
               make: str = None, 
               model: str = None,
               price_from: int = None,
               price_to: int = None,
               year_from: int = None,
               year_to: int = None,
               mileage_to: int = None,
               fuel_type: str = None,
               transmission: str = None,
               body_type: str = None,
               condition: str = None,
               sort: str = "price",
               limit: int = 10,
               zyte_api_key: str = None,
               openai_api_key: str = None,
               use_llm_search: bool = None,
               **kwargs):
    return await _default_tool.search(
        query=query,
        make=make,
        model=model,
        price_from=price_from,
        price_to=price_to,
        year_from=year_from,
        year_to=year_to,
        mileage_to=mileage_to,
        fuel_type=fuel_type,
        transmission=transmission,
        body_type=body_type,
        condition=condition,
        sort=sort,
        limit=limit,
        zyte_api_key=zyte_api_key,
        openai_api_key=openai_api_key,
        use_llm_search=use_llm_search,
        **kwargs
    )


# Alias for backward compatibility
Cars = CarsTool

__all__ = ["search", "CarsTool", "Cars"]
