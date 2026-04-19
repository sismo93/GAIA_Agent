from __future__ import annotations

import logging
from time import perf_counter
from typing import Any

from .llm import LLM
from .prompts.constraint_prompt import get_constraint_prompt


LOGGER = logging.getLogger(__name__)


class Constraint:
    """Generate constraint guidance for a user request."""

    def __init__(self, llm: LLM) -> None:
        self.llm = llm

    async def get_constraints(self, query: str, model: str = "o4-mini") -> Any:
        """Produce constraint suggestions for the provided query."""

        prompt = get_constraint_prompt(query)
        messages = [{"role": "user", "content": prompt}]
        start = perf_counter()
        response = await self.llm.generate(messages, model=model)
        elapsed = perf_counter() - start
        LOGGER.debug("Constraint generation completed in %.2fs", elapsed)
        return response
