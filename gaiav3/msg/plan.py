from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class TaskSpec:
    id: str
    name: str
    action: str
    parameters: dict[str, object]
    depends_on: list[str]


def coerce_plan_tasks(plan: dict[str, object]) -> list[TaskSpec]:
    tasks_obj = plan.get("tasks")
    if not isinstance(tasks_obj, list):
        raise ValueError("Plan must include 'tasks' as a list.")

    tasks: list[TaskSpec] = []
    seen: set[str] = set()
    for raw in tasks_obj:
        if not isinstance(raw, dict):
            raise ValueError("Each task must be an object.")

        task_id = raw.get("id")
        if not isinstance(task_id, str) or not task_id:
            raise ValueError("Each task must include non-empty 'id'.")
        if task_id in seen:
            raise ValueError(f"Duplicate task id: {task_id}")
        seen.add(task_id)

        action = raw.get("action")
        if not isinstance(action, str) or not action:
            raise ValueError(f"Task '{task_id}' must include non-empty 'action'.")

        name = raw.get("name")
        if name is None:
            name = task_id
        if not isinstance(name, str):
            raise ValueError(f"Task '{task_id}' has invalid 'name' (must be a string).")

        parameters = raw.get("parameters", {})
        if not isinstance(parameters, dict):
            raise ValueError(f"Task '{task_id}' must include 'parameters' as an object.")

        depends_on = raw.get("depends_on", [])
        if not isinstance(depends_on, list) or not all(isinstance(d, str) for d in depends_on):
            raise ValueError(f"Task '{task_id}' must include 'depends_on' as a list[str].")

        tasks.append(
            TaskSpec(
                id=task_id,
                name=name,
                action=action,
                parameters=parameters,  # type: ignore[assignment]
                depends_on=depends_on,
            )
        )

    return tasks

