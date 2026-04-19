"""
Home_depot Tool

This module provides the HomeDepot and a functional interface.
"""

import os
import requests
from typing import Any, Optional
from ..base_tool_async import BaseToolAsync


class HomeDepotTool(BaseToolAsync):
    """
    Tool for searching Home Depot products using Zyte API.
    """
    
    def __init__(self, base_url: str = None, timeout: int = 3600, zyte_api_key: Optional[str] = None, env_file: str = None):
        # Get base URL from environment variable if not provided
        if base_url is None:
            base_url = os.environ.get("HOME_DEPOT_BASE_URL", "http://78.47.100.16:9293")
        
        # Initialize base class (this will load environment variables)
        super().__init__(base_url, timeout, env_file)
        self.zyte_api_key = zyte_api_key or os.getenv('ZYTE_API_KEY')
    
    async def search(self, query: str, zyte_api_key: Optional[str] = None, limit: int = 5, **kwargs) -> dict[str, Any]:
        """
        Search for products on Home Depot.
        
        Args:
            query (str): Search query for Home Depot products (min 2 characters)
            zyte_api_key (str, optional): Zyte API key for web scraping (required for backend)
            limit (int, optional): Number of products to extract detailed information for (1-10). Defaults to 5.
            **kwargs: Additional parameters
            
        Returns:
            dict[str, Any]: Search results from Home Depot
        """
        try:
            # Validate query length
            if len(query) < 2:
                return {
                    'error': 'Query must be at least 2 characters long',
                    'query': query
                }
            
            # Use provided API key or instance key
            api_key = zyte_api_key or self.zyte_api_key
            if not api_key:
                return {
                    'error': 'Zyte API key is required for Home Depot search',
                    'query': query
                }
            
            params = {
                'query': query,
                'zyte_api_key': api_key,
                'limit': limit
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
                'error': f"Home Depot search failed: {str(e)}",
                'query': query
            }
    
    async def check_health(self) -> dict[str, Any]:
        """
        Check if the Home Depot service is available.
        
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
                'service': 'home_depot',
                'response': response
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'service': 'home_depot',
                'error': str(e)
            }


# Example usage
if __name__ == "__main__":
    tool = HomeDepotTool()
    result = tool.search("hammer")
    print(result)

# Create a default instance for the functional interface
_default_tool = HomeDepotTool()

async def search(query: str, zyte_api_key: Optional[str] = None, limit: int = 5, **kwargs):
    return await _default_tool.search(query, zyte_api_key=zyte_api_key, limit=limit, **kwargs)


# Alias for backward compatibility
HomeDepot = HomeDepotTool

__all__ = ["search", "HomeDepotTool", "HomeDepot"]
