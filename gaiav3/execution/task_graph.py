from __future__ import annotations

"""Dependency graph wrapper for canonical plans.

This module exists to keep the execution package cohesive, but it delegates all
dependency logic to the canonical messaging layer (gaiav3.msg).
"""

from typing import Any

from ..msg import DependencyGraph, coerce_plan_tasks


class TaskGraph:
    def __init__(self, action_map: dict[str, dict[str, Any]]) -> None:
        plan = {"tasks": list(action_map.values())}
        tasks = coerce_plan_tasks(plan)
        self._graph = DependencyGraph(tasks)

    def get_dependencies(self, task_id: str) -> list[str]:
        return sorted(self._graph.dependencies(task_id))

    def get_dependents(self, task_id: str) -> list[str]:
        return sorted(self._graph.dependents(task_id))

