"""
Extract Data module.

This module provides a simple interface to the Extract Data tool.
It accepts arbitrary input data (file path, long text/markdown, JSON, HTML, etc.)
and a target description or schema to extract, producing a standardized JSON output.

Standardized output format:
{
  "status": "success|error",
  "tool_name": "extract_data",
  "timestamp": "ISO-8601 timestamp",
  "request_id": "uuid",
  "execution_time": seconds,
  "metadata": {
    "input_kind": "file|text|json|html|other",
    "input_details": {"path": "...", "size_bytes": 123, "preview": "..."},
    "target_description": "...",
    "schema_hint_present": true,
    "max_items": 50,
    "model_used": "model name"
  },
  "data": {
    "extracted_items": [ { /* extracted objects */ } ],
    "notes": "optional notes from the LLM about ambiguities or assumptions"
  }
}
"""

from typing import Any, Optional, Union

from .extract_data_tool import ExtractDataTool

# Default instance
_default_tool = ExtractDataTool()

async def extract_data(input_data: Any,
                       target: Union[str, dict[str, Any]],
                       system_prompt: Optional[str] = None,
                       max_items: Optional[int] = None,
                       schema_hint: Optional[dict[str, Any]] = None) -> dict[str, Any]:
    """
    Extract target information from arbitrary input using an LLM.

    Args:
        input_data: The data to extract from. Can be a file path, long text/markdown, JSON/dict, list, or HTML string.
        target: A string description (e.g., "names of astronauts") or a JSON schema-like dict for the target object(s).
        system_prompt: Optional system prompt to steer extraction (overrides default if provided).
        max_items: Optional cap on the number of items to extract.
        schema_hint: Optional JSON-like dict specifying field names/types to guide structured extraction.

    Returns:
        Standardized output dictionary.
    """
    return await _default_tool.extract_data(
        input_data=input_data,
        target=target,
        system_prompt=system_prompt,
        max_items=max_items,
        schema_hint=schema_hint,
    )


__all__ = ["extract_data"]

