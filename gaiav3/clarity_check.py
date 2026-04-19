from __future__ import annotations

import json
import logging
import re
from time import perf_counter
from typing import Any, Awaitable, Callable

from .llm import LLM
from .prompts.clairity_check_prompt import get_clairity_check_prompt

LOGGER = logging.getLogger(__name__)


class ClarityCheck:
    """Gather clarifying information required to execute a plan."""

    def __init__(self, llm: LLM) -> None:
        self.llm = llm

    @staticmethod
    def _safe_extract_json(text: str) -> dict[str, Any]:
        cleaned = text.strip()
        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```[a-zA-Z0-9]*\n", "", cleaned)
            cleaned = cleaned.rstrip("`").rstrip()

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            pass

        match = re.search(r"\{[\s\S]*\}", cleaned)
        if not match:
            return {}
        candidate = match.group(0)
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            return {}

    async def run(
        self,
        user_request: str,
        selected_tools: dict[int, Any] | list[Any],
        *,
        previous_state: dict[str, Any] | None = None,
        max_rounds: int = 10,
        model: str = "o4-mini",
        answer_provider: Callable[[str], str | Awaitable[str]] | None = None,
    ) -> dict[str, Any]:
        """Iteratively obtain clarifications required for planning."""

        state = previous_state.copy() if isinstance(previous_state, dict) else {}
        last_result: dict[str, Any] = {}

        async def _prompt_user(question: str) -> str:
            if answer_provider is None:
                try:
                    return input(f"- {question}\n> ")
                except EOFError:
                    return ""
            response = answer_provider(question)
            if isinstance(response, Awaitable):
                response = await response
            return (response or "").strip()

        for round_index in range(max_rounds):
            prompt = get_clairity_check_prompt(
                selected_tools=selected_tools,
                user_request=user_request,
                previous_state=state or None,
            )
            messages = [{"role": "user", "content": prompt}]
            start = perf_counter()
            response = await self.llm.generate(messages, model=model)
            elapsed = perf_counter() - start
            LOGGER.debug("Clarity round %s completed in %.2fs", round_index, elapsed)

            result = self._safe_extract_json(str(response)) or {}

            is_complete = bool(result.get("is_complete", False))
            missing_information = result.get("missing_information") or []
            clarifying_questions = result.get("clarifying_questions") or []
            collected_information = result.get("collected_information") or {}
            stop_reason = result.get("stop_reason") or ("complete" if is_complete else "need_user_input")

            answers = state.get("answers") if isinstance(state.get("answers"), list) else []
            last_result = {
                "is_complete": is_complete,
                "missing_information": missing_information,
                "clarifying_questions": clarifying_questions,
                "collected_information": collected_information,
                "stop_reason": stop_reason,
                "answers": answers,
            }

            if is_complete:
                return last_result

            if clarifying_questions:
                LOGGER.info("Clarity check requires %d additional answers", len(clarifying_questions))
                fresh_answers: list[dict[str, str]] = []
                answered = {entry.get("question", "").strip() for entry in answers if isinstance(entry, dict)}

                for question in clarifying_questions:
                    if question.strip() in answered:
                        continue
                    user_answer = await _prompt_user(question)
                    fresh_answers.append({"question": question, "answer": user_answer})

                updated_answers = list(answers)
                updated_answers.extend(fresh_answers)
                state["answers"] = updated_answers
                continue

            LOGGER.debug("Clarity loop did not resolve requirements; retrying with stricter prompt.")
            state = state or last_result

        return last_result
