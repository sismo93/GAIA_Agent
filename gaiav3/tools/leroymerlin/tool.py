"""
Leroymerlin Tool

This module provides the LeroyMerlin and a functional interface.
"""

#!/usr/bin/env python3
"""
Leroy Merlin search tool consumer.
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


class LeroyMerlinTool(BaseToolAsync):
    """
    Tool for searching Leroy Merlin products using Zyte API.
    """

    def __init__(self,
                zyte_api_key: Optional[str] = None,
                base_url: str = "http://78.47.100.16:9310",
                timeout: int = 3600,
                env_file: str = None):
        """
        Initialize the Leroy Merlin search tool.

        Args:
            zyte_api_key: Zyte API key for authentication
            base_url: Base URL for the Leroy Merlin API
            timeout: Request timeout in seconds
            env_file: Path to .env file
        """
        # Initialize base class (this will load environment variables)
        super().__init__(base_url, timeout, env_file)
        self.zyte_api_key = zyte_api_key or os.getenv('ZYTE_API_KEY')

    async def search(self, query: str, **kwargs) -> dict[str, Any]:
        """
        Search for products on Leroy Merlin.
        
        Args:
            query (str): Search query for Leroy Merlin products
            **kwargs: Additional parameters
            
        Returns:
            dict[str, Any]: Search results from Leroy Merlin
        """
        try:
            params = {
                'query': query,
                'countries': 'France',  # Default to France for faster response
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
                'error': f"Leroy Merlin search failed: {str(e)}",
                'query': query
            }
    
    async def check_health(self) -> dict[str, Any]:
        """
        Check if the Leroy Merlin service is available.
        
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
                'service': 'leroymerlin',
                'response': response
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'service': 'leroymerlin',
                'error': str(e)
            }


# Example usage
if __name__ == "__main__":
    tool = LeroyMerlinTool()
    
    try:
        # Check if the API is healthy
        health = tool.check_health()
        print(f"API Health: {health}")
        
        # Perform a search
        result = tool.search("paint")
        print(f"\nSearch results for 'paint':")
        print(result)
        
    except Exception as e:
        print(f"Error: {e}")

# Create a default instance for the functional interface
_default_tool = LeroyMerlinTool()

async def search(query: str, **kwargs):
    return await _default_tool.search(query, **kwargs)


# Alias for backward compatibility
LeroyMerlin = LeroyMerlinTool

__all__ = ["search", "LeroyMerlinTool", "LeroyMerlin"]
