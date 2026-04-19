"""
Understand Image module.

This module provides a simple interface to the Understand Image tool.
The tool sends the image (URL or local file path) to a multimodal LLM with a prompt
and returns a structured understanding.

Standardized output format:
{
  "status": "success|error",
  "tool_name": "understand_image",
  "timestamp": "ISO-8601 timestamp",
  "request_id": "uuid",
  "execution_time": seconds,
  "metadata": {
    "prompt": "original prompt",
    "detail_level": "concise|detailed",
    "context_type": "str|list|dict",
    "objects_identified_count": int,
    "tags_count": int,
    "model_used": "model name"
  },
  "data": {
    "summary": "one-paragraph description",
    "captions": ["short captions"],
    "objects": [{"name": str, "attributes": [str], "confidence": 0-1.0}],
    "text": "OCR or textual content if present",
    "tags": [str],
    "safety_assessment": {"nsfw": bool, "sensitive": bool, "reasons": [str]},
    "answers": [{"question": str, "answer": str}]
  }
}
"""

from typing import Any

from .understand_image_tool import UnderstandImageTool

# Default instance
_default_tool = UnderstandImageTool()

async def understand_image(prompt: str,
                           image: str,
                           detail_level: str = "concise") -> dict[str, Any]:
    """
    Understand an image using a multimodal LLM.

    Args:
        prompt: Task instructions (what to extract/understand/answer about the image).
        image: Either a public URL (http/https) or a local file path to the image.
        detail_level: "concise" or "detailed" description depth.

    Returns:
        Standardized output dictionary.
    """
    return await _default_tool.understand_image(prompt=prompt,
                                                image=image,
                                                detail_level=detail_level)


__all__ = ["understand_image"]
