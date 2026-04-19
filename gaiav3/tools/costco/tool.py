"""
Costco Tool

This module provides the Costco and a functional interface.
"""

#!/usr/bin/env python3
"""
Costco product search tool consumer.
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


class CostcoTool(BaseToolAsync):
    """
    Tool for searching Costco products using the Costco Product Scraper API.
    """

    def __init__(self,
                base_url: str = None,
                timeout: int = 3600,  # Longer timeout as Costco scraping takes time
                scrapingbee_api_key: Optional[str] = None,
                env_file: str = None):
        """
        Initialize the Costco search tool.

        Args:
            base_url: Base URL for the Costco API
            timeout: Request timeout in seconds
            scrapingbee_api_key: API key for ScrapingBee proxy service
            env_file: Path to .env file
        """
        # Get base URL from environment variable if not provided
        if base_url is None:
            base_url = os.environ.get("COSTCO_BASE_URL", "http://78.47.100.16:9291")
        
                # Initialize base class (this will load environment variables)
        super().__init__(base_url, timeout, env_file)

        # Get API key from parameter or environment variable
        self.scrapingbee_api_key = scrapingbee_api_key or os.environ.get("SCRAPINGBEE_API_KEY", "")

    async def search(self,
              query: str,
              scrapingbee_api_key: Optional[str] = None,
              max_pages: int = 3,
              limit: int = 5,
              **kwargs) -> dict[str, Any]:
        """
        Search for products on Costco.

        Args:
            query (str): Search query for Costco products
            scrapingbee_api_key (str, optional): API key for ScrapingBee proxy service (required for backend)
            max_pages (int, optional): Number of search pages to crawl (1-10). Defaults to 3.
            limit (int, optional): Number of products to extract detailed information from (1-50). Defaults to 5.
            **kwargs: Additional search parameters

        Returns:
            dict[str, Any]: Costco product search results
        """
        try:
            # Use provided API key or instance key
            api_key = scrapingbee_api_key or self.scrapingbee_api_key
            if not api_key:
                return {
                    'error': 'ScrapingBee API key is required for Costco search',
                    'query': query
                }

            # Prepare request parameters
            params = {
                "query": query,
                "scrapingbee_api_key": api_key,
                "max_pages": max_pages,
                "limit": limit
            }

            # Add any additional parameters
            params.update(kwargs)

            # Use GET method with URL parameters
            return await self._make_request("GET", "/search", params=params)
            
        except Exception as e:
            return {
                'error': f"Costco search failed: {str(e)}",
                'query': query
            }


# Example usage
if __name__ == "__main__":
    # Create the Costco search tool
    costco_tool = CostcoTool()

    try:
        # Check if the API is healthy
        health = costco_tool.check_health()
        print(f"API Health: {health}")

        # Perform a search
        results = costco_tool.search(
            query="electronics",
            scrapingbee_api_key="TSE8ARRYX0GKML2JSBBSA64TYESFID0HR97ZKIZFVGC034V4NGD3CLICM265SLRRM7C6DBW2ZP0Y2ERR"
        )

        # Print search results
        print(f"\nSearch results for 'electronics':")
        print(f"Query: {results.get('query')}")
        
        # Print products if available
        products = results.get('products', [])
        if products:
            print(f"Products found: {len(products)}")
            
            # Print first few products
            for i, product in enumerate(products[:3]):
                print(f"\nProduct {i+1}:")
                print(f"Title: {product.get('title')}")
                print(f"Price: {product.get('price')}")
                print(f"URL: {product.get('url')}")
        else:
            print("No products found or different response structure")
            print(f"Full response: {results}")

    except Exception as e:
        print(f"Error: {e}")

# Create a default instance for the functional interface
_default_tool = CostcoTool()

async def search(query: str, scrapingbee_api_key: Optional[str] = None, max_pages: int = 3, limit: int = 5, **kwargs):
    return await _default_tool.search(query, scrapingbee_api_key=scrapingbee_api_key, max_pages=max_pages, limit=limit, **kwargs)


# Alias for backward compatibility
Costco = CostcoTool

__all__ = ["search", "CostcoTool", "Costco"]
