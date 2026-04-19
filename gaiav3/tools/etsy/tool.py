"""
Etsy Tool

This module provides the Etsy and a functional interface.
"""

import os
import requests
from typing import Any, Optional
from ..base_tool_async import BaseToolAsync


class EtsyTool(BaseToolAsync):
    """
    Tool for searching Etsy products using Zyte API.
    """
    
    def __init__(self, base_url: str = None, timeout: int = 3600, zyte_api_key: Optional[str] = None, env_file: str = None):
        # Get base URL from environment variable if not provided
        if base_url is None:
            base_url = os.environ.get("ETSY_BASE_URL", "http://78.47.100.16:9292")
        
        # Initialize base class (this will load environment variables)
        super().__init__(base_url, timeout, env_file)
        self.zyte_api_key = zyte_api_key or os.getenv('ZYTE_API_KEY')
    
    async def search(self, query: str, countries: str = "all", k_limit: int = 5, zyte_api_key: Optional[str] = None, **kwargs) -> dict[str, Any]:
        """
        Search for products on Etsy.
        
        Args:
            query (str): Search query for Etsy products
            countries (str, optional): Comma-separated list of country names or 'all' for global search. Defaults to "all".
                                     Allowed values: USA, UK, Germany, France, Spain, Italy, Canada, Australia, all
            k_limit (int, optional): Maximum number of detailed products to fetch per country (1-20). Defaults to 5.
            zyte_api_key (str, optional): Zyte API key for web scraping authentication (required for backend)
            **kwargs: Additional parameters
            
        Returns:
            dict[str, Any]: Search results from Etsy
        """
        try:
            # Use provided API key or instance key
            api_key = zyte_api_key or self.zyte_api_key
            if not api_key:
                return {
                    'error': 'Zyte API key is required for Etsy search',
                    'query': query
                }

            params = {
                'query': query,
                'countries': countries,
                'k_limit': k_limit,
                'zyte_api_key': api_key
            }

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
                'error': f"Etsy search failed: {str(e)}",
                'query': query
            }
    
    async def check_health(self) -> dict[str, Any]:
        """
        Check if the Etsy service is available.
        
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
                'service': 'etsy',
                'response': response
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'service': 'etsy',
                'error': str(e)
            }


# Example usage
if __name__ == "__main__":
    tool = EtsyTool()
    result = tool.search("handmade jewelry")
    print(result)

# Create a default instance for the functional interface
_default_tool = EtsyTool()

async def search(query: str, countries: str = "all", k_limit: int = 5, zyte_api_key: Optional[str] = None, **kwargs):
    return await _default_tool.search(query, countries=countries, k_limit=k_limit, zyte_api_key=zyte_api_key, **kwargs)


# Alias for backward compatibility
Etsy = EtsyTool

__all__ = ["search", "EtsyTool", "Etsy"]
