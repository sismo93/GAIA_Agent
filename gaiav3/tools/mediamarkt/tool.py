"""
Mediamarkt Tool

This module provides the MediaMarkt and a functional interface.
"""

#!/usr/bin/env python3
"""
MediaMarkt search tool consumer.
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


class MediaMarktTool(BaseToolAsync):
    """
    Tool for searching MediaMarkt products using Zyte API.
    """

    def __init__(self,
                zyte_api_key: Optional[str] = None,
                base_url: str = "http://78.47.100.16:9308",
                timeout: int = 3600,
                env_file: str = None):
        """
        Initialize the MediaMarkt search tool.

        Args:
            zyte_api_key: Zyte API key for authentication
            base_url: Base URL for the MediaMarkt API
            timeout: Request timeout in seconds
            env_file: Path to .env file
        """
        # Initialize base class (this will load environment variables)
        super().__init__(base_url, timeout, env_file)
        self.zyte_api_key = zyte_api_key or os.getenv('ZYTE_API_KEY')

    async def search(self, 
               query: str, 
               countries: str = "all", 
               limit: int = 10, 
               include_details: bool = False, 
               save_to_file: bool = False, 
               zyte_api_key: Optional[str] = None, 
               **kwargs) -> dict[str, Any]:
        """
        Search for products on MediaMarkt.
        
        Args:
            query (str): Search query for MediaMarkt products
            countries (str, optional): Comma-separated country codes or 'all'. Defaults to "all".
            limit (int, optional): Maximum number of products to return per country (1-50). Defaults to 10.
            include_details (bool, optional): Whether to fetch detailed product specifications. Defaults to False.
            save_to_file (bool, optional): Whether to save results to JSON file. Defaults to False.
            zyte_api_key (str, optional): Zyte API key (overrides instance key). Defaults to None.
            **kwargs: Additional parameters
            
        Returns:
            dict[str, Any]: Search results from MediaMarkt
        """
        try:
            # Use provided API key or instance key
            api_key = zyte_api_key or self.zyte_api_key
            if not api_key:
                return {
                    'error': 'Zyte API key is required for MediaMarkt search',
                    'query': query
                }
            
            params = {
                'query': query,
                'countries': countries,
                'limit': limit,
                'include_details': include_details,
                'save_to_file': save_to_file,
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
                'error': f"MediaMarkt search failed: {str(e)}",
                'query': query
            }
    
    async def check_health(self) -> dict[str, Any]:
        """
        Check if the MediaMarkt service is available.
        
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
                'service': 'mediamarkt',
                'response': response
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'service': 'mediamarkt',
                'error': str(e)
            }


# Example usage
if __name__ == "__main__":
    tool = MediaMarktTool()
    
    try:
        # Check if the API is healthy
        health = tool.check_health()
        print(f"API Health: {health}")
        
        # Perform a search
        result = tool.search("phone")
        print(f"\nSearch results for 'phone':")
        print(result)
        
    except Exception as e:
        print(f"Error: {e}")

# Create a default instance for the functional interface
_default_tool = MediaMarktTool()

async def search(query: str, 
               countries: str = "all", 
               limit: int = 10, 
               include_details: bool = False, 
               save_to_file: bool = False, 
               zyte_api_key: Optional[str] = None, 
               **kwargs):
    return await _default_tool.search(
        query=query, 
        countries=countries, 
        limit=limit, 
        include_details=include_details,
        save_to_file=save_to_file,
        zyte_api_key=zyte_api_key, 
        **kwargs
    )


# Alias for backward compatibility
MediaMarkt = MediaMarktTool

__all__ = ["search", "MediaMarktTool", "MediaMarkt"]
