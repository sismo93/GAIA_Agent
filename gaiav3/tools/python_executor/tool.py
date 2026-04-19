"""
Python Executor Tool

Async tool for executing Python code using the dedicated Python Executor microservice.
"""

import os
from typing import Any, Optional, Dict, List

try:
    # When imported as a module
    from ..base_tool_async import BaseToolAsync
    from ..proxy_config import inject_proxy_params
except ImportError:
    # When run directly
    import sys
    sys.path.append(os.path.dirname(os.path.dirname(__file__)))
    from base_tool_async import BaseToolAsync
    from proxy_config import inject_proxy_params


class PythonExecutorTool(BaseToolAsync):
    """
    Tool for executing Python code via our FastAPI microservice.
    """

    def __init__(self,
                 base_url: str = None,
                 timeout: int = 300,
                 env_file: str = None):
        """
        Initialize the Python Executor tool.

        Args:
            base_url: Base URL for the Python Executor API service
            timeout: Request timeout in seconds (default 300 for long-running code)
            env_file: Path to .env file
        """
        # Get base URL from environment variable if not provided
        if base_url is None:
            base_url = os.environ.get("PYTHON_EXECUTOR_BASE_URL", "http://78.47.100.16:9313")

        # Initialize base class (loads env and sets client)
        super().__init__(base_url, timeout, env_file)

    async def search(self, query: str, **kwargs) -> dict[str, Any]:
        """
        Alias for execute method to satisfy BaseToolAsync interface.
        
        Args:
            query (str): Python code to execute
            **kwargs: Additional parameters
            
        Returns:
            dict[str, Any]: Execution results
        """
        # Map search to execute for compatibility
        return await self.execute(code=query, **kwargs)

    async def execute(self, 
                     code: str, 
                     timeout: int = 30,
                     return_plots: bool = True,
                     capture_variables: bool = True,
                     **kwargs) -> dict[str, Any]:
        """
        Execute Python code with full feature support.

        Args:
            code (str): Python code to execute
            timeout (int): Execution timeout in seconds (default 30)
            return_plots (bool): Return matplotlib plots as base64 images (default True)
            capture_variables (bool): Capture and return final variable states (default True)
            **kwargs: Additional parameters

        Returns:
            dict[str, Any]: Execution results including output, plots, variables, and errors
        """
        try:
            # Prepare request body for POST /execute
            payload = {
                "code": code,
                "timeout": timeout,
                "return_plots": return_plots,
                "capture_variables": capture_variables,
            }

            # Merge any additional parameters
            payload.update(kwargs)

            # POST to /execute endpoint on the microservice
            response = await self._make_request_with_retry(
                method="POST",
                endpoint="/execute",
                json=payload
            )

            return response

        except Exception as e:
            return {
                'status': 'error',
                'error': f"Python execution failed: {str(e)}",
                'code': code
            }

    async def execute_simple(self, code: str, **kwargs) -> dict[str, Any]:
        """
        Simple execution endpoint for quick calculations.

        Args:
            code (str): Python code to execute
            **kwargs: Additional parameters

        Returns:
            dict[str, Any]: Simple execution results
        """
        try:
            # Prepare request body for POST /execute/simple
            payload = {
                "code": code,
            }

            # Merge any additional parameters
            payload.update(kwargs)

            # POST to /execute/simple endpoint on the microservice
            response = await self._make_request_with_retry(
                method="POST",
                endpoint="/execute/simple",
                json=payload
            )

            return response

        except Exception as e:
            return {
                'status': 'error',
                'error': f"Simple execution failed: {str(e)}",
                'code': code
            }

    async def get_examples(self) -> dict[str, Any]:
        """
        Get example code snippets.

        Returns:
            dict[str, Any]: Collection of code examples
        """
        try:
            # GET to /examples endpoint on the microservice
            response = await self._make_request(
                method="GET",
                endpoint="/examples"
            )

            return response

        except Exception as e:
            return {
                'error': f"Failed to get examples: {str(e)}"
            }

    async def check_health(self) -> dict[str, Any]:
        """
        Check if the Python Executor service is available.

        Returns:
            dict[str, Any]: Health status with available libraries
        """
        try:
            response = await self._make_request(
                method="GET",
                endpoint="/"
            )
            return {
                'status': 'healthy',
                'service': 'python_executor',
                'response': response
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'service': 'python_executor',
                'error': str(e)
            }


# Create a default instance for the functional interface
_default_tool = PythonExecutorTool()

async def execute(code: str, 
                 timeout: int = 30,
                 return_plots: bool = True,
                 capture_variables: bool = True,
                 **kwargs):
    """Execute Python code with full feature support."""
    return await _default_tool.execute(
        code=code,
        timeout=timeout,
        return_plots=return_plots,
        capture_variables=capture_variables,
        **kwargs
    )

async def execute_simple(code: str, **kwargs):
    """Simple execution for quick calculations."""
    return await _default_tool.execute_simple(code=code, **kwargs)

async def get_examples():
    """Get code examples."""
    return await _default_tool.get_examples()

# For backward compatibility with search interface
async def search(query: str, **kwargs):
    """Search alias for execute - executes Python code."""
    return await _default_tool.search(query=query, **kwargs)


# Alias for backward compatibility
PythonExecutor = PythonExecutorTool

__all__ = ["execute", "execute_simple", "get_examples", "search", "PythonExecutorTool", "PythonExecutor"]
