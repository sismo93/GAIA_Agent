"""
Louisvuitton Tool

This module provides the LouisVuitton and a functional interface.
"""

#!/usr/bin/env python3
"""
Louis Vuitton search tool consumer.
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


class LouisVuittonTool(BaseToolAsync):
    """
    Tool for searching Louis Vuitton products using Zyte API.
    """

    def __init__(self,
                zyte_api_key: Optional[str] = None,
                base_url: str = None,
                timeout: int = 3600,
                env_file: str = None):
        """
        Initialize the Louis Vuitton search tool.

        Args:
            zyte_api_key: Zyte API key for authentication
            base_url: Base URL for the Louis Vuitton API
            timeout: Request timeout in seconds
            env_file: Path to .env file
        """
        # Get base URL from environment variable if not provided
        if base_url is None:
            base_url = os.environ.get("LOUISVUITTON_BASE_URL", "http://78.47.100.16:9311")
        
                # Initialize base class (this will load environment variables)
        super().__init__(base_url, timeout, env_file)
        self.zyte_api_key = zyte_api_key or os.getenv('ZYTE_API_KEY')

    async def search(self, query: str, **kwargs) -> dict[str, Any]:
        """
        Search for products on Louis Vuitton.
        
        Args:
            query (str): Search query for Louis Vuitton products
            **kwargs: Additional parameters
            
        Returns:
            dict[str, Any]: Search results from Louis Vuitton
        """
        try:
            params = {
                'query': query,
                'countries': 'United States',  # Default to US for faster response
                'limit': 5  # Limit to 5 products for faster response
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
                'error': f"Louis Vuitton search failed: {str(e)}",
                'query': query
            }
    
    async def check_health(self) -> dict[str, Any]:
        """
        Check if the Louis Vuitton service is available.
        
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
                'service': 'louisvuitton',
                'response': response
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'service': 'louisvuitton',
                'error': str(e)
            }


# Example usage
if __name__ == "__main__":
    tool = LouisVuittonTool()
    
    try:
        # Check if the API is healthy
        health = tool.check_health()
        print(f"API Health: {health}")
        
        # Perform a search
        result = tool.search("bag")
        print(f"\nSearch results for 'bag':")
        print(result)
        
    except Exception as e:
        print(f"Error: {e}")

# Create a default instance for the functional interface
_default_tool = LouisVuittonTool()

async def search(query: str, **kwargs):
    return await _default_tool.search(query, **kwargs)


# Alias for backward compatibility
LouisVuitton = LouisVuittonTool

__all__ = ["search", "LouisVuittonTool", "LouisVuitton"]
