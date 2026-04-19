from __future__ import annotations

import logging
from time import perf_counter
from typing import Any

from .llm import LLM
from .prompts.verifier_prompt import get_verifier_prompt

LOGGER = logging.getLogger(__name__)


class PlanVerifier:
    """Evaluate candidate plans for correctness and safety."""

    def __init__(self, llm: LLM) -> None:
        self.llm = llm

    async def verify_plan(self, query: str, plan: Any, constraints: Any, model: str = "o4-mini") -> Any:
        prompt = get_verifier_prompt(query, plan, constraints)
        messages = [{"role": "user", "content": prompt}]
        start = perf_counter()
        response = await self.llm.generate(messages, model=model)
        elapsed = perf_counter() - start
        LOGGER.debug("Plan verification completed in %.2fs", elapsed)
        return response
