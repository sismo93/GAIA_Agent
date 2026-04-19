from __future__ import annotations

import json
import logging
from typing import Any

from dotenv import load_dotenv

from prompts.planner_prompts import get_decomposition_prompt
from gaiav3.llm import LLM
from gaiav3.msg import parse_ref

LOGGER = logging.getLogger(__name__)

load_dotenv()


class QueryDecomposer:
    """Generate Phase 0 task plans for a user query.

    Phase 0 emits *high-level subtasks* (no tool actions). These tasks are meant
    to be fed into local planners (such as `gaiav3`) to produce executable tool
    plans later.

    Data flow between Phase 0 tasks is expressed with GaiaV3-style `$gaia_ref`
    objects (gaia://task/... URIs) so downstream tooling can resolve references
    systematically.
    """

    def __init__(self, llm: LLM) -> None:
        if llm is None:
            raise ValueError("LLM instance is required.")
        self.llm = llm

    async def decompose_query(
        self,
        main_query: str,
        *,
        feedback: str | None = None,
        plan: Any = None,
        user_context: str = "",
        model: str = "openai/gpt-oss-120b",
    ) -> Any:
        """Return a structured Phase 0 plan or fallback text response."""

        prompt = get_decomposition_prompt(
            main_query,
            user_context,
            feedback=feedback,
            plan=plan,
        )
        messages = [{"role": "assistant", "content": prompt}]
        raw_content = await self.llm.generate(messages=messages, model=model)

        if not raw_content:
            LOGGER.error("Planner returned empty content.")
            return main_query

        try:
            plan_payload = json.loads(raw_content)
        except json.JSONDecodeError:
            LOGGER.debug("Planner response was not valid JSON; returning raw text.")
            return raw_content.strip()

        tasks = plan_payload.get("tasks") if isinstance(plan_payload, dict) else None
        if not isinstance(tasks, list):
            LOGGER.debug("Planner response missing 'tasks'; returning raw text.")
            return raw_content.strip()

        # Validate Phase 0 schema: id/name/inputs/outputs/problem/depends_on.
        try:
            _validate_phase0_plan(plan_payload)
        except Exception as exc:
            LOGGER.warning("Phase 0 planner returned an invalid plan; returning raw text: %s", exc)
            return raw_content.strip()

        LOGGER.info("Phase 0 planner returned %d Phase 0 subtasks.", len(tasks))
        return plan_payload


async def run_phase_zero_demo(mission: str | None = None) -> Any:
    """Return a Phase 0 decomposition for the provided mission (or a default)."""

    if not mission:
        mission = (
            "Architect an end-to-end response plan for a multinational company recovering from a "
            "major supply-chain disruption while concurrently launching a new product line."
        )
    model = "openai/gpt-oss-120b"
    provider = LLM.get_provider_from_model(model)

    llm = LLM(provider=provider)
    decomposer = QueryDecomposer(llm)

    return await decomposer.decompose_query(
        mission,
        user_context="",
        model=model,
    )


def _validate_phase0_plan(plan: Any) -> None:
    if not isinstance(plan, dict):
        raise TypeError("Plan must be a JSON object.")

    tasks = plan.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        raise ValueError("Plan must include a non-empty 'tasks' list.")

    seen: set[str] = set()
    for task in tasks:
        if not isinstance(task, dict):
            raise ValueError("Each task must be a JSON object.")

        task_id = task.get("id")
        if not isinstance(task_id, str) or not task_id:
            raise ValueError("Each task must include non-empty 'id'.")
        if task_id in seen:
            raise ValueError(f"Duplicate task id: {task_id}")
        seen.add(task_id)

        name = task.get("name")
        if not isinstance(name, str) or not name:
            raise ValueError(f"Task '{task_id}' must include non-empty 'name'.")

        if "action" in task or "parameters" in task:
            raise ValueError(
                f"Task '{task_id}' must not include tool execution fields ('action'/'parameters'); "
                "Phase 0 outputs subtasks only."
            )

        objective = task.get("objective")
        if not isinstance(objective, str) or not objective:
            raise ValueError(f"Task '{task_id}' must include non-empty 'objective'.")

        planner_input = task.get("planner_input")
        if not isinstance(planner_input, dict):
            raise ValueError(f"Task '{task_id}' must include 'planner_input' as an object.")

        prompt = planner_input.get("prompt")
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError(f"Task '{task_id}' planner_input.prompt must be a non-empty string.")

        context = planner_input.get("context", {})
        if not isinstance(context, dict):
            raise ValueError(f"Task '{task_id}' planner_input.context must be an object.")

        expected_schema = planner_input.get("expected_output_schema")
        if expected_schema is None or not isinstance(expected_schema, dict):
            raise ValueError(f"Task '{task_id}' planner_input.expected_output_schema must be an object.")

        depends_on = task.get("depends_on", [])
        if not isinstance(depends_on, list) or not all(isinstance(x, str) for x in depends_on):
            raise ValueError(f"Task '{task_id}' must include 'depends_on' as list[str].")

        # Hard guard: forbid legacy string references.
        serialized = json.dumps(task, ensure_ascii=False)
        if "results_of_task_" in serialized or "FIELD_from_" in serialized:
            raise ValueError(f"Task '{task_id}' uses legacy reference tokens; use $gaia_ref objects instead.")

        referenced_task_ids = _collect_referenced_task_ids(context)
        missing = sorted(referenced_task_ids - set(depends_on) - {task_id})
        if missing:
            raise ValueError(
                f"Task '{task_id}' has $gaia_ref(s) to upstream tasks {missing} "
                "but they are missing from depends_on."
            )

        _validate_prompt_self_contained(task_id, prompt, context)


def _collect_referenced_task_ids(obj: object) -> set[str]:
    """Collect task IDs referenced by $gaia_ref objects anywhere inside obj."""

    refs: set[str] = set()

    def _walk(value: object) -> None:
        ref = parse_ref(value)
        if ref is not None:
            if ref.task_id:
                refs.add(ref.task_id)
            return

        if isinstance(value, dict):
            for v in value.values():
                _walk(v)
            return

        if isinstance(value, list):
            for v in value:
                _walk(v)
            return

    _walk(obj)
    return refs


def _collect_ref_uris(obj: object) -> set[str]:
    uris: set[str] = set()

    def _walk(value: object) -> None:
        if isinstance(value, dict) and "$gaia_ref" in value:
            uri = value.get("$gaia_ref")
            if isinstance(uri, str) and uri:
                uris.add(uri)
            return

        if isinstance(value, dict):
            for v in value.values():
                _walk(v)
            return

        if isinstance(value, list):
            for v in value:
                _walk(v)
            return

    _walk(obj)
    return uris


def _validate_prompt_self_contained(task_id: str, prompt: str, context: dict[str, object]) -> None:
    lowered = prompt.lower()
    if "from task_" in lowered or "output of task_" in lowered or "previous task" in lowered:
        raise ValueError(
            f"Task '{task_id}' planner_input.prompt must not refer to upstream tasks (e.g. 'from task_1'); "
            "use explicit input references from planner_input.context."
        )

    if context:
        ref_uris = _collect_ref_uris(context)
        missing_uris = sorted(uri for uri in ref_uris if uri not in prompt)
        if missing_uris:
            raise ValueError(
                f"Task '{task_id}' planner_input.prompt must include the gaia:// reference URI(s) from "
                f"planner_input.context verbatim; missing: {missing_uris}"
            )
