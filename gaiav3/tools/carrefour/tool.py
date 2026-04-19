"""
Carrefour Tool

This module provides the Carrefour and a functional interface.
"""

#!/usr/bin/env python3
"""
Carrefour search tool consumer.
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


class CarrefourTool(BaseToolAsync):
    """
    Tool for searching Carrefour products using Zyte API.
    """

    def __init__(self,
                zyte_api_key: Optional[str] = None,
                base_url: str = None,
                timeout: int = 3600,
                env_file: str = None):
        """
        Initialize the Carrefour search tool.

        Args:
            zyte_api_key: Zyte API key for authentication
            base_url: Base URL for the Carrefour API
            timeout: Request timeout in seconds
            env_file: Path to .env file
        """
        # Get base URL from environment variable if not provided
        if base_url is None:
            base_url = os.environ.get("CARREFOUR_BASE_URL", "http://78.47.100.16:9305")
        
                # Initialize base class (this will load environment variables)
        super().__init__(base_url, timeout, env_file)
        self.zyte_api_key = zyte_api_key or os.getenv('ZYTE_API_KEY')

    async def search(self, query: str, country: str = "france_fr", limit: int = 20, include_details: bool = False, save_to_file: bool = False, **kwargs) -> dict[str, Any]:
        """
        Search for products on Carrefour.
        
        Args:
            query (str): Search query for Carrefour products
            country (str, optional): Country/language code. Defaults to "france_fr".
            limit (int, optional): Maximum number of products to return (1-50). Defaults to 20.
            include_details (bool, optional): Include detailed product information. Defaults to False.
            save_to_file (bool, optional): Save results to JSON file. Defaults to False.
            **kwargs: Additional parameters
            
        Returns:
            dict[str, Any]: Search results from Carrefour
        """
        try:
            params = {
                'query': query,
                'country': country,
                'limit': limit,
                'include_details': include_details,
                'save_to_file': save_to_file
            }

            if self.zyte_api_key:
                params['zyte_api_key'] = self.zyte_api_key

            # Add any additional parameters
            params.update(kwargs)

            response = await self._make_request(
                method="GET",
                endpoint="/search",
                params=params
            )
            
            return response
            
        except Exception as e:
            return {
                'error': f"Carrefour search failed: {str(e)}",
                'query': query
            }
    
    async def check_health(self) -> dict[str, Any]:
        """
        Check if the Carrefour service is available.
        
        Returns:
            dict[str, Any]: Health status
        """
        try:
            response = await self._make_request(
                method="GET",
                endpoint="/"
            )
            return {
                'status': 'healthy',
                'service': 'carrefour',
                'response': response
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'service': 'carrefour',
                'error': str(e)
            }
    
    async def get_health_endpoint(self) -> dict[str, Any]:
        """
        Check the dedicated health endpoint.
        
        Returns:
            dict[str, Any]: Health endpoint response
        """
        try:
            response = await self._make_request(
                method="GET",
                endpoint="/health"
            )
            return response
        except Exception as e:
            return {
                'error': f"Health endpoint failed: {str(e)}"
            }


# Example usage
if __name__ == "__main__":
    tool = CarrefourTool()
    
    try:
        # Check if the API is healthy
        health = tool.check_health()
        print(f"API Health: {health}")
        
        # Check dedicated health endpoint
        health_endpoint = tool.get_health_endpoint()
        print(f"Health Endpoint: {health_endpoint}")
        
        # Perform a search
        result = tool.search("bread")
        print(f"\nSearch results for 'bread':")
        print(result)
        
    except Exception as e:
        print(f"Error: {e}")

# Create a default instance for the functional interface
_default_tool = CarrefourTool()

async def search(query: str, country: str = "france_fr", limit: int = 20, include_details: bool = False, save_to_file: bool = False, **kwargs):
    return await _default_tool.search(query, country=country, limit=limit, include_details=include_details, save_to_file=save_to_file, **kwargs)


# Alias for backward compatibility
Carrefour = CarrefourTool

__all__ = ["search", "CarrefourTool", "Carrefour"]
