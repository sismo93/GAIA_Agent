"""Utility helpers for Gaia V3 pipeline."""

from __future__ import annotations

import json
import re
from typing import Any


def safe_extract_json(text: str) -> dict[str, Any]:
    """Extract the first JSON object found in a string and return it as dict."""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```[a-zA-Z0-9]*\n", "", cleaned)
        cleaned = cleaned.rstrip("`").rstrip()

    match = re.search(r"\{[\s\S]*\}", cleaned)
    if match:
        json_str = match.group(0)

        # Remove string concatenation artifacts introduced by some LLMs
        json_str = re.sub(r'"([^"]+)"\s*\+\s*"([^"]+)"', r'"\1\2"', json_str)
        for _ in range(3):
            old_json = json_str
            json_str = re.sub(r'"([^"]+)"\s*\+\s*"([^"]+)"', r'"\1\2"', json_str)
            if json_str == old_json:
                break

        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            # Best-effort; fall through to empty dict on failure
            return {}
    return {}


def format_query(query: str, clarity_check: Any) -> str:
    """Format the query for display, embedding raw Q&A from the clarity check."""

    clarity_obj: dict[str, Any] = {}
    if isinstance(clarity_check, str):
        try:
            clarity_obj = json.loads(clarity_check)
        except Exception:
            clarity_obj = {"raw": clarity_check}
    elif isinstance(clarity_check, dict):
        clarity_obj = clarity_check
    else:
        clarity_obj = {"raw": str(clarity_check)}

    answers = clarity_obj.get("answers") or []
    filtered_answers = []
    for qa in answers:
        answer_text = (qa.get("answer") or qa.get("user answer") or "").strip()
        if answer_text:
            filtered_answers.append(
                {
                    "question": qa.get("question") or qa.get("asked question") or "",
                    "answer": answer_text,
                }
            )

    if filtered_answers:
        qa_lines = []
        for i, qa in enumerate(filtered_answers, start=1):
            q = qa.get("question")
            a = qa.get("answer")
            qa_lines.append(f"Q{i}: {q}\nA{i}: {a}")
        qa_section = "\n\n".join(qa_lines)
    else:
        qa_section = json.dumps(clarity_obj.get("collected_information", clarity_obj), indent=2)

    ret = f"""
    ## User Query:
    {{query: {query}}}

    ## Clarifying Q&A (from clarity check):
    {qa_section}
    """
    return ret

__all__ = ["safe_extract_json", "format_query"]
