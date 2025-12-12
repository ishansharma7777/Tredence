"""
Tool Registry - maintains a dictionary of available tools (Python functions).
"""
from typing import Dict, Callable, Any
import functools


class ToolRegistry:
    """Registry for workflow tools."""
    
    def __init__(self):
        self._tools: Dict[str, Callable] = {}
    
    def register(self, name: str, func: Callable) -> None:
        """Register a tool function."""
        if not callable(func):
            raise ValueError(f"Tool '{name}' must be callable")
        self._tools[name] = func
    
    def get(self, name: str) -> Callable:
        """Get a tool by name."""
        if name not in self._tools:
            raise ValueError(f"Tool '{name}' not found in registry")
        return self._tools[name]
    
    def list_tools(self) -> list:
        """List all registered tool names."""
        return list(self._tools.keys())
    
    def unregister(self, name: str) -> None:
        """Unregister a tool."""
        if name in self._tools:
            del self._tools[name]


# Global tool registry instance
tool_registry = ToolRegistry()


def register_tool(name: str):
    """Decorator to register a function as a tool."""
    def decorator(func: Callable):
        tool_registry.register(name, func)
        return func
    return decorator

