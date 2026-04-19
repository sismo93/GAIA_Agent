"""Built-in callbacks that mirror the legacy CLI pipeline behaviour."""

from __future__ import annotations

import datetime
import json
import logging
import os
import re
from typing import Any

from .dag_visualizer import DAGVisualizer

LOGGER = logging.getLogger(__name__)


def iteration_logger_default(attempt: dict[str, Any]) -> None:
    """Log plan/constraint details similar to the original CLI."""

    iteration = attempt.get("iteration", 0)
    header = "INITIAL PLAN" if iteration == 0 else f"ITERATION {iteration}"
    LOGGER.info("%s", "=" * 40)
    LOGGER.info("%s", header)
    LOGGER.info("%s", "=" * 40)

    tool_ids = attempt.get("tool_ids") or []
    LOGGER.info("Tool IDs: %s", tool_ids)

    tools_meta = attempt.get("tools") or {}
    if tools_meta:
        summaries = []
        for tool_id, meta in tools_meta.items():
            name = meta.get("tool_name") or meta.get("name") or str(tool_id)
            summaries.append(f"{tool_id}: {name}")
        LOGGER.info("Tools: %s", ", ".join(summaries))

    score = attempt.get("score")
    if score is not None:
        LOGGER.info("Verifier score: %s", score)

    plan_feedback = attempt.get("plan_feedback")
    if plan_feedback:
        LOGGER.info("Plan feedback: %s", plan_feedback)

    tools_feedback = attempt.get("tools_feedback")
    if tools_feedback:
        LOGGER.info("Tools feedback: %s", tools_feedback)

    plan_payload = attempt.get("plan")
    if plan_payload:
        LOGGER.debug("Plan payload: %s", json.dumps(plan_payload, indent=2, ensure_ascii=False))

    constraints_payload = attempt.get("constraints")
    if constraints_payload:
        if isinstance(constraints_payload, (dict, list)):
            LOGGER.debug("Constraints: %s", json.dumps(constraints_payload, indent=2, ensure_ascii=False))
        else:
            LOGGER.debug("Constraints: %s", constraints_payload)


def _slugify(text: str, length: int = 30) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    return slug[:length] or "plan"


def save_plan_default(result: "PlanGenerationResult", base_dir: str = "saved_plans") -> str | None:
    """Persist the generated plan dictionary to disk like the legacy CLI."""

    plan = result.plan or {}
    if "tasks" not in plan or not isinstance(plan["tasks"], list):
        return None

    os.makedirs(base_dir, exist_ok=True)

    query_snippet = (result.problem or result.augmented_problem or "plan").replace("\n", " ").strip()
    slug = _slugify(query_snippet)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"generated_plan_{slug}_{timestamp}.json"
    path = os.path.join(base_dir, filename)

    metadata = {
        "plan_metadata": {
            "name": f"Generated Plan - {slug.replace('_', ' ').title()}",
            "description": f"Auto-generated plan (Score: {result.score}): {query_snippet[:200]}",
            "created_date": datetime.datetime.now().isoformat() + "Z",
            "generation_info": {
                "query": result.problem,
                "score": result.score,
                "iteration": result.selected_iteration,
                "auto_generated": True,
            },
        },
        "tasks": plan.get("tasks", []),
    }

    with open(path, "w", encoding="utf-8") as handle:
        json.dump(metadata, handle, indent=2, ensure_ascii=False)
    LOGGER.info("Saved generated plan to %s", path)
    return path


def visualize_plan_default(result: "PlanGenerationResult", output_path: str = "final_plan_dag.png") -> str | None:
    """Render a DAG image for the plan using the simplified visualizer."""

    plan = result.plan or {}
    if "tasks" not in plan or not plan["tasks"]:
        return None

    visualizer = DAGVisualizer()
    visualizer.parse_tasks(plan)
    title = (result.problem or "Generated Plan").splitlines()[0][:80]
    visualizer.plot(save_path=output_path, title=title)
    LOGGER.info("Saved DAG visualization to %s", output_path)
    return output_path


__all__ = [
    "iteration_logger_default",
    "save_plan_default",
    "visualize_plan_default",
]
