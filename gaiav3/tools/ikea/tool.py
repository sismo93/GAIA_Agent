"""
Ikea Tool

This module provides the Ikea and a functional interface.
"""

#!/usr/bin/env python3
"""
IKEA search tool consumer.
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


class IkeaTool(BaseToolAsync):
    """
    Tool for searching IKEA products using Zyte API.
    """

    def __init__(self,
                zyte_api_key: Optional[str] = None,
                base_url: str = None,
                timeout: int = 3600,
                env_file: str = None):
        """
        Initialize the IKEA search tool.

        Args:
            zyte_api_key: Zyte API key for authentication
            base_url: Base URL for the IKEA API
            timeout: Request timeout in seconds
            env_file: Path to .env file
        """
        # Get base URL from environment variable if not provided
        if base_url is None:
            base_url = os.environ.get("IKEA_BASE_URL", "http://78.47.100.16:9304")
        
                # Initialize base class (this will load environment variables)
        super().__init__(base_url, timeout, env_file)
        self.zyte_api_key = zyte_api_key or os.getenv('ZYTE_API_KEY')

    async def search(self, query: str, country: str = "germany_de", limit: int = 20, include_details: bool = False, save_to_file: bool = False, zyte_api_key: Optional[str] = None, **kwargs) -> dict[str, Any]:
        """
        Search for products on IKEA.
        
        Args:
            query (str): Search query for IKEA products
            country (str, optional): Country/language code. Defaults to "germany_de".
            limit (int, optional): Maximum number of products to return (1-50). Defaults to 20.
            include_details (bool, optional): Include detailed product information (limited to first 10 products). Defaults to False.
            save_to_file (bool, optional): Save results to timestamped JSON file. Defaults to False.
            zyte_api_key (str, optional): Optional Zyte API key
            **kwargs: Additional parameters
            
        Returns:
            dict[str, Any]: Search results from IKEA
        """
        try:
            # Use provided API key or instance key
            api_key = zyte_api_key or self.zyte_api_key
            
            params = {
                'query': query,
                'country': country,
                'limit': limit,
                'include_details': include_details,
                'save_to_file': save_to_file
            }

            if api_key:
                params['zyte_api_key'] = api_key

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
                'error': f"IKEA search failed: {str(e)}",
                'query': query
            }
    
    async def check_health(self) -> dict[str, Any]:
        """
        Check if the IKEA service is available.
        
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
                'service': 'ikea',
                'response': response
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'service': 'ikea',
                'error': str(e)
            }


# Example usage
if __name__ == "__main__":
    tool = IkeaTool()
    
    try:
        # Check if the API is healthy
        health = tool.check_health()
        print(f"API Health: {health}")
        
        # Perform a search
        result = tool.search("chair")
        print(f"\nSearch results for 'chair':")
        print(result)
        
    except Exception as e:
        print(f"Error: {e}")

# Create a default instance for the functional interface
_default_tool = IkeaTool()

async def search(query: str, country: str = "germany_de", limit: int = 20, include_details: bool = False, save_to_file: bool = False, zyte_api_key: Optional[str] = None, **kwargs):
    return await _default_tool.search(query, country=country, limit=limit, include_details=include_details, save_to_file=save_to_file, zyte_api_key=zyte_api_key, **kwargs)


# Alias for backward compatibility
Ikea = IkeaTool

__all__ = ["search", "IkeaTool", "Ikea"]
