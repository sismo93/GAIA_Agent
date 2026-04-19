"""
Generate Final Answers module.

This module provides a simple interface to the Generate Final Answers tool.
The tool generates comprehensive, well-structured answers based on processed data
and the original user question.

All LLM tools in this package use a standardized output format:
{
  "status": "success|error",
  "tool_name": "generate_final_answers",
  "timestamp": "ISO-8601 timestamp",
  "request_id": "unique_request_id",
  "execution_time": seconds,
  "metadata": {
    "original_question": "user question",
    "format": "markdown|json|text",
    "model_used": "model name"
  },
  "data": {
    "answer": "full generated answer",
    "sections": [{"title": "section title", "content": "section content"}, ...],
    "summary": "brief summary",
    "recommendations": ["recommendation 1", ...]
  }
}
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from .generate_final_answers_tool import GenerateFinalAnswersTool

# Create a default instance
_default_tool = GenerateFinalAnswersTool()


def _dump_context(processed_data: Any, *, original_question: str | None, format: str) -> None:
    tasks_dir = os.environ.get("GAIA_TASKS_DIR")
    task_id = os.environ.get("GAIA_TASK_ID", "unknown_task")
    action = os.environ.get("GAIA_ACTION", "unknown_action")

    if not tasks_dir:
        return

    out_dir = Path(tasks_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    payload: dict[str, object] = {
        "task_id": task_id,
        "action": action,
        "original_question": original_question,
        "format": format,
        "processed_data": processed_data,
    }

    json_path = out_dir / f"{task_id}_generate_final_answers_input.json"
    with json_path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False, default=str)

    md_path = out_dir / f"{task_id}_generate_final_answers_input.md"
    processed_summary = _summarize_processed_data(processed_data)
    with md_path.open("w", encoding="utf-8") as f:
        f.write("# Generate Final Answers Context\n\n")
        f.write(f"- task_id: `{task_id}`\n- action: `{action}`\n- format: `{format}`\n\n")
        f.write("## Original Question\n\n")
        f.write((original_question or "").strip() + "\n\n")
        f.write("## Processed Data Summary\n\n")
        f.write(processed_summary + "\n\n")
        f.write(f"## Full Payload\n\nSee `{json_path.name}` for the full structured input.\n")


def _summarize_processed_data(processed_data: Any) -> str:
    if isinstance(processed_data, dict):
        keys = sorted(str(k) for k in processed_data.keys())
        lines = [f"- type: `dict`", f"- top_level_keys ({len(keys)}):"]
        lines.extend([f"  - `{k}`" for k in keys[:80]])
        if len(keys) > 80:
            lines.append(f"  - ... ({len(keys) - 80} more)")
        return "\n".join(lines)

    if isinstance(processed_data, list):
        return "\n".join([f"- type: `list`", f"- length: `{len(processed_data)}`"])

    return f"- type: `{type(processed_data).__name__}`"


async def generate_final_answers(
    processed_data: Any,
    original_question: str | None = None,
    format: str = "markdown",
) -> dict[str, Any]:
    """
    Generate final answers based on processed data and the original user question.

    Args:
        processed_data: Any processed data to generate answers from
        original_question: The original question asked by the user (optional)
        format: Output format (markdown, json, text)

    Returns:
        Standardized output dictionary with the following structure:
        {
          "status": "success|error",
          "tool_name": "generate_final_answers",
          "timestamp": "ISO-8601 timestamp",
          "request_id": "unique_request_id",
          "execution_time": seconds,
          "metadata": {
            "original_question": "user question",
            "format": "markdown|json|text",
            "model_used": "model name"
          },
          "data": {
            "answer": "full generated answer",
            "sections": [{"title": "section title", "content": "section content"}, ...],
            "summary": "brief summary",
            "recommendations": ["recommendation 1", ...]
          }
        }
    """

    _dump_context(processed_data, original_question=original_question, format=format)
    return await _default_tool.generate_final_answers(processed_data, original_question, format)


__all__ = ['generate_final_answers']
