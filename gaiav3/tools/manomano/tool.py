"""
Manomano Tool

This module provides the ManoMano and a functional interface.
"""

#!/usr/bin/env python3
"""
ManoMano search tool consumer.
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


class ManoManoTool(BaseToolAsync):
    """
    Tool for searching ManoMano products using Zyte API.
    """

    def __init__(self,
                zyte_api_key: Optional[str] = None,
                base_url: str = None,
                timeout: int = 3600,
                env_file: str = None):
        """
        Initialize the ManoMano search tool.

        Args:
            zyte_api_key: Zyte API key for authentication
            base_url: Base URL for the ManoMano API
            timeout: Request timeout in seconds
            env_file: Path to .env file
        """
        # Get base URL from environment variable if not provided
        if base_url is None:
            base_url = os.environ.get("MANOMANO_BASE_URL", "http://78.47.100.16:9309")
        
                # Initialize base class (this will load environment variables)
        super().__init__(base_url, timeout, env_file)
        self.zyte_api_key = zyte_api_key or os.getenv('ZYTE_API_KEY')

    async def search(self, query: str, **kwargs) -> dict[str, Any]:
        """
        Search for products on ManoMano.
        
        Args:
            query (str): Search query for ManoMano products
            **kwargs: Additional parameters
            
        Returns:
            dict[str, Any]: Search results from ManoMano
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
                'error': f"ManoMano search failed: {str(e)}",
                'query': query
            }
    
    async def check_health(self) -> dict[str, Any]:
        """
        Check if the ManoMano service is available.
        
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
                'service': 'manomano',
                'response': response
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'service': 'manomano',
                'error': str(e)
            }


# Example usage
if __name__ == "__main__":
    tool = ManoManoTool()
    
    try:
        # Check if the API is healthy
        health = tool.check_health()
        print(f"API Health: {health}")
        
        # Perform a search
        result = tool.search("tools")
        print(f"\nSearch results for 'tools':")
        print(result)
        
    except Exception as e:
        print(f"Error: {e}")

# Create a default instance for the functional interface
_default_tool = ManoManoTool()

async def search(query: str, **kwargs):
    return await _default_tool.search(query, **kwargs)


# Alias for backward compatibility
ManoMano = ManoManoTool

__all__ = ["search", "ManoManoTool", "ManoMano"]
