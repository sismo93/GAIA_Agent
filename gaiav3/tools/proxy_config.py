"""
Proxy Configuration for Tools

This module defines which tools require proxy services and which API keys to use.
All proxy API keys are loaded from environment variables to keep them secure.
"""

import os
from typing import Any, Optional
from enum import Enum


class ProxyProvider(Enum):
    """Supported proxy service providers"""
    ZYTE = "zyte"
    SCRAPINGBEE = "scrapingbee"
    SERPAPI = "serpapi"
    NONE = "none"


class ProxyConfig:
    """
    Centralized proxy configuration for all tools.
    
    Each tool can specify:
    - use_proxy: Whether the tool needs a proxy
    - proxy_provider: Which proxy service to use
    - auto_inject_key: Whether to automatically inject the API key from env
    - env_key_name: The environment variable name for the API key
    - param_name: The parameter name to use when injecting the key
    """
    
    TOOL_CONFIGS: dict[str, dict[str, Any]] = {
        # Shopping/E-commerce tools that require web scraping
        "walmart": {
            "use_proxy": True,
            "proxy_provider": ProxyProvider.ZYTE,
            "auto_inject_key": True,
            "env_key_name": "ZYTE_API_KEY",
            "param_name": "zyte_api_key"
        },
        "amazon": {
            "use_proxy": True,
            "proxy_provider": ProxyProvider.ZYTE,
            "auto_inject_key": True,
            "env_key_name": "ZYTE_API_KEY",
            "param_name": "zyte_api_key"
        },
        "target": {
            "use_proxy": True,
            "proxy_provider": ProxyProvider.ZYTE,
            "auto_inject_key": True,
            "env_key_name": "ZYTE_API_KEY",
            "param_name": "zyte_api_key"
        },
        "costco": {
            "use_proxy": True,
            "proxy_provider": ProxyProvider.SCRAPINGBEE,
            "auto_inject_key": True,
            "env_key_name": "SCRAPINGBEE_API_KEY",
            "param_name": "scrapingbee_api_key"
        },
        "home_depot": {
            "use_proxy": True,
            "proxy_provider": ProxyProvider.ZYTE,
            "auto_inject_key": True,
            "env_key_name": "ZYTE_API_KEY",
            "param_name": "zyte_api_key"
        },
        "lidl": {
            "use_proxy": True,
            "proxy_provider": ProxyProvider.ZYTE,
            "auto_inject_key": True,
            "env_key_name": "ZYTE_API_KEY",
            "param_name": "zyte_api_key"
        },
        "aldi": {
            "use_proxy": True,
            "proxy_provider": ProxyProvider.ZYTE,
            "auto_inject_key": True,
            "env_key_name": "ZYTE_API_KEY",
            "param_name": "zyte_api_key"
        },
        "zalando": {
            "use_proxy": True,
            "proxy_provider": ProxyProvider.ZYTE,
            "auto_inject_key": True,
            "env_key_name": "ZYTE_API_KEY",
            "param_name": "zyte_api_key"
        },
        "nike": {
            "use_proxy": True,
            "proxy_provider": ProxyProvider.ZYTE,
            "auto_inject_key": True,
            "env_key_name": "ZYTE_API_KEY",
            "param_name": "zyte_api_key"
        },
        "immoweb": {
            "use_proxy": True,
            "proxy_provider": ProxyProvider.ZYTE,
            "auto_inject_key": True,
            "env_key_name": "ZYTE_API_KEY",
            "param_name": "zyte_api_key"
        },
        
        # Search engines and aggregators
        "serp": {
            "use_proxy": True,
            "proxy_provider": ProxyProvider.ZYTE,
            "auto_inject_key": True,
            "env_key_name": "ZYTE_API_KEY",
            "param_name": "zyte_api_key"
        },
        "scholar": {
            "use_proxy": True,
            "proxy_provider": ProxyProvider.SERPAPI,
            "auto_inject_key": True,
            "env_key_name": "SERPAPI_KEY",
            "param_name": "api_key"
        },
        "images": {
            "use_proxy": True,
            "proxy_provider": ProxyProvider.SERPAPI,
            "auto_inject_key": True,
            "env_key_name": "SERPAPI_KEY",
            "param_name": "api_key"
        },
        
        # Food delivery
        "ubereats": {
            "use_proxy": True,
            "proxy_provider": ProxyProvider.ZYTE,
            "auto_inject_key": True,
            "env_key_name": "ZYTE_API_KEY",
            "param_name": "zyte_api_key"
        },
        
        # Automotive
        "cars": {
            "use_proxy": True,
            "proxy_provider": ProxyProvider.ZYTE,
            "auto_inject_key": True,
            "env_key_name": "ZYTE_API_KEY",
            "param_name": "zyte_api_key"
        },
        
        # Tools that don't need proxies (use direct APIs)
        "maps": {
            "use_proxy": False,
            "proxy_provider": ProxyProvider.NONE,
            "auto_inject_key": False
        },
        "flights": {
            "use_proxy": False,
            "proxy_provider": ProxyProvider.NONE,
            "auto_inject_key": False
        },
        "hotels": {
            "use_proxy": False,
            "proxy_provider": ProxyProvider.NONE,
            "auto_inject_key": False
        },
        "youtube": {
            "use_proxy": False,
            "proxy_provider": ProxyProvider.NONE,
            "auto_inject_key": False
        },
        
        # Internal data processing tools
        "evaluate_data": {
            "use_proxy": False,
            "proxy_provider": ProxyProvider.NONE,
            "auto_inject_key": False
        },
        "generate_structured_data": {
            "use_proxy": False,
            "proxy_provider": ProxyProvider.NONE,
            "auto_inject_key": False
        },
        "generate_final_answers": {
            "use_proxy": False,
            "proxy_provider": ProxyProvider.NONE,
            "auto_inject_key": False
        },
        "select_data": {
            "use_proxy": False,
            "proxy_provider": ProxyProvider.NONE,
            "auto_inject_key": False
        },
        "rank_data": {
            "use_proxy": False,
            "proxy_provider": ProxyProvider.NONE,
            "auto_inject_key": False
        }
    }
    
    @classmethod
    def get_tool_config(cls, tool_name: str) -> dict[str, Any]:
        """
        Get proxy configuration for a specific tool.
        
        Args:
            tool_name: Name of the tool (case-insensitive)
            
        Returns:
            Dict containing proxy configuration for the tool
        """
        tool_name_lower = tool_name.lower()
        return cls.TOOL_CONFIGS.get(tool_name_lower, {
            "use_proxy": False,
            "proxy_provider": ProxyProvider.NONE,
            "auto_inject_key": False
        })
    
    @classmethod
    def should_use_proxy(cls, tool_name: str) -> bool:
        """Check if a tool should use a proxy"""
        config = cls.get_tool_config(tool_name)
        return config.get("use_proxy", False)
    
    @classmethod
    def get_proxy_key(cls, tool_name: str) -> Optional[str]:
        """
        Get the proxy API key for a tool from environment variables.
        
        Args:
            tool_name: Name of the tool
            
        Returns:
            The API key if found and configured, None otherwise
        """
        config = cls.get_tool_config(tool_name)
        
        if not config.get("auto_inject_key", False):
            return None
            
        env_key_name = config.get("env_key_name")
        if not env_key_name:
            return None
            
        return os.environ.get(env_key_name)
    
    @classmethod
    def inject_proxy_params(cls, tool_name: str, params: dict[str, Any]) -> dict[str, Any]:
        """
        Automatically inject proxy parameters into tool parameters.
        
        Args:
            tool_name: Name of the tool
            params: Original parameters for the tool
            
        Returns:
            Modified parameters with proxy key injected if configured
        """
        config = cls.get_tool_config(tool_name)
        
        if not config.get("auto_inject_key", False):
            return params
        
        param_name = config.get("param_name")
        if not param_name:
            return params
        
        # Don't override if already provided
        if param_name in params and params[param_name]:
            return params
        
        # Get the API key from environment
        api_key = cls.get_proxy_key(tool_name)
        if api_key:
            params[param_name] = api_key
        
        return params
    
    @classmethod
    def validate_proxy_keys(cls) -> dict[str, bool]:
        """
        Validate that all required proxy API keys are present in environment.
        
        Returns:
            Dict mapping env key names to their availability status
        """
        required_keys = set()
        
        for tool_config in cls.TOOL_CONFIGS.values():
            if tool_config.get("auto_inject_key") and tool_config.get("env_key_name"):
                required_keys.add(tool_config["env_key_name"])
        
        validation_result = {}
        for key_name in required_keys:
            validation_result[key_name] = bool(os.environ.get(key_name))
        
        return validation_result


# Export for convenience
def inject_proxy_params(tool_name: str, params: dict[str, Any]) -> dict[str, Any]:
    """Convenience function to inject proxy parameters"""
    return ProxyConfig.inject_proxy_params(tool_name, params)


def validate_proxy_setup() -> None:
    """
    Validate proxy setup and print status.
    Useful for debugging configuration issues.
    """
    print("Proxy Configuration Status:")
    print("-" * 40)
    
    validation = ProxyConfig.validate_proxy_keys()
    for key_name, is_present in validation.items():
        status = "✓ Found" if is_present else "✗ Missing"
        print(f"{key_name}: {status}")
    
    print("-" * 40)
    
    missing_keys = [k for k, v in validation.items() if not v]
    if missing_keys:
        print(f"⚠️  Missing API keys: {', '.join(missing_keys)}")
        print("Please add these to your .env file")
    else:
        print("✅ All required proxy API keys are configured")


if __name__ == "__main__":
    # When run directly, validate the setup
    validate_proxy_setup()