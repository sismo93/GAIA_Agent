"""
Hm Tool

This module provides the HM and a functional interface.
"""

#!/usr/bin/env python3
"""
H&M search tool consumer.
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


class HMTool(BaseToolAsync):
    """
    Tool for searching H&M products using Zyte API.
    """

    def __init__(self,
                zyte_api_key: Optional[str] = None,
                base_url: str = None,
                timeout: int = 3600,
                env_file: str = None):
        """
        Initialize the H&M search tool.

        Args:
            zyte_api_key: Zyte API key for authentication
            base_url: Base URL for the H&M API
            timeout: Request timeout in seconds
            env_file: Path to .env file
        """
        # Get base URL from environment variable if not provided
        if base_url is None:
            base_url = os.environ.get("HM_BASE_URL", "http://78.47.100.16:9302")
        
                # Initialize base class (this will load environment variables)
        super().__init__(base_url, timeout, env_file)
        self.zyte_api_key = zyte_api_key or os.getenv('ZYTE_API_KEY')

    async def search(self, 
               query: str, 
               countries: str = "UK", 
               departments: str = "ladies_all", 
               pages: int = 1, 
               k_limit: int = 50, 
               include_details: bool = False, 
               save_to_file: bool = False, 
               zyte_api_key: Optional[str] = None, 
               **kwargs) -> dict[str, Any]:
        """
        Search for products on H&M.
        
        Args:
            query (str): Search query for H&M products
            countries (str, optional): Comma-separated country codes or 'all' for global search. Defaults to "UK".
            departments (str, optional): Comma-separated H&M department codes or 'all'. Defaults to "ladies_all".
            pages (int, optional): Number of pages to scrape per department (1-5). Defaults to 1.
            k_limit (int, optional): Maximum number of products to return (1-200). Defaults to 50.
            include_details (bool, optional): Include detailed product information (limited to first 10 products). Defaults to False.
            save_to_file (bool, optional): Save results to timestamped JSON file. Defaults to False.
            zyte_api_key (str, optional): Optional Zyte API key (uses default if not provided)
            **kwargs: Additional parameters
            
        Returns:
            dict[str, Any]: Search results from H&M
        """
        try:
            # Use provided API key or instance key
            api_key = zyte_api_key or self.zyte_api_key
            
            params = {
                'query': query,
                'countries': countries,
                'departments': departments,
                'pages': pages,
                'k_limit': k_limit,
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
                'error': f"H&M search failed: {str(e)}",
                'query': query
            }
    
    async def check_health(self) -> dict[str, Any]:
        """
        Check if the H&M service is available.
        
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
                'service': 'hm',
                'response': response
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'service': 'hm',
                'error': str(e)
            }
    
    async def get_health_endpoint(self) -> dict[str, Any]:
        """
        Check the dedicated health endpoint.
        
        Returns:
            dict[str, Any]: Health endpoint response
        """
        try:
            response = await self._make_request(
                method="GET",
                endpoint="/health"
            )
            return response
        except Exception as e:
            return {
                'error': f"Health endpoint failed: {str(e)}"
            }


# Example usage
if __name__ == "__main__":
    tool = HMTool()
    
    try:
        # Check if the API is healthy
        health = tool.check_health()
        print(f"API Health: {health}")
        
        # Check dedicated health endpoint
        health_endpoint = tool.get_health_endpoint()
        print(f"Health Endpoint: {health_endpoint}")
        
        # Perform a search
        result = tool.search("fashion", countries="🇬🇧 United Kingdom")
        print(f"\nSearch results for 'fashion':")
        print(result)
        
    except Exception as e:
        print(f"Error: {e}")

# Create a default instance for the functional interface
_default_tool = HMTool()

async def search(query: str, 
               countries: str = "UK", 
               departments: str = "ladies_all", 
               pages: int = 1, 
               k_limit: int = 50, 
               include_details: bool = False, 
               save_to_file: bool = False, 
               zyte_api_key: Optional[str] = None, 
               **kwargs):
    return await _default_tool.search(
        query=query,
        countries=countries,
        departments=departments,
        pages=pages,
        k_limit=k_limit,
        include_details=include_details,
        save_to_file=save_to_file,
        zyte_api_key=zyte_api_key,
        **kwargs
    )


# Alias for backward compatibility
HM = HMTool

__all__ = ["search", "HMTool", "HM"]
