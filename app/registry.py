
from __future__ import annotations

from typing import Any, Awaitable, Callable, Dict

ToolFunc = Callable[[dict], Any]  # tools get & return plain dicts


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: Dict[str, ToolFunc] = {}

    def register(self, name: str, func: ToolFunc) -> None:
        if name in self._tools:
            raise ValueError(f"Tool '{name}' is already registered")
        self._tools[name] = func

    def get(self, name: str) -> ToolFunc:
        if name not in self._tools:
            raise KeyError(f"Tool '{name}' is not registered")
        return self._tools[name]

    def list_tools(self) -> Dict[str, str]:
        return {name: func.__doc__ or "" for name, func in self._tools.items()}


registry = ToolRegistry()


def tool(name: str):
    """Decorator to register a tool by name."""
    def decorator(func: ToolFunc) -> ToolFunc:
        registry.register(name, func)
        return func
    return decorator
