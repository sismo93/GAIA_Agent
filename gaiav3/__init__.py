"""Gaia V3 package.

Keep imports lightweight: heavier modules (LLM providers, tool registry, etc.) are loaded lazily.
"""

from __future__ import annotations

from typing import Any

__all__ = ["ExecutionResult", "GaiaV3Pipeline", "PlanGenerationResult", "execute", "generate_plan"]


def __getattr__(name: str) -> Any:
    if name in __all__:
        from . import pipeline as _pipeline

        return getattr(_pipeline, name)
    raise AttributeError(name)


def __dir__() -> list[str]:
    return sorted(list(globals().keys()) + __all__)
