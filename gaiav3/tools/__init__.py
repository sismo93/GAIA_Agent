"""
Tools Package

This package contains all the tools available to the agent.
It dynamically discovers and registers tools from its subdirectories.
"""

import os
import importlib

# Dictionary to hold all discovered tools
tool_registry = {}

def discover_tools():
    """
    Dynamically discovers and imports tools from subdirectories.
    """
    tools_dir = os.path.dirname(__file__)
    for module_name in os.listdir(tools_dir):
        module_path = os.path.join(tools_dir, module_name)
        if os.path.isdir(module_path) and not module_name.startswith("__"):
            try:
                # Import the tool's __init__.py, which should expose the search function
                module = importlib.import_module(f".{module_name}", __name__)
                if hasattr(module, "search"):
                    # Use the directory name as the tool name in the registry
                    tool_registry[module_name] = module.search
                    print(f"Successfully registered tool: {module_name}")
            except Exception as e:
                print(f"Failed to load tool {module_name}: {e}")

# Run discovery when the package is imported
discover_tools()