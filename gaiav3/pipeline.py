"""High-level Gaia V3 pipeline API.

This module exposes a reusable interface for generating plans and executing them
programmatically without relying on the interactive CLI in ``main.py``.

Implementation is staged: helper utilities and tool registry have been
externalized, and the full pipeline abstraction will be completed in subsequent
steps of this refactor.
"""

from __future__ import annotations

import asyncio
import inspect
import json
import logging
import os
from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable, Optional, Sequence, Union

from dotenv import load_dotenv

from .clarity_check import ClarityCheck
from .constraint import Constraint
from .planner import QueryDecomposer
from .prompts.tool_selector_prompt import tools as AVAILABLE_TOOLS
from .tool_selector import ToolSelector
from .verifier import PlanVerifier

from .execution.tool_executor import ToolExecutor

from .llm import LLM

from .tool_registry import TOOL_REGISTRY
from .utils import format_query, safe_extract_json
from .defaults import (
    iteration_logger_default,
    save_plan_default,
    visualize_plan_default,
)

load_dotenv()

logger = logging.getLogger(__name__)


DEFAULT_MODELS = {
    "tool_selector": "openai/gpt-oss-120b",
    "clarity": "openai/gpt-oss-120b",
    "planner": "openai/gpt-oss-120b",
    "constraint": "openai/gpt-oss-120b",
    "verifier": "openai/gpt-oss-120b",
}


@dataclass
class PlanGenerationResult:
    """Structured information returned by ``generate_plan``."""

    plan: dict[str, Any]
    constraints: Any
    score: Optional[float] = None
    verifier_feedback: Optional[dict[str, Any]] = None
    clarity: Optional[dict[str, Any]] = None
    tool_selection: Optional[dict[str, Any]] = None
    iterations: list[dict[str, Any]] = field(default_factory=list)
    problem: Optional[str] = None
    augmented_problem: Optional[str] = None
    selected_iteration: Optional[int] = None


@dataclass
class ExecutionResult:
    """Summary produced after executing a plan."""

    executor: ToolExecutor
    results: dict[str, Any]
    final_answer: Optional[str]
    completed_tasks: list[str]
    failed_tasks: list[str]
    context_dir: str
    tasks_dir: str
    summary_path: Optional[str] = None


class GaiaV3Pipeline:
    """Facade for orchestrating Gaia V3 planning and execution steps."""

    def __init__(
        self,
        *,
        tool_registry: Optional[dict[str, Callable]] = None,
        llm: Optional[LLM] = None,
        llm_provider: str = "openrouter",
        models: Optional[dict[str, str]] = None,
    ) -> None:
        self._tool_registry = tool_registry or TOOL_REGISTRY
        self._llm = llm or LLM(provider=llm_provider)
        self._planner = QueryDecomposer(self._llm)
        self._constraint = Constraint(self._llm)
        self._verifier = PlanVerifier(self._llm)
        self._selector = ToolSelector(self._llm)
        self._clarifier = ClarityCheck(self._llm)

        self._available_tools = AVAILABLE_TOOLS
        self._models = {**DEFAULT_MODELS}
        if models:
            self._models.update(models)

    @staticmethod
    async def _maybe_call(callback: Optional[Callable], *args: Any, **kwargs: Any) -> Any:
        if callback is None:
            return None
        result = callback(*args, **kwargs)
        if inspect.isawaitable(result):
            return await result
        return result

    def _normalize_plan(self, plan: Any) -> dict[str, Any]:
        if isinstance(plan, dict):
            return plan
        if isinstance(plan, str):
            parsed = safe_extract_json(plan)
            if isinstance(parsed, dict):
                return parsed
        return {}

    def _coerce_plan(self, plan: Union[PlanGenerationResult, dict[str, Any], str]) -> dict[str, Any]:
        if isinstance(plan, PlanGenerationResult):
            candidate = plan.plan
        else:
            candidate = plan

        normalized = self._normalize_plan(candidate)
        if not isinstance(normalized, dict) or "tasks" not in normalized:
            raise ValueError("Plan does not have the expected structure 'dict' with a 'tasks' key")
        return normalized

    def _extract_tool_ids(self, response: Union[str, dict[str, Any]]) -> list[int]:
        if isinstance(response, dict):
            ids = response.get("tool_IDs", [])
            return [int(x) for x in ids if isinstance(x, int)]
        try:
            return self._selector._extract_tool_ids(str(response))
        except Exception:
            return []

    def _resolve_tools(self, tool_ids: Sequence[int]) -> dict[int, Any]:
        resolved: dict[int, Any] = {}
        for tool_id in tool_ids:
            str_id = str(tool_id)
            if str_id in self._available_tools:
                resolved[tool_id] = self._available_tools[str_id]
        return resolved

    def _extract_final_answer(self, tool_executor: ToolExecutor) -> Optional[str]:
        def extract_answer(output: Any) -> Optional[str]:
            if isinstance(output, str) and output.strip():
                return output.strip()
            if isinstance(output, dict):
                answer = output.get("answer")
                if isinstance(answer, str) and answer.strip():
                    return answer.strip()
            return None

        tasks = getattr(tool_executor, "tasks", [])
        for task in reversed(tasks):
            if getattr(task, "action", None) != "generate_final_answers":
                continue
            if task.id not in tool_executor.completed_tasks:
                continue
            output = tool_executor.store.task_outputs.get(task.id)
            answer = extract_answer(output)
            if answer:
                return answer

        for task_id in sorted(tool_executor.completed_tasks, reverse=True):
            output = tool_executor.store.task_outputs.get(task_id)
            answer = extract_answer(output)
            if answer:
                return answer

        return None

    async def _generate_and_verify(
        self,
        problem: str,
        tool_ids: Sequence[int],
        *,
        models: dict[str, str],
        existing_plan: Optional[Any] = None,
    ) -> dict[str, Any]:
        generation_coroutines = []
        if existing_plan is None:
            generation_coroutines.append(
                self._planner.decompose_query(problem, list(tool_ids), model=models["planner"])
            )
        else:
            generation_coroutines.append(asyncio.sleep(0, result=existing_plan))
        generation_coroutines.append(
            self._constraint.get_constraints(problem, model=models["constraint"])
        )

        raw_plan, constraints = await asyncio.gather(*generation_coroutines)

        verification_response = await self._verifier.verify_plan(
            problem,
            raw_plan,
            constraints,
            model=models["verifier"],
        )
        verification_json = safe_extract_json(str(verification_response))
        score = verification_json.get("score", float("-inf"))

        plan_feedback = verification_json.get("plan_feedback")
        tools_feedback = verification_json.get("tools_feedback")

        normalized_plan = self._normalize_plan(raw_plan)

        return {
            "plan": normalized_plan,
            "plan_raw": raw_plan,
            "constraints": constraints,
            "verification_raw": verification_response,
            "verification": verification_json,
            "score": score,
            "plan_feedback": plan_feedback,
            "tools_feedback": tools_feedback,
        }

    async def generate_plan(
        self,
        problem: str,
        *,
        evaluate: Optional[Callable[[PlanGenerationResult], Union[Any, Awaitable[Any]]]] = None,
        claritycheck: Optional[Callable[[str, dict[int, Any]], Union[Any, Awaitable[Any]]]] = None,
        clarity_answers: Optional[Callable[[str], Union[str, Awaitable[str]]]] = None,
        save_plan: Optional[Callable[[PlanGenerationResult], Union[Any, Awaitable[Any]]]] = None,
        visualize: Optional[Callable[[PlanGenerationResult], Union[Any, Awaitable[Any]]]] = None,
        threshold: float = 0,
        max_iterations: int = 6,
        models: Optional[dict[str, str]] = None,
        iteration_callback: Optional[Callable[[dict[str, Any]], Union[Any, Awaitable[Any]]]] = None,
        tool_selection_kwargs: Optional[dict[str, Any]] = None,
        selected_tools: Optional[Union[dict[int, Any], Sequence[int]]] = None,
        return_iterations: bool = True,
    ) -> PlanGenerationResult:
        models_cfg = {**self._models}
        if models:
            models_cfg.update(models)

        iteration_callback_fn = iteration_callback or iteration_logger_default
        save_plan_fn = save_plan or save_plan_default
        visualize_fn = visualize or visualize_plan_default

        tool_selection_history: list[dict[str, Any]] = []

        selector_kwargs = dict(tool_selection_kwargs or {})
        selector_model = selector_kwargs.pop("model", models_cfg["tool_selector"])

        current_tools: dict[int, Any]
        current_tool_ids: list[int]
        tool_selection_raw: Any = None

        if selected_tools:
            if isinstance(selected_tools, dict):
                current_tools = selected_tools
                current_tool_ids = [int(k) for k in selected_tools.keys()]
            else:
                current_tool_ids = [int(k) for k in selected_tools]
                current_tools = self._resolve_tools(current_tool_ids)
            tool_selection_raw = {"source": "caller"}
        else:
            tools_response = await self._selector.select_tools(
                problem,
                model=selector_model,
                **selector_kwargs,
            )
            tool_selection_raw = tools_response
            current_tool_ids = self._extract_tool_ids(tools_response)
            current_tools = self._resolve_tools(current_tool_ids)
            if not current_tool_ids:
                logger.warning("Tool selection returned no tool IDs; continuing with empty set.")

        tool_selection_history.append(
            {
                "iteration": 0,
                "tool_ids": list(current_tool_ids),
                "tools": current_tools,
                "raw": tool_selection_raw,
            }
        )

        if claritycheck:
            clarity_result = await self._maybe_call(claritycheck, problem, current_tools)
        else:
            clarity_result = await self._clarifier.run(
                problem,
                current_tools,
                model=models_cfg["clarity"],
                answer_provider=clarity_answers,
            )

        augmented_problem = format_query(problem, clarity_result or {})

        attempts: list[dict[str, Any]] = []
        best_attempt: Optional[dict[str, Any]] = None
        final_attempt: Optional[dict[str, Any]] = None

        attempt = await self._generate_and_verify(
            augmented_problem,
            current_tool_ids,
            models=models_cfg,
        )
        attempt_record = {
            "iteration": 0,
            "tool_ids": list(current_tool_ids),
            "tools": current_tools,
            **attempt,
            "tool_selection_raw": tool_selection_raw,
        }
        attempts.append(attempt_record)
        await self._maybe_call(iteration_callback_fn, attempt_record)

        best_attempt = attempt_record
        final_attempt = attempt_record if attempt_record["score"] > threshold else None

        tools_feedback = attempt_record.get("tools_feedback")

        iteration = 0
        while final_attempt is None and iteration < max_iterations:
            iteration += 1

            selector_iter_kwargs = dict(tool_selection_kwargs or {})
            if tools_feedback:
                selector_iter_kwargs.setdefault("feedback", tools_feedback)
            selector_iter_kwargs.setdefault("selected_tools", current_tools)
            iter_model = selector_iter_kwargs.pop("model", models_cfg["tool_selector"])

            tools_response = await self._selector.select_tools(
                augmented_problem,
                model=iter_model,
                **selector_iter_kwargs,
            )

            next_tool_ids = self._extract_tool_ids(tools_response)
            if not next_tool_ids:
                logger.warning("Iterative tool selection returned no tool IDs; reusing previous selection.")
                next_tool_ids = list(current_tool_ids)
            next_tools = self._resolve_tools(next_tool_ids)

            tool_selection_history.append(
                {
                    "iteration": iteration,
                    "tool_ids": list(next_tool_ids),
                    "tools": next_tools,
                    "raw": tools_response,
                    "feedback": tools_feedback,
                }
            )

            current_tool_ids = next_tool_ids
            current_tools = next_tools

            attempt = await self._generate_and_verify(
                augmented_problem,
                current_tool_ids,
                models=models_cfg,
            )

            attempt_record = {
                "iteration": iteration,
                "tool_ids": list(current_tool_ids),
                "tools": current_tools,
                **attempt,
                "tool_selection_raw": tools_response,
            }
            attempts.append(attempt_record)
            await self._maybe_call(iteration_callback_fn, attempt_record)

            if best_attempt is None or attempt_record["score"] > best_attempt["score"]:
                best_attempt = attempt_record

            if attempt_record["score"] > threshold:
                final_attempt = attempt_record
                break

            tools_feedback = attempt_record.get("tools_feedback")

        if final_attempt is None:
            final_attempt = best_attempt if best_attempt is not None else attempts[-1]

        verifier_feedback = {
            "raw": final_attempt.get("verification_raw"),
            "parsed": final_attempt.get("verification"),
            "plan_feedback": final_attempt.get("plan_feedback"),
            "tools_feedback": final_attempt.get("tools_feedback"),
        }

        result = PlanGenerationResult(
            plan=final_attempt.get("plan") or {},
            constraints=final_attempt.get("constraints"),
            score=final_attempt.get("score"),
            verifier_feedback=verifier_feedback,
            clarity=clarity_result,
            tool_selection={
                "history": tool_selection_history,
                "final_tool_ids": final_attempt.get("tool_ids"),
                "final_tools": final_attempt.get("tools"),
            },
            iterations=attempts if return_iterations else [],
            problem=problem,
            augmented_problem=augmented_problem,
            selected_iteration=final_attempt.get("iteration"),
        )

        await self._maybe_call(evaluate, result)
        await self._maybe_call(save_plan_fn, result)
        await self._maybe_call(visualize_fn, result)

        return result

    async def execute(
        self,
        plan: Union[PlanGenerationResult, dict[str, Any], str],
        *,
        problem: Optional[str] = None,
        tool_registry: Optional[dict[str, Callable]] = None,
        context_dir: Optional[str] = None,
        before_execute: Optional[Callable[[ToolExecutor], Union[Any, Awaitable[Any]]]] = None,
        after_execute: Optional[Callable[[ToolExecutor], Union[Any, Awaitable[Any]]]] = None,
        answer_extractor: Optional[Callable[[ToolExecutor], Union[str, Awaitable[str]]]] = None,
    ) -> ExecutionResult:
        plan_dict = self._coerce_plan(plan)
        user_query = problem
        if user_query is None and isinstance(plan, PlanGenerationResult):
            user_query = plan.problem or plan.augmented_problem
        user_query = user_query or "Gaia V3 Plan Execution"

        context_path = context_dir or "context"
        tasks_path = os.path.join(context_path, "tasks")
        os.makedirs(context_path, exist_ok=True)
        os.makedirs(tasks_path, exist_ok=True)

        registry = tool_registry or self._tool_registry

        executor = ToolExecutor(
            plan=plan_dict,
            user_query=user_query,
            tool_registry=registry,
            context_dir=context_path,
        )

        await self._maybe_call(before_execute, executor)

        execution_results = await executor.execute_plan()

        await self._maybe_call(after_execute, executor)

        summary_path = getattr(executor, "last_summary_path", None)

        if answer_extractor:
            final_answer = await self._maybe_call(answer_extractor, executor)
        else:
            final_answer = self._extract_final_answer(executor)

        return ExecutionResult(
            executor=executor,
            results=execution_results,
            final_answer=final_answer,
            completed_tasks=sorted(list(executor.completed_tasks)),
            failed_tasks=sorted(list(executor.failed_tasks)),
            context_dir=executor.context_dir,
            tasks_dir=executor.tasks_dir,
            summary_path=summary_path,
        )


async def generate_plan(problem: str, **kwargs: Any) -> PlanGenerationResult:
    pipeline = GaiaV3Pipeline(**kwargs.pop("pipeline_options", {}))
    return await pipeline.generate_plan(problem, **kwargs)


async def execute(plan: Union[PlanGenerationResult, dict[str, Any], str], **kwargs: Any) -> ExecutionResult:
    pipeline = GaiaV3Pipeline(**kwargs.pop("pipeline_options", {}))
    return await pipeline.execute(plan, **kwargs)


__all__ = [
    "GaiaV3Pipeline",
    "PlanGenerationResult",
    "ExecutionResult",
    "generate_plan",
    "execute",
]
