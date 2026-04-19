from __future__ import annotations

import json
import logging
from typing import Any, Sequence

from .llm import LLM
from .prompts.decomposition_prompts import get_decomposition_prompt

LOGGER = logging.getLogger(__name__)


class QueryDecomposer:
    """Generate primitive task plans for a user query."""

    def __init__(self, llm: LLM) -> None:
        if llm is None:
            raise ValueError("LLM instance is required.")
        self.llm = llm

    async def decompose_query(
        self,
        main_query: str,
        tools: Sequence[Any],
        *,
        feedback: str | None = None,
        plan: Any = None,
        user_context: str = "",
        model: str = "openai/gpt-oss-120b",
    ) -> Any:
        """Return a canonical task plan or fallback text response."""

        prompt = get_decomposition_prompt(
            main_query,
            user_context,
            feedback=feedback,
            plan=plan,
            tools=tools,
        )
        # print(prompt)
        messages = [{"role": "assistant", "content": prompt}]
        raw_content = await self.llm.generate(messages=messages, model=model)
        # print(raw_content)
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

        normalized: list[dict[str, Any]] = []
        for task in tasks:
            if not isinstance(task, dict):
                continue

            task_id = task.get("id")
            action = task.get("action")
            parameters = task.get("parameters")
            depends_on = task.get("depends_on")

            if not isinstance(task_id, str) or not task_id:
                continue
            if not isinstance(action, str) or not action:
                continue
            if not isinstance(parameters, dict):
                continue
            if not isinstance(depends_on, list) or not all(isinstance(d, str) for d in depends_on):
                continue

            name = task.get("name")
            if not isinstance(name, str) or not name:
                name = task_id

            normalized.append(
                {
                    "id": task_id,
                    "name": name,
                    "action": action,
                    "parameters": parameters,
                    "depends_on": depends_on,
                }
            )

        if not normalized:
            LOGGER.warning("Planner returned tasks but none matched the canonical schema.")
            return raw_content.strip()

        LOGGER.info("Generated plan with %d tasks.", len(normalized))
        return {"tasks": normalized}
