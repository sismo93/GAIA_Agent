"""
Wikipedia Tool

Async interface to the Wikipedia backend service.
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


class WikipediaTool(BaseToolAsync):
    """
    Tool for searching Wikipedia pages via the backend Wikipedia service
    that routes requests through Zyte proxies.
    """

    def __init__(self,
                 base_url: str = None,
                 timeout: int = 3600,
                 zyte_api_key: Optional[str] = None,
                 env_file: str = None):
        # Get base URL from environment variable if not provided
        if base_url is None:
            base_url = os.environ.get("WIKIPEDIA_BASE_URL", "http://78.47.100.16:9312")

        # Initialize base class (loads env as well)
        super().__init__(base_url, timeout, env_file)

        # Zyte key may be provided here, or per-call
        self.zyte_api_key = zyte_api_key or os.environ.get("ZYTE_API_KEY", "")

    async def search(self,
                     query: str,
                     lang: str = "en",
                     limit: int = 10,
                     zyte_api_key: Optional[str] = None,
                     **kwargs) -> dict[str, Any]:
        """
        Search Wikipedia pages.

        Args:
            query: Terms to search on Wikipedia
            lang: Language (ISO 639-1), e.g., en, es, fr, de
            limit: Number of results to return (1-50)
            zyte_api_key: Zyte Extract API key (overrides instance key)
            **kwargs: Additional parameters forwarded to backend

        Returns:
            Normalized search results
        """
        params = {
            "query": query,
            "lang": lang,
            "limit": limit,
        }

        # Prefer per-call key; else instance key
        api_key = zyte_api_key or self.zyte_api_key
        if api_key:
            params["zyte_api_key"] = api_key

        # Add any additional parameters
        params.update(kwargs)

        # Backend endpoint path mirrors other tools: namespaced under /wikipedia
        return await self._make_request("GET", "/wikipedia/search", params=params)


# Default instance and functional interface
_default_tool = WikipediaTool()

async def search(query: str, **kwargs):
    return await _default_tool.search(query, **kwargs)


# Alias for backward compatibility
Wikipedia = WikipediaTool

__all__ = ["search", "WikipediaTool", "Wikipedia"]
