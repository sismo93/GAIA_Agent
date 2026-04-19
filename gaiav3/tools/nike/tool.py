"""
Nike Tool

This module provides the Nike and a functional interface.
"""

import os
import requests
from typing import Any, Optional
from ..base_tool_async import BaseToolAsync


class NikeTool(BaseToolAsync):
    """
    Tool for searching Nike products using Zyte API.
    """
    
    def __init__(self, zyte_api_key: Optional[str] = None):
        super().__init__("nike")
        self.base_url = os.environ.get("NIKE_BASE_URL", "http://78.47.100.16:9296")
        self.zyte_api_key = zyte_api_key or os.getenv('ZYTE_API_KEY')
    
    async def search(self, 
               query: str, 
               countries: str = "all", 
               k_limit: int = 5, 
               save_to_file: bool = False, 
               zyte_api_key: Optional[str] = None, 
               **kwargs) -> dict[str, Any]:
        """
        Search for products on Nike.
        
        Args:
            query (str): Search query for Nike products
            countries (str, optional): Comma-separated region codes or 'all'. Defaults to "all".
            k_limit (int, optional): Number of detailed products to extract per region (1-20). Defaults to 5.
            save_to_file (bool, optional): Save results to JSON file. Defaults to False.
            zyte_api_key (str, optional): Zyte API key (overrides instance key). Defaults to None.
            **kwargs: Additional parameters
            
        Returns:
            dict[str, Any]: Search results from Nike
        """
        try:
            # Use provided API key or instance key
            api_key = zyte_api_key or self.zyte_api_key
            if not api_key:
                return {
                    'error': 'Zyte API key is required for Nike search',
                    'query': query
                }
            
            params = {
                'query': query,
                'countries': countries,
                'k_limit': k_limit,
                'save_to_file': save_to_file,
                'zyte_api_key': api_key
            }

            # Add any additional parameters
            params.update(kwargs)

            response = self.make_request(
                method='GET',
                url=f"{self.base_url}/search",
                params=params
            )
            
            return response
            
        except Exception as e:
            return {
                'error': f"Nike search failed: {str(e)}",
                'query': query
            }
    
    async def check_health(self) -> dict[str, Any]:
        """
        Check if the Nike service is available.
        
        Returns:
            dict[str, Any]: Health status
        """
        try:
            response = self.make_request(
                method='GET',
                url=self.base_url
            )
            return {
                'status': 'healthy',
                'service': 'nike',
                'response': response
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'service': 'nike',
                'error': str(e)
            }


# Example usage
if __name__ == "__main__":
    tool = NikeTool()
    result = tool.search("running shoes")
    print(result)

# Create a default instance for the functional interface
_default_tool = NikeTool()

async def search(query: str, 
               countries: str = "all", 
               k_limit: int = 5, 
               save_to_file: bool = False, 
               zyte_api_key: Optional[str] = None, 
               **kwargs):
    return await _default_tool.search(
        query=query, 
        countries=countries, 
        k_limit=k_limit, 
        save_to_file=save_to_file, 
        zyte_api_key=zyte_api_key, 
        **kwargs
    )


# Alias for backward compatibility
Nike = NikeTool

__all__ = ["search", "NikeTool", "Nike"]
