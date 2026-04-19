"""
Serp Tool

This module provides the Serp and a functional interface.
"""

#!/usr/bin/env python3
"""
SERP (Search Engine Results Page) search tool consumer.
"""

import logging
import os
from typing import Any, Optional

logger = logging.getLogger(__name__)

try:
    # When imported as a module
    from ..base_tool_async import BaseToolAsync
    from ..understand_image.understand_image import (
        understand_image as run_understand_image,
    )
except ImportError:
    # When run directly
    import sys

    sys.path.append(os.path.dirname(os.path.dirname(__file__)))
    from base_tool_async import BaseToolAsync
    from understand_image.understand_image import (
        understand_image as run_understand_image,
    )


class SerpTool(BaseToolAsync):
    """
    Tool for searching multiple search engines using the SERP API.
    """

    def __init__(self,
                base_url: str = None,
                timeout: int = 3600,  # Increased timeout for Zyte proxy
                brave_api_key: Optional[str] = None,
                zyte_api_key: Optional[str] = None,
                env_file: str = None):
        """
        Initialize the SERP search tool.

        Args:
            base_url: Base URL for the SERP API
            timeout: Default request timeout in seconds
            brave_api_key: API key for Brave search
            zyte_api_key: API key for Zyte proxy service (recommended for reliable results)
            env_file: Path to .env file

        Note:
            The Zyte API key is important for reliable results as it uses proxies to avoid being blocked.
        """
        # Get base URL from environment variable if not provided
        if base_url is None:
            base_url = os.environ.get("SERP_BASE_URL", "http://78.47.100.16:9281")
        
        # Initialize base class (this will load environment variables)
        super().__init__(base_url, timeout, env_file)

        # Get API keys from parameters or environment variables
        self.brave_api_key = brave_api_key or os.environ.get("BRAVE_API_KEY", "")
        self.zyte_api_key = zyte_api_key or os.environ.get("ZYTE_API_KEY", "")

    def _normalize_image_value(self, value: Any) -> list[str]:
        """Extract image references from potentially nested structures."""
        if not value:
            return []

        if isinstance(value, str):
            return [value]

        if isinstance(value, dict):
            possible_keys = [
                "url",
                "image_url",
                "image",
                "path",
                "href",
                "thumbnail",
                "thumbnail_url",
                "original",
                "contentUrl",
                "content_url",
            ]
            for key in possible_keys:
                nested = value.get(key)
                if nested:
                    return self._normalize_image_value(nested)
            return []

        if isinstance(value, (list, tuple, set)):
            images: list[str] = []
            for item in value:
                images.extend(self._normalize_image_value(item))
            return images

        return []

    def _normalize_context_values(self, value: Any) -> list[str]:
        """Turn context hints into flat string fragments."""
        if not value:
            return []

        if isinstance(value, str):
            return [value]

        if isinstance(value, dict):
            fragments: list[str] = []
            for key, item in value.items():
                if item:
                    fragments.append(f"{key}: {item}")
            return fragments

        if isinstance(value, (list, tuple, set)):
            fragments: list[str] = []
            for item in value:
                fragments.extend(self._normalize_context_values(item))
            return fragments

        return [str(value)]

    def _collect_image_inputs(self, params: dict[str, Any]) -> tuple[list[str], str]:
        """Extract image sources and optional context from tool parameters."""
        single_image_keys = [
            "image",
            "image_url",
            "input_image",
            "image_path",
        ]
        multi_image_keys = [
            "images",
            "image_urls",
            "input_images",
        ]
        context_keys = [
            "image_context",
            "image_prompt",
            "image_text",
            "image_description",
            "image_context_text",
        ]

        images: list[str] = []
        for key in single_image_keys:
            if key in params:
                images.extend(self._normalize_image_value(params.pop(key)))

        for key in multi_image_keys:
            if key in params:
                images.extend(self._normalize_image_value(params.pop(key)))

        context_fragments: list[str] = []
        for key in context_keys:
            if key in params:
                context_fragments.extend(self._normalize_context_values(params.pop(key)))

        context_text = " ".join(fragment.strip() for fragment in context_fragments if fragment).strip()
        unique_images = [img for idx, img in enumerate(images) if img and img not in images[:idx]]

        return unique_images, context_text

    def _build_transcription_prompt(self, base_query: str, extra_context: str) -> str:
        prompt_parts = [
            "Transcribe all legible text in the image, describe notable visual details that could aid a web search, and identify any humans by name whenever possible.",
        ]
        if extra_context:
            prompt_parts.append(f"Additional context: {extra_context}")
        if base_query:
            prompt_parts.append(f"Search objective: {base_query}")
        return " ".join(prompt_parts)

    def _extract_transcription_snippet(self, response: dict[str, Any]) -> str:
        if not isinstance(response, dict):
            return ""

        if response.get("status") != "success":
            return ""

        data = response.get("data") or {}
        fragments: list[str] = []

        for key in ("text", "summary"):
            value = data.get(key)
            if isinstance(value, str) and value.strip():
                fragments.append(value.strip())

        captions = data.get("captions")
        if isinstance(captions, list):
            for caption in captions:
                if isinstance(caption, str) and caption.strip():
                    fragments.append(caption.strip())

        answers = data.get("answers")
        if isinstance(answers, list):
            for answer in answers:
                if isinstance(answer, dict):
                    question = answer.get("question")
                    ans = answer.get("answer")
                    if isinstance(ans, str) and ans.strip():
                        if isinstance(question, str) and question.strip():
                            fragments.append(f"{question.strip()}: {ans.strip()}")
                        else:
                            fragments.append(ans.strip())
                elif isinstance(answer, str) and answer.strip():
                    fragments.append(answer.strip())

        objects = data.get("objects")
        if isinstance(objects, list):
            object_descriptions: list[str] = []
            for obj in objects:
                if not isinstance(obj, dict):
                    continue
                name = obj.get("name")
                if not name:
                    continue
                attrs = obj.get("attributes")
                if isinstance(attrs, list) and attrs:
                    attr_text = ", ".join(str(attr) for attr in attrs if attr)
                    object_descriptions.append(f"{name} ({attr_text})" if attr_text else str(name))
                else:
                    object_descriptions.append(str(name))
            if object_descriptions:
                fragments.append("Objects: " + "; ".join(object_descriptions))

        tags = data.get("tags")
        if isinstance(tags, list):
            tag_text = ", ".join(str(tag) for tag in tags if tag)
            if tag_text:
                fragments.append("Tags: " + tag_text)

        snippet = " ".join(fragment for fragment in fragments if fragment)
        if len(snippet) > 600:
            snippet = snippet[:597].rsplit(" ", 1)[0] + "..."

        return snippet.strip()

    async def _augment_query_with_images(self,
                                         query: str,
                                         images: list[str],
                                         extra_context: str) -> tuple[str, list[str]]:
        """Generate transcriptions and return augmented query plus raw snippets."""
        if not images:
            return query, []

        transcriptions: list[str] = []
        for index, image in enumerate(images, start=1):
            prompt = self._build_transcription_prompt(query, extra_context)
            try:
                response = await run_understand_image(
                    prompt=prompt,
                    image=image,
                    detail_level="concise",
                )
            except Exception as exc:
                logger.warning("UnderstandImage failed for image %s: %s", image, exc)
                continue

            if response.get("status") != "success":
                logger.warning(
                    "UnderstandImage returned status '%s' for image %s",
                    response.get("status"),
                    image,
                )
                continue

            snippet = self._extract_transcription_snippet(response)
            if snippet:
                transcriptions.append(f"[Image {index}] {snippet}")
            else:
                logger.debug("UnderstandImage returned no snippet for image %s", image)

        if not transcriptions:
            return query, []

        addition = " " + " ".join(transcriptions)
        augmented_query = (query or "").strip()
        augmented_query = (augmented_query + addition).strip()

        return augmented_query, transcriptions

    def _trim_text(self, text: str, max_len: int = 1200) -> str:
        if not isinstance(text, str):
            return ""
        cleaned = text.strip()
        if len(cleaned) <= max_len:
            return cleaned
        truncated = cleaned[:max_len]
        if " " in truncated:
            truncated = truncated.rsplit(" ", 1)[0]
        return truncated + "..."

    def _build_result_context(self, result: dict[str, Any]) -> str:
        if not isinstance(result, dict):
            return ""

        parts: list[str] = []

        description = result.get("description") or result.get("snippet")
        if isinstance(description, str) and description.strip():
            parts.append(f"Description: {self._trim_text(description, 600)}")

        main_content = result.get("main_content")
        if isinstance(main_content, str) and main_content.strip():
            parts.append(f"Main content excerpt: {self._trim_text(main_content, 800)}")

        extra = result.get("extract") or result.get("summary")
        if isinstance(extra, str) and extra.strip():
            parts.append(f"Additional summary: {self._trim_text(extra, 400)}")

        return " ".join(parts)

    def _build_result_image_prompt(self,
                                   base_query: str,
                                   result: dict[str, Any],
                                   context: str) -> str:
        title = result.get("title") if isinstance(result, dict) else None
        prompt_parts = [
            "Transcribe all readable text from the image, summarize key visual details relevant to the search result, and identify any humans by name whenever possible.",
        ]

        if base_query:
            prompt_parts.append(f"Primary query: {base_query}")

        if isinstance(title, str) and title.strip():
            prompt_parts.append(f"Result title: {title.strip()}")

        if context:
            prompt_parts.append(f"Context: {context}")

        prompt_parts.append("Respond using the structured JSON schema described in the system instructions.")
        return " ".join(prompt_parts)

    def _is_supported_image_format(self, image: str) -> bool:
        if not isinstance(image, str) or not image:
            return False

        lowered = image.lower()
        if lowered.startswith("data:image/"):
            return True

        supported_ext = (".jpg", ".jpeg", ".png", ".webp")
        return any(lowered.endswith(ext) for ext in supported_ext)

    async def _analyze_image_with_context(self,
                                          image_url: str,
                                          prompt: str,
                                          cache: dict[str, dict[str, Any]] | None = None) -> dict[str, Any] | None:
        if cache is not None and image_url in cache:
            return cache[image_url]

        try:
            response = await run_understand_image(
                prompt=prompt,
                image=image_url,
                detail_level="concise",
            )
        except Exception as exc:
            logger.warning("UnderstandImage failed while processing result image %s: %s", image_url, exc)
            payload = {
                "status": "error",
                "error": str(exc),
                "image_source": image_url,
            }
            if cache is not None:
                cache[image_url] = payload
            return payload

        if not isinstance(response, dict):
            logger.warning("UnderstandImage returned unexpected payload for %s", image_url)
            payload = {
                "status": "error",
                "error": "Unexpected response format from understand_image",
                "image_source": image_url,
            }
            if cache is not None:
                cache[image_url] = payload
            return payload

        if response.get("status") != "success":
            logger.warning(
                "UnderstandImage returned non-success status for %s: %s",
                image_url,
                response.get("status"),
            )
            payload = dict(response)
            payload["image_source"] = image_url
            if cache is not None:
                cache[image_url] = payload
            return payload

        payload = dict(response)
        payload["image_source"] = image_url

        if cache is not None:
            cache[image_url] = payload

        return payload

    async def _transcribe_result_images(self,
                                         result: dict[str, Any],
                                         base_query: str,
                                         cache: dict[str, dict[str, Any]]) -> None:
        if not isinstance(result, dict):
            return

        context = self._build_result_context(result)
        prompt_base = self._build_result_image_prompt(base_query, result, context)

        # Helper to analyze a list of mixed image references
        async def process_image_collection(collection: Any) -> list[dict[str, Any]]:
            if not collection:
                return []

            image_urls: list[str] = []
            if isinstance(collection, list):
                for item in collection:
                    urls = [u for u in self._normalize_image_value(item) if self._is_supported_image_format(u)]
                    image_urls.extend(urls)
            else:
                urls = [u for u in self._normalize_image_value(collection) if self._is_supported_image_format(u)]
                image_urls.extend(urls)

            deduped: list[str] = []
            for url in image_urls:
                if url not in deduped:
                    deduped.append(url)

            analyses: list[dict[str, Any]] = []
            for image_url in deduped:
                prompt = prompt_base
                analysis = await self._analyze_image_with_context(image_url, prompt, cache)
                if analysis:
                    analyses.append(dict(analysis))
            return analyses

        if result.get("images"):
            analyses = await process_image_collection(result["images"])
            if analyses:
                result["images"] = analyses

        # Process direct image URL fields
        direct_keys = ["image_url", "image", "thumbnail", "thumbnail_url"]
        for key in direct_keys:
            if key not in result:
                continue

            analyses = await process_image_collection(result[key])
            if analyses:
                result[key] = analyses if len(analyses) > 1 else analyses[0]

    async def _process_response_images(self,
                                        response: dict[str, Any],
                                        base_query: str) -> None:
        if not isinstance(response, dict):
            return

        results = response.get("results")
        if not isinstance(results, list):
            return

        cache: dict[str, dict[str, Any]] = {}
        for result in results:
            await self._transcribe_result_images(result, base_query, cache)

    async def get_available_engines(self) -> list[dict[str, str]]:
        """
        Get a list of available search engines.

        Returns:
            List of available search engines
        """
        response = await self._make_request("GET", "/engines")
        return response.get("engines", [])

    async def search(self,
              query: str,
              engines: Optional[list[str]] = None,
              max_results: int = 2,
              default_delay_ms: int = 0,
              include_images: bool = False,
              timeout_seconds: Optional[int] = None,
              retries: int = 2,
              **kwargs) -> dict[str, Any]:
        """
        Search across multiple search engines.

        Args:
            query: Search query
            engines: List of search engine names to use (e.g., ["Google", "Bing", "Brave"])
            max_results: Maximum number of results to return (default 3)
            default_delay_ms: Default delay between requests in milliseconds
            include_images: Whether to request cached images for each result
            timeout_seconds: Optional timeout override (seconds)
            retries: Number of retries if the request fails
            **kwargs: Additional search parameters

        Returns:
            Search results from multiple engines
        """
        # Prepare request data
        base_query = query
        include_images = kwargs.pop("include_images", include_images)

        images, image_context = self._collect_image_inputs(kwargs)
        if images:
            augmented_query, transcriptions = await self._augment_query_with_images(query, images, image_context)
            if augmented_query:
                query = augmented_query
            if transcriptions:
                logger.debug(
                    "Added %d image transcription snippet(s) to SERP query.",
                    len(transcriptions),
                )

        data = {
            "query": query,
            "max_results": max_results,
            "default_delay_ms": default_delay_ms,
            "include_images": include_images,
        }

        # Add engines if specified
        if engines:
            data["engines"] = engines
        else:
            # Default to Google for faster results
            data["engines"] = ["Google"]

        # Add API keys
        if self.brave_api_key:
            data["brave_api_key"] = self.brave_api_key
        if self.zyte_api_key:
            data["zyte_api_key"] = self.zyte_api_key

        # Add any additional parameters
        data.update(kwargs)

        # Set a custom timeout for this request
        custom_timeout = timeout_seconds

        # Implement retry logic
        last_error = None
        for attempt in range(retries + 1):
            try:
                # Make the request with custom timeout
                response_data = await self._make_request("POST", "/search", data=data, timeout=custom_timeout)
                await self._process_response_images(response_data, base_query)
                return response_data
            except Exception as e:
                last_error = e
                if attempt < retries:
                    print(f"Attempt {attempt + 1} failed: {e}. Retrying...")
                    # Exponential backoff
                    import time
                    time.sleep(2 ** attempt)

        # If we get here, all retries failed
        raise Exception(f"All {retries + 1} attempts failed. Last error: {last_error}")


# Example usage
if __name__ == "__main__":
    # Create the SERP search tool
    serp_tool = SerpTool()

    try:
        # Check if the API is healthy
        health = serp_tool.check_health()
        print(f"API Health: {health}")

        # Get available engines
        engines = serp_tool.get_available_engines()
        print(f"Available engines: {engines}")

        # Perform a search
        results = serp_tool.search(
            query="python web development",
            engines=["Google", "Bing", "Brave"],  # Using all available engines
            max_results=5,
            timeout_seconds=120,  # Longer timeout
            retries=2  # Enable retries
        )

        # Print search results
        print(f"\nSearch results for 'python web development':")
        print(f"Query: {results.get('query')}")
        print(f"Engines: {results.get('engines')}")
        print(f"Result count: {results.get('count')}")

        # Debug: Print the structure of the results
        print(f"Response keys: {list(results.keys())}")

        # Print the full response for debugging
        import json
        print(f"\nFull response: {json.dumps(results, indent=2)}")

        # Check if results field exists and is not None
        results_list = results.get('results')
        if results_list is not None and len(results_list) > 0:
            # Print first few results
            for i, result in enumerate(results_list):
                print(f"\nResult {i+1}:")
                print(f"Title: {result.get('title')}")
                print(f"Link: {result.get('link')}")
                print(f"Description: {result.get('description', '')}")

                # Print content if available
                if result.get('main_content'):
                    print(f"\nContent Preview (first 500 chars):")
                    content = result.get('main_content')
                    if len(content) > 500:
                        content_preview = content[:500] + "..."
                    else:
                        content_preview = content
                    print(f"{content_preview}")

                # Print scrape duration if available
                if result.get('page_scrape_duration'):
                    print(f"Scrape Duration: {result.get('page_scrape_duration')}")

                # Print scrape error if available
                if result.get('page_scrape_error'):
                    print(f"Scrape Error: {result.get('page_scrape_error')}")

                # Save full content to a file if main_content is available
                if result.get('main_content'):
                    import os
                    import re

                    # Create a safe filename from the title
                    safe_title = re.sub(r'[^\w\s-]', '', result.get('title', 'result'))[:50]
                    safe_title = re.sub(r'[-\s]+', '-', safe_title).strip('-')

                    # Create results directory if it doesn't exist
                    os.makedirs('results', exist_ok=True)

                    # Save the full content to a file
                    filename = f"results/result_{i+1}_{safe_title}.md"
                    with open(filename, 'w') as f:
                        f.write(f"# {result.get('title')}\n\n")
                        f.write(f"URL: {result.get('link')}\n\n")
                        if result.get('description'):
                            f.write(f"## Description\n\n{result.get('description')}\n\n")
                        f.write(f"## Content\n\n{result.get('main_content')}\n")

                        # Add scrape metadata if available
                        if result.get('page_scrape_duration') or result.get('page_scrape_error'):
                            f.write(f"\n## Metadata\n\n")
                            if result.get('page_scrape_duration'):
                                f.write(f"Scrape Duration: {result.get('page_scrape_duration')}\n\n")
                            if result.get('page_scrape_error'):
                                f.write(f"Scrape Error: {result.get('page_scrape_error')}\n\n")

                    print(f"Saved content to {filename}")
        else:
            print("\nNo results found or results field is missing in the response.")

    except Exception as e:
        print(f"Error: {e}")


# Create a default instance for the functional interface
_default_tool = SerpTool()

async def search(query: str, *, include_images: bool = False, **kwargs):
    return await _default_tool.search(query, include_images=include_images, **kwargs)


# Alias for backward compatibility
Serp = SerpTool

__all__ = ["search", "SerpTool", "Serp"]
