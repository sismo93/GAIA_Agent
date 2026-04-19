"""
Code Executor Tool

Async tool for executing Python code snippets using the dedicated Python Executor microservice.
"""

#!/usr/bin/env python3

import os
import base64
from typing import Any, Optional
from io import BytesIO

try:
    # When imported as a module
    from ..base_tool_async import BaseToolAsync
except ImportError:
    # When run directly
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(__file__)))
    from base_tool_async import BaseToolAsync


class CodeExecutorTool(BaseToolAsync):
    """
    Tool for executing Python code via our Python Executor microservice.
    Supports code execution with data science libraries, plot generation, and variable capture.
    """

    def __init__(self,
                 base_url: str = None,
                 timeout: int = 60,
                 env_file: str = None):
        """
        Initialize the Code Executor tool.

        Args:
            base_url: Base URL for the Python Executor API service
            timeout: Request timeout in seconds (default 60s for code execution)
            env_file: Path to .env file
        """
        # Get base URL from environment variable if not provided
        if base_url is None:
            base_url = os.environ.get("CODE_EXECUTOR_BASE_URL", "http://localhost:9313")

        # Initialize base class (loads env and sets client)
        super().__init__(base_url, timeout, env_file)

    async def execute(self,
                     code: str,
                     return_plots: bool = True,
                     capture_variables: bool = True,
                     timeout: Optional[int] = None,
                     **kwargs) -> dict[str, Any]:
        """
        Execute Python code and return results.

        Args:
            code (str): Python code to execute
            return_plots (bool): Whether to return matplotlib plots as base64 images
            capture_variables (bool): Whether to capture and return variable states
            timeout (int): Execution timeout in seconds (overrides default)
            **kwargs: Additional parameters

        Returns:
            dict[str, Any]: Execution results including output, plots, variables, and errors
        """
        try:
            # Prepare request payload
            payload = {
                "code": code,
                "return_plots": return_plots,
                "capture_variables": capture_variables
            }

            # Add timeout if specified
            if timeout:
                payload["timeout"] = timeout

            # Merge any additional parameters
            payload.update(kwargs)

            # POST to /execute endpoint on the microservice
            response = await self._make_request_with_retry(
                method="POST",
                endpoint="/execute",
                data=payload,
                timeout=timeout or self.timeout
            )

            return response

        except Exception as e:
            return {
                'status': 'error',
                'error': f"Code execution failed: {str(e)}",
                'code': code[:100] + "..." if len(code) > 100 else code
            }

    async def execute_simple(self, code: str, **kwargs) -> dict[str, Any]:
        """
        Execute Python code using the simple endpoint (quick calculations).

        Args:
            code (str): Python code to execute
            **kwargs: Additional parameters

        Returns:
            dict[str, Any]: Simple execution result
        """
        try:
            # Prepare request payload
            payload = {
                "code": code
            }

            # Merge any additional parameters
            payload.update(kwargs)

            # POST to /execute/simple endpoint
            response = await self._make_request(
                method="POST",
                endpoint="/execute/simple",
                data=payload
            )

            return response

        except Exception as e:
            return {
                'status': 'error',
                'error': f"Simple execution failed: {str(e)}",
                'code': code[:100] + "..." if len(code) > 100 else code
            }

    async def get_examples(self) -> dict[str, Any]:
        """
        Get example code snippets.

        Returns:
            dict[str, Any]: Available code examples
        """
        try:
            response = await self._make_request(
                method="GET",
                endpoint="/examples"
            )
            return response

        except Exception as e:
            return {
                'error': f"Failed to get examples: {str(e)}"
            }

    async def calculate(self, expression: str) -> Any:
        """
        Perform a quick calculation.

        Args:
            expression (str): Mathematical expression to evaluate

        Returns:
            Any: Calculation result
        """
        code = f"result = {expression}\nprint(result)"
        response = await self.execute_simple(code)

        if response.get('status') == 'success' and response.get('result'):
            try:
                # Try to parse the result as a number
                result_str = response['result'].strip()
                if '.' in result_str:
                    return float(result_str)
                else:
                    return int(result_str)
            except:
                return result_str
        return response

    async def analyze_data(self, csv_content: str, analysis_type: str = "summary") -> dict[str, Any]:
        """
        Analyze CSV data using pandas.

        Args:
            csv_content (str): CSV data as string
            analysis_type (str): Type of analysis ('summary', 'correlation', 'describe')

        Returns:
            dict[str, Any]: Analysis results
        """
        code = f"""
import pandas as pd
from io import StringIO

# Load data
csv_data = '''{csv_content}'''
df = pd.read_csv(StringIO(csv_data))

# Perform analysis
if '{analysis_type}' == 'summary':
    print("Dataset Info:")
    print(f"Shape: {{df.shape}}")
    print(f"Columns: {{df.columns.tolist()}}")
    print()
    print("Statistical Summary:")
    print(df.describe())
    print()
    print("Missing Values:")
    print(df.isnull().sum())
elif '{analysis_type}' == 'correlation':
    print("Correlation Matrix:")
    print(df.corr())
elif '{analysis_type}' == 'describe':
    print(df.describe(include='all'))
else:
    print(df.head())
"""
        return await self.execute(code, return_plots=False)

    async def generate_plot(self,
                           plot_type: str,
                           data: Optional[dict[str, Any]] = None,
                           code: Optional[str] = None) -> dict[str, Any]:
        """
        Generate a plot using matplotlib.

        Args:
            plot_type (str): Type of plot ('line', 'bar', 'scatter', 'histogram', 'custom')
            data (dict): Data for plotting (for predefined plot types)
            code (str): Custom plotting code (for 'custom' type)

        Returns:
            dict[str, Any]: Execution result with plot as base64
        """
        if plot_type == 'custom' and code:
            return await self.execute(code, return_plots=True, capture_variables=False)

        # Generate code based on plot type
        if plot_type == 'line' and data:
            code = f"""
import matplotlib.pyplot as plt
import numpy as np

x = {data.get('x', 'np.linspace(0, 10, 100)')}
y = {data.get('y', 'np.sin(x)')}

plt.figure(figsize=(10, 6))
plt.plot(x, y)
plt.title('{data.get('title', 'Line Plot')}')
plt.xlabel('{data.get('xlabel', 'X')}')
plt.ylabel('{data.get('ylabel', 'Y')}')
plt.grid(True)
plt.show()
"""
        elif plot_type == 'histogram' and data:
            code = f"""
import matplotlib.pyplot as plt
import numpy as np

data = {data.get('values', 'np.random.normal(0, 1, 1000)')}

plt.figure(figsize=(10, 6))
plt.hist(data, bins={data.get('bins', 30)}, edgecolor='black')
plt.title('{data.get('title', 'Histogram')}')
plt.xlabel('{data.get('xlabel', 'Value')}')
plt.ylabel('{data.get('ylabel', 'Frequency')}')
plt.grid(True, alpha=0.3)
plt.show()
"""
        else:
            code = """
import matplotlib.pyplot as plt
import numpy as np

# Default example plot
x = np.linspace(0, 10, 100)
y = np.sin(x)

plt.figure(figsize=(10, 6))
plt.plot(x, y)
plt.title('Example Plot')
plt.xlabel('X')
plt.ylabel('Y')
plt.grid(True)
plt.show()
"""

        return await self.execute(code, return_plots=True, capture_variables=False)

    async def check_health(self) -> dict[str, Any]:
        """
        Check if the Code Executor service is available.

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
                'service': 'code_executor',
                'response': response
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'service': 'code_executor',
                'error': str(e)
            }

    def save_plot(self, plot_data: str, filename: str):
        """
        Save a base64 encoded plot to a file.

        Args:
            plot_data (str): Base64 encoded plot data (with or without data URL prefix)
            filename (str): Output filename

        Returns:
            bool: True if successful
        """
        try:
            # Remove data URL prefix if present
            if plot_data.startswith('data:image'):
                plot_data = plot_data.split(',')[1]

            # Decode and save
            with open(filename, 'wb') as f:
                f.write(base64.b64decode(plot_data))
            return True
        except Exception as e:
            print(f"Error saving plot: {e}")
            return False


# Create a default instance for the functional interface
_default_tool = CodeExecutorTool()

async def execute(code: str, return_plots: bool = True, capture_variables: bool = True, **kwargs):
    return await _default_tool.execute(code, return_plots=return_plots, capture_variables=capture_variables, **kwargs)

async def execute_simple(code: str, **kwargs):
    return await _default_tool.execute_simple(code, **kwargs)

async def calculate(expression: str):
    return await _default_tool.calculate(expression)

async def analyze_data(csv_content: str, analysis_type: str = "summary"):
    return await _default_tool.analyze_data(csv_content, analysis_type)

async def generate_plot(plot_type: str, data: Optional[dict[str, Any]] = None, code: Optional[str] = None):
    return await _default_tool.generate_plot(plot_type, data, code)

async def get_examples():
    return await _default_tool.get_examples()


# Alias for backward compatibility
CodeExecutor = CodeExecutorTool

__all__ = [
    "execute",
    "execute_simple",
    "calculate",
    "analyze_data",
    "generate_plot",
    "get_examples",
    "CodeExecutorTool",
    "CodeExecutor"
]
