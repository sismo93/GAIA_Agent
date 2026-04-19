from __future__ import annotations

import asyncio
import json
import logging
import re
from time import perf_counter
from typing import Any

from .llm import LLM
from .prompts.tool_selector_prompt import get_tool_selector_prompt, tools

LOGGER = logging.getLogger(__name__)


class ToolSelector:
    """Select relevant tooling for a given problem statement."""

    def __init__(self, llm: LLM) -> None:
        self.llm = llm

    async def select_tools(
        self,
        query: str,
        *,
        feedback: Any = None,
        selected_tools: Any = None,
        model: str = "o4-mini",
    ) -> Any:
        prompt = get_tool_selector_prompt(tools, query, feedback=feedback, selected_tools=selected_tools)
        messages = [{"role": "user", "content": prompt}]
        start = perf_counter()
        response = await self.llm.generate(messages, model=model)
        elapsed = perf_counter() - start
        LOGGER.debug("Tool selection completed in %.2fs", elapsed)
        return response

    def _extract_tool_ids(self, response: str) -> list[int]:
        """Parse tool identifiers from an LLM response."""

        cleaned = response.strip()
        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```[a-zA-Z0-9]*\n", "", cleaned)
            cleaned = cleaned.rstrip("`").rstrip()

        match = re.search(r"\{[\s\S]*?\}", cleaned)
        if not match:
            return []

        data = json.loads(match.group(0))
        if isinstance(data, dict) and isinstance(data.get("tool_IDs"), list):
            return [int(value) for value in data["tool_IDs"] if isinstance(value, int)]
        return []

    async def select_tools_batch(self, query: str, batch_size: int = 5, model: str = "o4-mini") -> dict[str, list[int]]:
        """Select tools in parallel batches to stay within token limits."""

        if batch_size <= 0:
            raise ValueError("batch_size must be a positive integer")

        tool_batches = [tools[index : index + batch_size] for index in range(0, len(tools), batch_size)]
        coroutines = []
        for batch in tool_batches:
            batch_prompt = get_tool_selector_prompt(batch, query)
            messages = [{"role": "user", "content": batch_prompt}]
            coroutines.append(self.llm.generate(messages, model=model))

        start = perf_counter()
        responses = await asyncio.gather(*coroutines, return_exceptions=True)
        elapsed = perf_counter() - start
        LOGGER.debug("Batch tool selection completed in %.2fs", elapsed)

        selected_ids: set[int] = set()
        for response in responses:
            if isinstance(response, Exception):
                LOGGER.error("Tool batch selection failed: %s", response)
                continue
            selected_ids.update(self._extract_tool_ids(str(response)))

        ordered_ids = [tool_obj["id"] for tool_obj in tools if tool_obj["id"] in selected_ids]
        return {"tool_IDs": ordered_ids}
