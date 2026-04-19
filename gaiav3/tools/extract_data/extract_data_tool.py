#!/usr/bin/env python3
"""
Extract Data Tool.

Extracts structured information from arbitrary input (file, text, JSON, HTML, etc.)
based on a target description or schema using an LLM.
"""

import os
import json
from pathlib import Path
from typing import Any, Optional, Union

from ...llm_tool_base import LLMToolBase


class ExtractDataTool(LLMToolBase):
    """
    Tool for extracting structured data using LLM guidance.
    """

    def __init__(self, env_file: str = None):
        super().__init__("extract_data", env_file)

    def search(self, query: str, **kwargs) -> dict[str, Any]:
        raise NotImplementedError("This tool doesn't support search operation")

    async def process(self,
                      input_data: Any,
                      target: Union[str, dict[str, Any]],
                      system_prompt: Optional[str] = None,
                      max_items: Optional[int] = None,
                      schema_hint: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        return await self.execute_tool(
            self._extract,
            input_data=input_data,
            target=target,
            system_prompt=system_prompt,
            max_items=max_items,
            schema_hint=schema_hint,
        )

    async def extract_data(self,
                           input_data: Any,
                           target: Union[str, dict[str, Any]],
                           system_prompt: Optional[str] = None,
                           max_items: Optional[int] = None,
                           schema_hint: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        return await self.process(input_data, target, system_prompt, max_items, schema_hint)

    def _read_input(self, input_data: Any) -> tuple[str, str, dict[str, Any]]:
        """Return (content_str, input_kind, details) given arbitrary input."""
        # File path
        if isinstance(input_data, str) and Path(input_data).exists():
            p = Path(input_data)
            try:
                raw = p.read_bytes()
                try:
                    content = raw.decode("utf-8", errors="replace")
                except Exception:
                    content = str(raw)
                return content, "file", {
                    "path": str(p),
                    "size_bytes": p.stat().st_size,
                    "preview": content[:500]
                }
            except Exception as e:
                return f"<failed to read file: {e}>", "file", {"path": str(p), "error": str(e)}

        # JSON-like
        if isinstance(input_data, (dict, list)):
            content = json.dumps(input_data, indent=2, ensure_ascii=False)
            return content, "json", {"preview": content[:500]}

        # Plain string (text/markdown/HTML)
        content = str(input_data)
        kind = "text"
        # Basic heuristic for HTML
        if "<html" in content.lower() or "</body>" in content.lower():
            kind = "html"
        return content, kind, {"preview": content[:500]}

    async def _extract(self,
                       input_data: Any,
                       target: Union[str, dict[str, Any]],
                       system_prompt: Optional[str] = None,
                       max_items: Optional[int] = None,
                       schema_hint: Optional[dict[str, Any]] = None) -> tuple[dict[str, Any], dict[str, Any]]:
        # Normalize and read input
        content_str, input_kind, details = self._read_input(input_data)

        # Target description
        if isinstance(target, dict):
            target_desc = json.dumps(target, indent=2, ensure_ascii=False)
        else:
            target_desc = str(target)

        # Optional schema hint
        schema_hint_str = json.dumps(schema_hint, indent=2, ensure_ascii=False) if schema_hint else None

        # Assistant prompt
        assistant_prompt = system_prompt or (
            "You are a precise information extraction assistant. Extract only what is asked, "
            "be consistent, and return valid JSON with the required fields."
        )

        # User prompt with constraints
        user_prompt = f"""
# EXTRACTION TASK
- Target to extract: {target_desc}
- Max items: {max_items if max_items is not None else "no limit"}
- Input kind: {input_kind}
{"- Schema hint (preferred output fields/types):\n" + schema_hint_str if schema_hint_str else ""}

# SOURCE CONTENT (verbatim, may be long)
{content_str}

# REQUIRED OUTPUT FORMAT (JSON only)
{{
  "extracted_items": [
    {{ /* one extracted object per item; follow the schema hint if provided */ }}
  ],
  "notes": "optional notes about ambiguities or assumptions"
}}

# RULES
- Return only a single valid JSON object (no markdown, no surrounding text).
- If nothing is found, return an empty list for extracted_items.
- Do not hallucinate; extract only what appears in the source.
"""

        # Generate content
        generated = await self.generate_content(
            assistant_prompt,
            user_prompt,
            model=self.default_model,
        )

        # Parse JSON
        result = self.parse_json_response(generated)

        # Normalize output
        items = result.get("extracted_items", [])
        data = {
            "extracted_items": items if isinstance(items, list) else [],
            "notes": result.get("notes", "") or "",
        }

        metadata = {
            "input_kind": input_kind,
            "input_details": details,
            "target_description": target_desc if isinstance(target, str) else "schema_object",
            "schema_hint_present": schema_hint is not None,
            "max_items": max_items,
            "model_used": self.default_model,
        }

        return data, metadata


__all__ = ["ExtractDataTool"]
