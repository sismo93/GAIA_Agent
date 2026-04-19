#!/usr/bin/env python3
"""
Understand Image Tool.

This LLM-based tool produces a structured understanding of an image by
passing the image directly to a multimodal model (via OpenRouter) alongside
the user's prompt.
"""

import json
import base64
from pathlib import Path
from typing import Any

from ...llm_tool_base import LLMToolBase


class UnderstandImageTool(LLMToolBase):
    """
    Tool for understanding images from textual context using LLM.
    """

    def __init__(self, env_file: str = None):
        super().__init__("understand_image", env_file)
        # Use OpenRouter with Gemini 2.5 Pro by default
        self.default_provider = "openrouter"
        self.default_model = "google/gemini-3-flash-preview"

    def search(self, query: str, **kwargs) -> dict[str, Any]:
        raise NotImplementedError("This tool doesn't support search operation")

    async def process(self,
                      prompt: str,
                      image: str,
                      detail_level: str = "concise") -> dict[str, Any]:
        return await self.execute_tool(
            self._understand,
            prompt=prompt,
            image=image,
            detail_level=detail_level
        )

    async def understand_image(self,
                               prompt: str,
                               image: str,
                               detail_level: str = "concise") -> dict[str, Any]:
        return await self.process(prompt=prompt, image=image, detail_level=detail_level)

    async def _understand(self,
                          prompt: str,
                          image: str,
                          detail_level: str = "concise") -> tuple[dict[str, Any], dict[str, Any]]:
        # Validate input image (URL or file path). If local file, convert to data URL.
        if not image or not isinstance(image, str):
            raise ValueError("image must be a non-empty string (URL or local file path)")

        image_url = image
        if not (image.lower().startswith("http://") or image.lower().startswith("https://") or image.lower().startswith("data:")):
            # Treat as local file path
            p = Path(image)
            if not p.exists() or not p.is_file():
                raise ValueError(f"Image path does not exist: {image}")
            ext = (p.suffix or ".jpg").lower().lstrip(".")
            if ext not in ("jpg", "jpeg", "png", "webp", "gif", "bmp"):
                ext = "jpg"
            mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext}"
            data = p.read_bytes()
            b64 = base64.b64encode(data).decode("ascii")
            image_url = f"data:{mime};base64,{b64}"

        # System and user messages with multimodal content
        system_msg = {
            "role": "system",
            "content": (
                "You are an expert vision assistant. Analyze the provided image and strictly return a single JSON "
                "object matching the required schema."
            ),
        }

        user_msg = {
            "role": "user",
            "content": [
                {"type": "text", "text": (
                    f"Task: {prompt}\n\nDetail level: {detail_level}. "
                    "Respond with a JSON object only (no markdown). Schema: {\n"
                    "  \"summary\": str, \"captions\": [str], \"objects\": [{\"name\": str, \"attributes\": [str], \"confidence\": float}],\n"
                    "  \"text\": str, \"tags\": [str], \"safety_assessment\": {\"nsfw\": bool, \"sensitive\": bool, \"reasons\": [str]},\n"
                    "  \"answers\": [{\"question\": str, \"answer\": str}]\n"
                    "}"
                )},
                {"type": "image_url", "image_url": {"url": image_url}},
            ],
        }

        # Call the LLM directly to pass multimodal content
        generated = await self.llm.generate(
            messages=[system_msg, user_msg],
            model=self.default_model,
        )

        # Parse JSON
        result = self.parse_json_response(generated)

        # Normalize fields
        data = {
            "summary": result.get("summary", ""),
            "captions": result.get("captions", []) or [],
            "objects": result.get("objects", []) or [],
            "text": result.get("text", ""),
            "tags": result.get("tags", []) or [],
            "safety_assessment": result.get("safety_assessment", {"nsfw": False, "sensitive": False, "reasons": []}),
            "answers": result.get("answers", []) or []
        }

        # Build metadata
        metadata = {
            "prompt": prompt,
            "detail_level": detail_level,
            "objects_identified_count": len(data["objects"]) if isinstance(data["objects"], list) else 0,
            "tags_count": len(data["tags"]) if isinstance(data["tags"], list) else 0,
            "model_used": self.default_model
        }

        return data, metadata


__all__ = ["UnderstandImageTool"]
