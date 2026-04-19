from __future__ import annotations

"""Canonical plan executor.

This executor runs task plans that follow the canonical schema:
- task fields: id, name, action, parameters, depends_on
- cross-task wiring uses $gaia_ref objects (gaia://task/... URIs)

Execution state is recorded as messages (JSONL optional) and indexed in-memory
via gaiav3.msg.MessageStore.
"""

import asyncio
import datetime as _dt
import json
import logging
import os
import uuid
from contextlib import contextmanager
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from time import perf_counter
from typing import Any, Callable

from ..msg import DependencyGraph, JsonlBus, Message, MessageStore, MessageType, Resolver, coerce_plan_tasks
from ..msg.plan import TaskSpec

logger = logging.getLogger(__name__)


class ToolExecutor:
    """Execute a tool-backed plan respecting declared dependencies."""

    def __init__(
        self,
        plan: dict[str, Any],
        user_query: str | None = None,
        tool_registry: dict[str, Callable] | None = None,
        *,
        context_dir: str = "context",
    ) -> None:
        self.user_query = user_query or "Gaia V3 Plan Execution"
        self.tool_registry = tool_registry or {}
        self.max_tool_attempts = 2

        self.context_dir = context_dir
        self.base_tasks_dir = os.path.join(self.context_dir, "tasks")
        os.makedirs(self.context_dir, exist_ok=True)
        os.makedirs(self.base_tasks_dir, exist_ok=True)

        self.run_id = str(uuid.uuid4())
        self.tasks_dir = os.path.join(self.base_tasks_dir, self.run_id)
        os.makedirs(self.tasks_dir, exist_ok=True)
        self.messages_path = os.path.join(self.context_dir, "messages.jsonl")

        self.bus = JsonlBus(self.messages_path)
        self.store = MessageStore()
        self.bus.subscribe(self.store.publish)

        self.tasks: list[TaskSpec] = coerce_plan_tasks(plan)
        self.tasks_by_id: dict[str, TaskSpec] = {task.id: task for task in self.tasks}
        self.graph = DependencyGraph(self.tasks)
        self.resolver = Resolver(self.store, strict=True)

        self.completed_tasks: set[str] = set()
        self.failed_tasks: set[str] = set()
        self.task_timings: dict[str, float] = {}

        self.execution_start_time = 0.0
        self.last_summary_path: str | None = None

        self.thread_pool = ThreadPoolExecutor(max_workers=32)

    def _task_artifact_path(self, task_id: str) -> str:
        return os.path.join(self.tasks_dir, f"{task_id}.json")

    def _write_task_artifact(self, task_id: str, payload: dict[str, object]) -> None:
        path = self._task_artifact_path(task_id)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False, default=str)

    @property
    def results(self) -> dict[str, object]:
        return dict(self.store.task_outputs)

    def _publish(self, *, type: MessageType, subject: str, data: dict[str, object]) -> None:
        msg = Message.create(
            type=type.value,
            source="gaiav3.executor",
            subject=subject,
            data=data,
            trace_id=self.run_id,
            correlation_id=self.run_id,
        )
        self.bus.publish(msg)

    def _now_iso(self) -> str:
        return _dt.datetime.now(tz=_dt.timezone.utc).isoformat().replace("+00:00", "Z")

    async def execute_plan(self) -> dict[str, object]:
        self.execution_start_time = perf_counter()
        self._publish(
            type=MessageType.RUN_STARTED,
            subject=f"run/{self.run_id}",
            data={"run_id": self.run_id, "user_query": self.user_query},
        )

        pending: set[str] = set(self.tasks_by_id)

        while pending:
            ready = {
                task_id
                for task_id in pending
                if self.graph.dependencies(task_id).issubset(self.completed_tasks)
            }
            if not ready:
                blocked = sorted(pending)
                for task_id in blocked:
                    self.failed_tasks.add(task_id)
                    task = self.tasks_by_id[task_id]
                    self._publish(
                        type=MessageType.TASK_FAILED,
                        subject=f"run/{self.run_id}/task/{task_id}",
                        data={
                            "run_id": self.run_id,
                            "task_id": task_id,
                            "task_name": task.name,
                            "action": task.action,
                            "error": "blocked_by_failed_dependency",
                        },
                    )
                    self._write_task_artifact(
                        task_id,
                        {
                            "run_id": self.run_id,
                            "task_id": task_id,
                            "task_name": task.name,
                            "action": task.action,
                            "status": "failed",
                            "error": "blocked_by_failed_dependency",
                            "raw_parameters": task.parameters,
                            "depends_on": list(task.depends_on),
                            "time": self._now_iso(),
                        },
                    )
                break

            batch = sorted(ready)
            coros = [self.execute_task(task_id) for task_id in batch]
            results = await asyncio.gather(*coros, return_exceptions=True)

            for task_id, result in zip(batch, results):
                pending.remove(task_id)
                if isinstance(result, Exception):
                    self.failed_tasks.add(task_id)
                    logger.error("Task %s failed: %s", task_id, result)
                    continue

                output, timing = result
                self.completed_tasks.add(task_id)
                self.task_timings[task_id] = timing
                logger.info("Task %s succeeded in %.3fs", task_id, timing)

        self.last_summary_path = self._write_summary()
        self.thread_pool.shutdown(wait=True)

        self._publish(
            type=MessageType.RUN_FINISHED,
            subject=f"run/{self.run_id}",
            data={
                "run_id": self.run_id,
                "status": "ok" if not self.failed_tasks else "failed",
                "summary": {
                    "completed": sorted(self.completed_tasks),
                    "failed": sorted(self.failed_tasks),
                },
            },
        )

        return self.results

    async def execute_task(self, task_id: str) -> tuple[object, float]:
        task = self.tasks_by_id[task_id]

        last_exc: Exception | None = None
        for attempt in range(1, self.max_tool_attempts + 1):
            self._publish(
                type=MessageType.TASK_STARTED,
                subject=f"run/{self.run_id}/task/{task_id}",
                data={
                    "run_id": self.run_id,
                    "task_id": task_id,
                    "task_name": task.name,
                    "action": task.action,
                    "attempt": attempt,
                    "raw_parameters": task.parameters,
                },
            )

            start = perf_counter()
            resolved_params: dict[str, object] | None = None
            try:
                resolved = self.resolver.resolve(task.parameters)
                if not isinstance(resolved, dict):
                    raise TypeError("Resolved parameters must be an object (dict).")
                resolved_params = resolved

                self._publish(
                    type=MessageType.TOOL_CALLED,
                    subject=f"run/{self.run_id}/task/{task_id}",
                    data={
                        "run_id": self.run_id,
                        "task_id": task_id,
                        "action": task.action,
                        "attempt": attempt,
                        "resolved_parameters": resolved_params,
                    },
                )

                with _temporary_env(
                    {
                        "GAIA_RUN_ID": self.run_id,
                        "GAIA_TASK_ID": task_id,
                        "GAIA_ACTION": task.action,
                        "GAIA_CONTEXT_DIR": self.context_dir,
                        "GAIA_TASKS_DIR": self.tasks_dir,
                    }
                ):
                    output = await self._execute_tool_function(task.action, resolved_params)
                timing = perf_counter() - start

                if _is_error_payload(output):
                    raise RuntimeError(str(output.get("error") or output.get("message") or "tool_error"))

                self._publish(
                    type=MessageType.TASK_SUCCEEDED,
                    subject=f"run/{self.run_id}/task/{task_id}",
                    data={
                        "run_id": self.run_id,
                        "task_id": task_id,
                        "task_name": task.name,
                        "action": task.action,
                        "attempt": attempt,
                        "resolved_parameters": resolved_params,
                        "output": output,
                        "timing_seconds": timing,
                    },
                )
                self._write_task_artifact(
                    task_id,
                    {
                        "run_id": self.run_id,
                        "task_id": task_id,
                        "task_name": task.name,
                        "action": task.action,
                        "status": "succeeded",
                        "attempt": attempt,
                        "raw_parameters": task.parameters,
                        "resolved_parameters": resolved_params,
                        "output": self.store.task_outputs.get(task_id),
                        "output_raw": self.store.task_raw_outputs.get(task_id),
                        "timing_seconds": timing,
                        "time": self._now_iso(),
                    },
                )
                return output, timing
            except Exception as exc:  # noqa: BLE001 - task-level error boundary
                last_exc = exc
                timing = perf_counter() - start
                if attempt >= self.max_tool_attempts:
                    self._publish(
                        type=MessageType.TASK_FAILED,
                        subject=f"run/{self.run_id}/task/{task_id}",
                        data={
                            "run_id": self.run_id,
                            "task_id": task_id,
                            "task_name": task.name,
                            "action": task.action,
                            "attempt": attempt,
                            "resolved_parameters": resolved_params or {},
                            "error": str(exc),
                            "timing_seconds": timing,
                        },
                    )
                    self._write_task_artifact(
                        task_id,
                        {
                            "run_id": self.run_id,
                            "task_id": task_id,
                            "task_name": task.name,
                            "action": task.action,
                            "status": "failed",
                            "attempt": attempt,
                            "raw_parameters": task.parameters,
                            "resolved_parameters": resolved_params or {},
                            "error": str(exc),
                            "timing_seconds": timing,
                            "time": self._now_iso(),
                        },
                    )
                    raise

        raise RuntimeError(f"Task '{task_id}' failed without an exception.") from last_exc

    async def _execute_tool_function(self, action: str, parameters: dict[str, object]) -> object:
        tool_func = self.tool_registry.get(action)
        if tool_func is None:
            raise KeyError(f"Tool not found for action '{action}'.")

        prepared = _apply_tool_constraints(action, parameters)

        if asyncio.iscoroutinefunction(tool_func):
            return await tool_func(**prepared)  # type: ignore[arg-type]

        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(self.thread_pool, partial(tool_func, **prepared))  # type: ignore[arg-type]

    def _write_summary(self) -> str:
        summary_path = os.path.join(
            self.context_dir,
            f"execution_summary_{_dt.datetime.now(tz=_dt.timezone.utc).strftime('%Y%m%d_%H%M%S')}.json",
        )
        total_time = perf_counter() - self.execution_start_time if self.execution_start_time else 0.0
        summary = {
            "run_id": self.run_id,
            "user_query": self.user_query,
            "execution_timestamp": self._now_iso(),
            "messages_path": self.messages_path,
            "completed_task_ids": sorted(self.completed_tasks),
            "failed_task_ids": sorted(self.failed_tasks),
            "timing_seconds": {
                "total": round(total_time, 3),
                "tasks": {k: round(v, 3) for k, v in self.task_timings.items()},
            },
            "dependencies": {
                task_id: sorted(self.graph.dependencies(task_id)) for task_id in sorted(self.tasks_by_id)
            },
        }
        with open(summary_path, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        return summary_path


def _is_error_payload(value: object) -> bool:
    if not isinstance(value, dict):
        return False
    if "error" in value:
        return True
    if value.get("status") == "error":
        return True
    if value.get("success") is False:
        return True
    return False


def _apply_tool_constraints(action: str, parameters: dict[str, object]) -> dict[str, object]:
    params = dict(parameters)

    if action == "Walmart" and isinstance(params.get("max_results"), int) and params["max_results"] > 20:
        params["max_results"] = 20

    if action == "Target":
        if isinstance(params.get("max_results"), int) and params["max_results"] > 20:
            params["max_results"] = 20
        if isinstance(params.get("limit"), int) and params["limit"] > 20:
            params["limit"] = 20

    if action == "Costco" and isinstance(params.get("max_results"), int) and params["max_results"] > 20:
        params["max_results"] = 20

    return params


@contextmanager
def _temporary_env(values: dict[str, str]) -> Any:
    old: dict[str, str | None] = {k: os.environ.get(k) for k in values}
    os.environ.update(values)
    try:
        yield
    finally:
        for key, prev in old.items():
            if prev is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = prev
