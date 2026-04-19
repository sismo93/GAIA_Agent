from __future__ import annotations

from dataclasses import dataclass

from .plan import TaskSpec
from .refs import parse_ref


@dataclass(slots=True)
class DependencyGraph:
    tasks_by_id: dict[str, TaskSpec]
    _dependencies: dict[str, set[str]]
    _dependents: dict[str, set[str]]

    def __init__(self, tasks: list[TaskSpec]) -> None:
        tasks_by_id = {t.id: t for t in tasks}
        if len(tasks_by_id) != len(tasks):
            raise ValueError("Duplicate task ids found.")

        self.tasks_by_id = tasks_by_id
        self._dependencies = {task_id: set() for task_id in tasks_by_id}
        self._dependents = {task_id: set() for task_id in tasks_by_id}

        for task in tasks:
            for dep in task.depends_on:
                if dep not in tasks_by_id:
                    raise ValueError(f"Unknown dependency '{dep}' for task '{task.id}'.")
                self._add_edge(dep, task.id)

            for upstream in self._deps_from_params(task.parameters):
                if upstream == task.id:
                    continue
                if upstream not in tasks_by_id:
                    raise ValueError(f"Task '{task.id}' references unknown upstream task '{upstream}'.")
                self._add_edge(upstream, task.id)

        self.topological_layers()

    def dependencies(self, task_id: str) -> set[str]:
        return set(self._dependencies.get(task_id, set()))

    def dependents(self, task_id: str) -> set[str]:
        return set(self._dependents.get(task_id, set()))

    def topological_layers(self) -> list[set[str]]:
        deps = {k: set(v) for k, v in self._dependencies.items()}
        remaining = set(deps.keys())
        layers: list[set[str]] = []

        while remaining:
            ready = {t for t in remaining if not deps[t]}
            if not ready:
                raise ValueError("Cyclic dependency detected.")
            layers.append(ready)
            remaining -= ready
            for t in remaining:
                deps[t] -= ready

        return layers

    def _add_edge(self, upstream: str, downstream: str) -> None:
        self._dependencies[downstream].add(upstream)
        self._dependents[upstream].add(downstream)

    def _deps_from_params(self, params: object) -> set[str]:
        deps: set[str] = set()
        for ref in _iter_refs(params):
            if ref.kind in {"task_output", "task_input"} and ref.task_id:
                deps.add(ref.task_id)
        return deps


def _iter_refs(obj: object):
    ref = parse_ref(obj)
    if ref is not None:
        yield ref
        return

    if isinstance(obj, dict):
        for v in obj.values():
            yield from _iter_refs(v)
        return

    if isinstance(obj, list):
        for v in obj:
            yield from _iter_refs(v)

