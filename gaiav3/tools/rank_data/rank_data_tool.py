#!/usr/bin/env python3
"""
Rank Data Tool.

This tool ranks data based on specific criteria using LLM.
The input_data is used as context, guided by a 'prompt', to identify items for ranking.
"""

import json
from typing import Any, Union

from ...llm_tool_base import LLMToolBase


def _unwrap_stringish_object(obj: object) -> object:
    if not isinstance(obj, dict):
        return obj

    for key in ("name", "value", "label", "title", "city", "item"):
        value = obj.get(key)
        if isinstance(value, str):
            return value

    return obj


class RankDataTool(LLMToolBase):
    """
    Tool for ranking data based on specific criteria using LLM.
    It first identifies items from the input_data (context) based on a prompt,
    then ranks those identified items.
    """

    def __init__(self, env_file: str = None):
        """
        Initialize the Rank Data tool.

        Args:
            env_file: Path to .env file
        """
        super().__init__("rank_data", env_file)
        # Set environment file
        self.env_file = env_file

    def search(self, query: str, **kwargs) -> dict[str, Any]:
        """
        Placeholder for compatibility.
        Not used for this tool.
        """
        raise NotImplementedError("This tool doesn't support search operation")

    async def process(self, prompt: str, input_data: Union[list, dict], criteria: Union[str, dict]) -> dict[str, Any]:
        """
        Process the input data to identify and rank items based on a prompt and criteria.

        This implements the abstract method from LLMToolBase.

        Args:
            prompt: Instructions for how to use input_data and what to rank.
            input_data: List or dictionary of items to use as context.
            criteria: String description or dictionary of ranking criteria for identified items.

        Returns:
            Standardized output dictionary
        """
        return await self.execute_tool(
            self._rank_data,
            prompt=prompt,
            input_data=input_data,
            criteria=criteria
        )

    async def rank_data(self, prompt: str, input_data: Union[list, dict], criteria: Union[str, dict]) -> dict[str, Any]:
        """
        Identifies items from input_data based on a prompt and then ranks them based on criteria.

        This is the public API method.

        Args:
            prompt: Instructions for how to use input_data and what to rank.
            input_data: List or dictionary of items to use as context.
            criteria: String description or dictionary of ranking criteria for identified items.

        Returns:
            Standardized output dictionary
        """
        return await self.process(prompt, input_data, criteria)

    async def _rank_data(self, prompt: str, input_data: Union[list, dict], criteria: Union[str, dict]) -> tuple[dict[str, Any], dict[str, Any]]:
        """
        Internal implementation of the ranking process.

        Args:
            prompt: Instructions for how to use input_data and what to rank.
            input_data: List or dictionary of items to use as context.
            criteria: String description or dictionary of ranking criteria for identified items.

        Returns:
            Tuple of (data, metadata)
        """
        # Convert input_data (context) to string
        if isinstance(input_data, dict) or isinstance(input_data, list):
            context_data_str = json.dumps(input_data, indent=2, ensure_ascii=False)
        else:
            context_data_str = str(input_data)

        # Convert criteria to string if it's a dictionary
        if isinstance(criteria, dict):
            criteria_str = json.dumps(criteria, indent=2, ensure_ascii=False)
        else:
            criteria_str = str(criteria)

        # Create the assistant prompt
        assistant_prompt = "I am an AI assistant that helps identify relevant items from a given context and then ranks them based on specific criteria."

        # Create the user prompt
        user_prompt = f"""
# TASK DESCRIPTION
You need to perform a two-step process:
1.  **Item Identification**: Based on the "USER PROMPT FOR TASK" and using the "SOURCE CONTEXT DATA" provided, identify the specific items that need to be ranked.
2.  **Ranking**: Rank these identified items according to the "RANKING CRITERIA".

# USER PROMPT FOR TASK
{prompt}

# SOURCE CONTEXT DATA
(Use this data to find the items to rank as per the USER PROMPT FOR TASK)
{context_data_str}

# RANKING CRITERIA
(Apply these criteria to the items you identified from the SOURCE CONTEXT DATA)
{criteria_str}

# REQUIRED JSON OUTPUT STRUCTURE
Please return ONLY a single, valid JSON object with the following structure. Do NOT include any text outside of this JSON object.
{{
  "items_identified_for_ranking": [
    // List of items you identified from the SOURCE CONTEXT DATA based on the USER PROMPT FOR TASK.
    // Example: ["Bangkok", "Chiang Mai", "Phuket"] if the task was to rank cities.
  ],
  "ranked_items": [
    {{
      "rank": 1, // Numerical rank, 1 being the highest.
      "item": <identified_item>, // MUST match the type/value of the corresponding item in "items_identified_for_ranking" (string stays string; objects stay objects).
      "score": <numerical_score_0_to_100>, // A score from 0 to 100.
      "explanation": <brief_explanation_for_this_item_s_rank_and_score>
    }},
    // ... more ranked items
  ],
  "criteria_applied_summary": <text_description_of_how_ranking_criteria_were_interpreted_and_applied_to_identified_items>,
  "ranking_method_summary": <text_description_of_the_method_or_logic_used_to_rank_the_identified_items>,
  "overall_ranking_summary": <brief_overall_summary_of_the_ranking_results_for_the_identified_items>
}}

# INSTRUCTIONS FOR JSON CONTENT
-   The "items_identified_for_ranking" list should contain the items extracted from the SOURCE CONTEXT DATA that you will then rank.
-   The "ranked_items" list must be sorted by "rank", with 1 being the highest.
-   Each item in "ranked_items" must have a "rank", "item" (the thing being ranked), "score" (0-100), and an "explanation".
-   If you identify items as strings, keep them as strings in "ranked_items[*].item" (do not wrap them in objects).
-   Provide concise but clear summaries for "criteria_applied_summary", "ranking_method_summary", and "overall_ranking_summary".
-   Ensure the output is a single, valid JSON object. No markdown, no comments, no extra text.
"""

        # Generate content using the LLM
        generated_content = await self.generate_content(assistant_prompt, user_prompt, model='openai/gpt-oss-120b')

        # Parse the generated content as JSON
        try:
            result = self.parse_json_response(generated_content)
        except Exception as e:
            raise ValueError(f"Failed to parse LLM response as JSON: {str(e)}. Response: {generated_content}")

        # Extract the ranked items and format the data
        ranked_items = result.get("ranked_items", [])
        items_identified = result.get("items_identified_for_ranking", [])

        if (
            isinstance(items_identified, list)
            and items_identified
            and all(isinstance(item, str) for item in items_identified)
            and isinstance(ranked_items, list)
        ):
            normalized_ranked_items: list[object] = []
            for ranked in ranked_items:
                if isinstance(ranked, dict) and "item" in ranked:
                    unwrapped_item = _unwrap_stringish_object(ranked.get("item"))
                    if unwrapped_item is not ranked.get("item"):
                        ranked = dict(ranked)
                        ranked["item"] = unwrapped_item
                normalized_ranked_items.append(ranked)
            ranked_items = normalized_ranked_items

        scores = [
            item.get("score", 0)
            for item in ranked_items
            if isinstance(item, dict) and "score" in item and isinstance(item["score"], (int, float))
        ]
        avg_score = sum(scores) / len(scores) if scores else 0

        # Prepare the data output
        data = {
            "items_identified_for_ranking": items_identified,
            "ranked_items": ranked_items,
            "overall_ranking_summary": result.get("overall_ranking_summary", ""),
            "top_item_details": ranked_items[0] if ranked_items else None,
        }

        # Prepare metadata
        metadata = {
            "user_prompt_for_task": prompt,
            "criteria_description_provided": criteria_str,
            "criteria_applied_summary_by_llm": result.get("criteria_applied_summary", ""),
            "ranking_method_summary_by_llm": result.get("ranking_method_summary", ""),
            "source_context_data_items_count": len(input_data) if isinstance(input_data, list) else (1 if isinstance(input_data, dict) else 0),
            "identified_items_count": len(items_identified),
            "ranked_items_count": len(ranked_items),
            "average_score_of_ranked_items": avg_score,
            "model_used": self.default_model
        }

        return data, metadata
