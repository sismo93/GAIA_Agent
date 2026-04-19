"""
Walmart Tool

This module provides the Walmart and a functional interface.
"""

#!/usr/bin/env python3
"""
Walmart search tool consumer.
"""

import os
from typing import Any, Optional

try:
    # When imported as a module
    from ..base_tool_async import BaseToolAsync
    from ..proxy_config import inject_proxy_params
except ImportError:
    # When run directly
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(__file__)))
    from base_tool_async import BaseToolAsync
    from proxy_config import inject_proxy_params


class WalmartTool(BaseToolAsync):
    """
    Tool for searching Walmart products using FastAPI.
    """

    def __init__(self,
                base_url: str = None,
                timeout: int = 3600,
                env_file: str = None):
        """
        Initialize the Walmart search tool.

        Args:
            base_url: Base URL for the Walmart API
            timeout: Request timeout in seconds
            env_file: Path to .env file
        """
        # Get base URL from environment variable if not provided
        if base_url is None:
            base_url = os.environ.get("WALMART_BASE_URL", "http://78.47.100.16:9299")
        
                # Initialize base class (this will load environment variables)
        super().__init__(base_url, timeout, env_file)

    async def search(self, query: str, max_results: int = 5, **kwargs) -> dict[str, Any]:
        """
        Search for products on Walmart.
        
        Args:
            query (str): Search query for Walmart products
            max_results (int): Maximum number of products to return (1-20)
            **kwargs: Additional parameters
            
        Returns:
            dict[str, Any]: Search results from Walmart
        """
        try:
            # Prepare request data
            data = {
                "query": query,
                "max_results": max_results
            }
            
            # Add any additional parameters
            data.update(kwargs)
            
            # Automatically inject proxy parameters from config
            data = inject_proxy_params('walmart', data)
            
            # Check if proxy key was successfully injected
            if 'zyte_api_key' not in data or not data['zyte_api_key']:
                return {
                    'error': "ZYTE_API_KEY not found in environment variables",
                    'query': query
                }
            
            # Use POST method with JSON body and retry logic
            response = await self._make_request_with_retry(
                method="POST",
                endpoint="/search/concurrent",
                data=data
            )
            
            return response
            
        except Exception as e:
            return {
                'error': f"Walmart search failed: {str(e)}",
                'query': query
            }
    
    async def check_health(self) -> dict[str, Any]:
        """
        Check if the Walmart service is available.
        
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
                'service': 'walmart',
                'response': response
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'service': 'walmart',
                'error': str(e)
            }


# Example usage
if __name__ == "__main__":
    tool = WalmartTool()
    
    try:
        # Check if the API is healthy
        health = tool.check_health()
        print(f"API Health: {health}")
        
        # Perform a search
        result = tool.search("groceries")
        print(f"\nSearch results for 'groceries':")
        print(result)
        
    except Exception as e:
        print(f"Error: {e}")

# Create a default instance for the functional interface
_default_tool = WalmartTool()

async def search(query: str, max_results: int = 5, **kwargs):
    return await _default_tool.search(query, max_results=max_results, **kwargs)


# Alias for backward compatibility
Walmart = WalmartTool

__all__ = ["search", "WalmartTool", "Walmart"]
