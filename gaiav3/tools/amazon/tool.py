"""
Amazon Search Tool

Async tool for searching products on Amazon using the dedicated Amazon microservice.
"""

#!/usr/bin/env python3

import os
from typing import Any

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


class AmazonTool(BaseToolAsync):
    """
    Tool for searching Amazon products via our FastAPI microservice.
    """

    def __init__(self,
                 base_url: str = None,
                 timeout: int = 3600,
                 env_file: str = None):
        """
        Initialize the Amazon search tool.

        Args:
            base_url: Base URL for the Amazon API service
            timeout: Request timeout in seconds
            env_file: Path to .env file
        """
        # Get base URL from environment variable if not provided
        if base_url is None:
            base_url = os.environ.get("AMAZON_BASE_URL", "http://78.47.100.16:9280")

        # Initialize base class (loads env and sets client)
        super().__init__(base_url, timeout, env_file)

    async def search(self, query: str, max_results: int = 10, stats_threshold: float = 1.0, **kwargs) -> dict[str, Any]:
        """
        Search for products on Amazon.

        Args:
            query (str): Search query for Amazon products
            max_results (int): Maximum number of product pages to scrape
            stats_threshold (float): Probability threshold for filtering high-quality results
            **kwargs: Additional parameters (e.g., price filters)

        Returns:
            dict[str, Any]: Search results from Amazon microservice
        """
        try:
            # Prepare query params for GET /search
            params = {
                "query": query,
                "max_results": max_results,
                "stats_threshold": stats_threshold,
            }

            # Merge any additional filters/params
            params.update(kwargs)

            # Automatically inject proxy parameters (e.g., zyte_api_key) from config/env
            params = inject_proxy_params('amazon', params)

            # zyte_api_key is optional for the service; proceed even if not present

            # GET to /search endpoint on the microservice
            response = await self._make_request_with_retry(
                method="GET",
                endpoint="/search",
                params=params
            )

            return response

        except Exception as e:
            return {
                'error': f"Amazon search failed: {str(e)}",
                'query': query
            }

    async def check_health(self) -> dict[str, Any]:
        """
        Check if the Amazon service is available.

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
                'service': 'amazon',
                'response': response
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'service': 'amazon',
                'error': str(e)
            }


# Create a default instance for the functional interface
_default_tool = AmazonTool()

async def search(query: str, max_results: int = 10, stats_threshold: float = 1.0, **kwargs):
    return await _default_tool.search(query, max_results=max_results, stats_threshold=stats_threshold, **kwargs)


# Alias for backward compatibility
Amazon = AmazonTool

__all__ = ["search", "AmazonTool", "Amazon"]
