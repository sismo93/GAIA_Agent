#!/usr/bin/env python3
"""
Async base class for all search tool consumers.
Uses httpx for true async HTTP operations.
"""

import os
import json
import httpx
import asyncio
import random
from abc import ABC, abstractmethod
from typing import Any, Optional, Union
from pathlib import Path
from dotenv import load_dotenv
import logging

logger = logging.getLogger(__name__)


class BaseToolAsync(ABC):
    """
    Async base class for all search tool consumers.
    
    This abstract class defines the common interface and functionality
    for all search tools that consume API endpoints using async operations.
    """
    
    def __init__(self, base_url: str = None, timeout: int = 3600, env_file: str = None):
        """
        Initialize the async base tool.
        
        Args:
            base_url: Base URL for the API endpoint
            timeout: Request timeout in seconds
            env_file: Path to .env file (default: looks for .env in current and parent directories)
        """
        # Load environment variables from .env file
        self._load_env_vars(env_file)
        
        self.base_url = base_url
        self.timeout = timeout
        
        # Configure httpx client settings for better performance
        self.client_limits = httpx.Limits(
            max_keepalive_connections=50,
            max_connections=100,
            keepalive_expiry=30.0
        )
        # Configure timeouts for slow external APIs
        self.client_timeout = httpx.Timeout(
            timeout,  # Total timeout (default 300s = 5 min)
            connect=60.0,  # Connection timeout increased to 60s for slow services
            read=timeout,  # Read timeout (default 300s)
            write=30.0,  # Write timeout 30s
            pool=timeout  # Pool timeout (default 300s)
        )
    
    def _load_env_vars(self, env_file: str = None):
        """
        Load environment variables from .env file.
        
        Args:
            env_file: Path to .env file
        """
        # Try to load from specified file
        if env_file and Path(env_file).exists():
            load_dotenv(env_file)
            return
        
        # Try to load from .env in current directory
        if Path('.env').exists():
            load_dotenv('.env')
            return
        
        # Try to load from .env in parent directory
        if Path('../.env').exists():
            load_dotenv('../.env')
            return
        
        # Try to load from .env in project root (gaiav3)
        project_root = Path(__file__).parent.parent
        if (project_root / '.env').exists():
            load_dotenv(project_root / '.env')
            return
        
        # Fallback: Try to load from tools directory (this file's directory)
        tools_dir = Path(__file__).parent
        if (tools_dir / '.env').exists():
            load_dotenv(tools_dir / '.env')
    
    async def _make_request_with_retry(self,
                                       method: str,
                                       endpoint: str,
                                       params: Optional[dict[str, Any]] = None,
                                       data: Optional[dict[str, Any]] = None,
                                       headers: Optional[dict[str, str]] = None,
                                       timeout: Optional[int] = None,
                                       max_retries: int = 3) -> dict[str, Any]:
        """
        Make an HTTP request with retry logic and exponential backoff.
        
        Args:
            method: HTTP method
            endpoint: API endpoint
            params: Query parameters
            data: Request body
            headers: HTTP headers
            timeout: Request timeout
            max_retries: Maximum number of retry attempts
            
        Returns:
            JSON response as a dictionary
        """
        last_exception = None
        
        for attempt in range(max_retries):
            try:
                # Add jitter to prevent thundering herd
                if attempt > 0:
                    delay = (2 ** attempt) + random.uniform(0, 1)
                    logger.info(f"Retry attempt {attempt + 1}/{max_retries} after {delay:.1f}s delay")
                    await asyncio.sleep(delay)
                
                return await self._make_request(
                    method=method,
                    endpoint=endpoint,
                    params=params,
                    data=data,
                    headers=headers,
                    timeout=timeout
                )
                
            except Exception as e:
                last_exception = e
                error_str = str(e).lower()
                
                # Don't retry on certain errors
                if "404" in error_str or "unauthorized" in error_str or "forbidden" in error_str:
                    raise
                
                # Log the error
                logger.warning(f"Request failed (attempt {attempt + 1}/{max_retries}): {e}")
                
                # If this was the last attempt, raise the error
                if attempt == max_retries - 1:
                    raise
        
        # Should never reach here, but just in case
        if last_exception:
            raise last_exception
        raise Exception("Unexpected error in retry logic")
    
    async def _make_request(self,
                           method: str,
                           endpoint: str,
                           params: Optional[dict[str, Any]] = None,
                           data: Optional[dict[str, Any]] = None,
                           headers: Optional[dict[str, str]] = None,
                           timeout: Optional[int] = None) -> dict[str, Any]:
        """
        Make an async HTTP request to the API endpoint.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint path
            params: URL parameters for GET requests
            data: JSON data for POST requests
            headers: HTTP headers
            timeout: Custom timeout for this request
            
        Returns:
            JSON response as a dictionary
            
        Raises:
            Exception: If the request fails
        """
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        
        default_headers = {"Content-Type": "application/json"}
        if headers:
            default_headers.update(headers)
        
        # Use custom timeout if provided, otherwise use default
        request_timeout = self.client_timeout if timeout is None else httpx.Timeout(timeout)
        
        try:
            async with httpx.AsyncClient(
                limits=self.client_limits,
                timeout=request_timeout,
                follow_redirects=True
            ) as client:
                
                logger.debug(f"Making async {method} request to {url}")
                
                if method.upper() == "GET":
                    response = await client.get(
                        url,
                        params=params,
                        headers=default_headers
                    )
                elif method.upper() == "POST":
                    response = await client.post(
                        url,
                        params=params,
                        json=data,
                        headers=default_headers
                    )
                else:
                    raise ValueError(f"Unsupported HTTP method: {method}")
                
                response.raise_for_status()
                return response.json()
                
        except httpx.TimeoutException as e:
            # Determine which timeout was hit
            timeout_type = "Request"
            if "connect" in str(e).lower():
                timeout_type = "Connection"
                timeout_val = 60  # Our connect timeout
            else:
                timeout_val = timeout or self.timeout
            error_msg = f"{timeout_type} timeout after {timeout_val}s: {str(e)}"
            logger.error(error_msg)
            raise Exception(error_msg)
        except httpx.HTTPStatusError as e:
            error_msg = f"HTTP error {e.response.status_code}: {str(e)}"
            try:
                error_data = e.response.json()
                error_msg = f"{error_msg}. Response: {json.dumps(error_data)}"
            except:
                error_msg = f"{error_msg}. Response: {e.response.text}"
            logger.error(error_msg)
            raise Exception(error_msg)
        except Exception as e:
            error_msg = f"Request failed: {str(e)}"
            logger.error(error_msg)
            raise Exception(error_msg)
    
    async def make_request(self,
                          method: str,
                          url: str,
                          params: Optional[dict[str, Any]] = None,
                          data: Optional[dict[str, Any]] = None,
                          headers: Optional[dict[str, str]] = None,
                          timeout: Optional[int] = None,
                          use_retry: bool = True) -> dict[str, Any]:
        """
        Public method to make async HTTP requests with optional retry.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            url: Full URL or endpoint path
            params: Query parameters
            data: Request body data
            headers: HTTP headers
            timeout: Request timeout
            use_retry: Whether to use retry logic (default: True)
            
        Returns:
            JSON response as a dictionary
        """
        # If url looks like a full URL, use it directly
        if url.startswith('http://') or url.startswith('https://'):
            # For full URLs, we need to make the request directly
            default_headers = {"Content-Type": "application/json"}
            if headers:
                default_headers.update(headers)
            
            request_timeout = self.client_timeout if timeout is None else httpx.Timeout(timeout)
            
            async with httpx.AsyncClient(
                limits=self.client_limits,
                timeout=request_timeout,
                follow_redirects=True
            ) as client:
                
                if method.upper() == "GET":
                    response = await client.get(url, params=params, headers=default_headers)
                elif method.upper() == "POST":
                    response = await client.post(url, params=params, json=data, headers=default_headers)
                else:
                    raise ValueError(f"Unsupported HTTP method: {method}")
                
                response.raise_for_status()
                return response.json()
        else:
            # Otherwise treat as endpoint and use base URL with retry
            if use_retry:
                return await self._make_request_with_retry(method, url, params, data, headers, timeout)
            else:
                return await self._make_request(method, url, params, data, headers, timeout)
    
    @abstractmethod
    async def search(self, query: str, **kwargs) -> dict[str, Any]:
        """
        Abstract method that must be implemented by all tools.
        
        Args:
            query: Search query
            **kwargs: Additional search parameters
            
        Returns:
            Search results as a dictionary
        """
        pass