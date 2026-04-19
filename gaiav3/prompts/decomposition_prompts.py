from __future__ import annotations

from .tool_selector_prompt import tools as tools_desc


# ────────────────────────────────────────────────────────────
# Helper: build the tool block only for requested tools
# ────────────────────────────────────────────────────────────
def _build_tools_section(tools: list[str | int]):
    """
    Returns:
        tool_names_str  – the list for ORCHESTRATION ACTION SET.
        tools_desc_str  – the human-readable details for those tools.
    """
    if not tools:
        return "", ""

    name_fragments, detail_lines = [], []
    
    # Access the nested tools structure
    tools_dict = tools_desc.get("tools", {}) if isinstance(tools_desc, dict) else tools_desc

    for key in tools:
        spec = tools_dict.get(str(key))
        if not spec:
            continue

        name_fragments.append(f"\"{spec['tool_name']}\"")

        detail_lines.append(f"- \"{spec['tool_name']}\": {spec['tool_description']}")
        if spec.get("endpoint"):
            detail_lines.append("  Available endpoints:")
            for ep in spec["endpoint"]:
                detail_lines.append(
                    f"  - `{ep['type']} {ep['endpoint_description']}`\n       Parameters: {ep['parameters']}"
                )
        detail_lines.append("")  # blank line between tools

    tool_names_str = "    " + ",\n    ".join(name_fragments) + ",\n" if name_fragments else ""
    tools_desc_str = "\n".join(detail_lines)
    return tool_names_str, tools_desc_str


# ────────────────────────────────────────────────────────────
# Single-source text snippets (no duplication)
# ────────────────────────────────────────────────────────────
PLANNER_ESSENTIALS = """
# PLANNING ESSENTIALS
- Output only executable primitive tasks (no compound tasks, no methods).
- Each task must map 1-to-1 to an action from the ACTION SET.
"""

DEPENDENCY_RULES = """
# DEPENDENCY RULES
- Use explicit `depends_on` lists with task IDs (e.g., ["task_1"]).
- If a task needs data produced by another task, it must list that upstream task in `depends_on`.
- Do not use textual preconditions like "task_1 completed".
"""

REFERENCE_RULES = """
# PARAMETER REFERENCES (CANONICAL)
Use `$gaia_ref` objects to reference upstream task values inside parameters:

  { "$gaia_ref": "gaia://task/task_1/output#/path/to/value" }

Rules:
- Paths are JSON Pointer (RFC 6901) in the URI fragment after `#`, e.g. `#/items/0/name`.
- To reference the entire output object, use an empty pointer: `gaia://task/task_1/output#`
- Do not use legacy reference strings like "results_of_task_1".
"""
STRICT_RULES = """
# STRICT RULES: you must not voilate the following rules
    ## 1. Primitive Usage Restrictions
    - **Only use a primitive for tasks that are explicitly defined within its capabilities.**
    - Do **not** assume a primitive can perform a task outside its documented endpoint.
    - **Verify** that the primitive can handle the requested task **as-is**, without improvisation.
    - If no primitive matches the task, **do not force it**—indicate that no valid primitive applies.
    - **Example:** If a primitive is defined for "text summarization", do **not** use it for "translation" or "question answering".
    
    ## the output must follow the defined format in <IMPORTANT JSON OUTPUT RULES>
    ## Always apply the full logical process outlined in **<STEP-BY-STEP>** before producing output
    ## if asked about multiple entities you must favor parallelism with parallel leafs
"""

STEP_BY_STEP = """
# STEP-BY-STEP
1. Decompose the user goal into minimal primitive tasks.
2. Pick an action from the ACTION SET for each task.
3. Fill tool parameters; wire cross-task data using `$gaia_ref`.
4. Add minimal `depends_on` so tasks can run in parallel when possible.
5. Validate: output must be strict JSON and directly parsable by Python `json`.
6. If required info is missing, use the clarity context already collected.
"""

OUTPUT_FORMAT = """
# IMPORTANT JSON OUTPUT RULES

**A. Do NOT generate any comments inside the JSON output.**
This includes both single-line and block comments, such as:
- // This is a comment
- /* This is a block comment */
- Any text like: "/* ---------- City 5 Activity Tasks ---------- */" or "/* ------------------------------------------------- */"

**B. The JSON output must be strictly valid and directly parsable using the Python `json` library.**
- Do not include any comments, trailing commas, or extra text outside the JSON object.
- Only output the JSON object itself, with correct syntax and structure.

**C. Unified task identity, naming, and cross-referencing (MANDATORY)**
- IDs:
  - Assign each primitive task a sequential ID using the exact pattern: "task_1", "task_2", "task_3", ...
  - No gaps, no duplicates, no UUIDs or other formats.
  - Use these IDs in `depends_on` and in `$gaia_ref` URIs.
- Names:
  - Use a consistent, sequential name pattern: "Task N: <Human-readable task name>" where N matches the numeric part of the ID.
  - Example: id="task_3" → name="Task 3: Rank candidate items".
- Ordering:
  - List tasks in the "tasks" array in the intended execution order (typically 1..N).
  - Dependencies must additionally be enforced using `depends_on`.
- Cross-task data references in parameters:
  - Use `$gaia_ref` objects (not strings) to reference upstream outputs.
  - Use JSON Pointer paths for nested values (e.g., `#/ranked_items/0/item`).
  - Always add the producing task ID to `depends_on`.

# OUTPUT FORMAT
EITHER:
  A complete plan (including necessary parameters for all actions), return ONLY a VALID JSON object with a "tasks" key.
  Do not include any extra keys or any non-JSON text.

JSON Structure (If generating plan):
{
  "tasks": [
    {
      "id": "task_2",
      "name": "Task 2: <Human-readable>",
      "action": "ACTION_NAME",
      "parameters": {
        "some_param": "literal_value",
        "upstream_value": { "$gaia_ref": "gaia://task/task_1/output#/path/to/value" }
      },
      "depends_on": ["task_1"]
    }
    // ... more tasks (task_2, task_3, ...), no comments in actual output
  ]
}

# Abstract example (illustrates sequential IDs, naming, and cross-task references)
Note: This example demonstrates the structure and referencing pattern only. Your final output must not include comments.
{
  "tasks": [
    {
      "id": "task_1",
      "name": "Task 1: Gather web results",
      "action": "Search Engines (SERP)",
      "parameters": {
        "query": "User's topic of interest"
      },
      "depends_on": []
    },
    {
      "id": "task_2",
      "name": "Task 2: Rank the gathered results",
      "action": "rank_data",
      "parameters": {
        "prompt": "From [input_data], identify relevant items and rank them by credibility and coverage.",
        "input_data": { "$gaia_ref": "gaia://task/task_1/output#" },
        "criteria": {
          "relevance": "high",
          "credibility": "high"
        }
      },
      "depends_on": ["task_1"]
    },
    {
      "id": "task_3",
      "name": "Task 3: Produce final answer",
      "action": "generate_final_answers",
      "parameters": {
        "processed_data": { "$gaia_ref": "gaia://task/task_2/output#/ranked_items" },
        "original_question": "User's original question",
        "format": "markdown"
      },
      "depends_on": ["task_2"]
    }
  ]
}

Ensure the JSON is valid and contains no extra text or explanations. Do not include any comments in the JSON output. The output must be directly parsable by the Python `json` library.
"""


# ────────────────────────────────────────────────────────────
# Main prompt builder
# ────────────────────────────────────────────────────────────
def get_decomposition_prompt(
    main_query: str,
    user_context: str = "",
    *,
    feedback: str | None = None,
    plan: str | None = None,
    tools: list[str | int] | None = None,
) -> str:
    """
    Constructs the concise, non-redundant prompt for the HTN planner.
    """
    tools = tools or []


    tool_names_str, tools_desc_str = _build_tools_section(tools)


    # Previous context block
    context_section = (
        f"\n\n# PREVIOUS CONTEXT / USER ANSWERS\n{user_context}\n"
        if user_context
        else ""
    )

    # Feedback block
    feedback_block = ""
    if feedback and plan:
        feedback_block = f"""
# PREVIOUS ITERATION
From the previous iteration we obtained the following plan and feedback:

## plan:
{plan}

## feedback:
{feedback}

(Please incorporate this feedback when creating the new plan.)
"""

    # Assemble final prompt
    prompt = f"""
    # ROLE
    You are a planner. Decompose the user request into a minimal executable plan using the provided actions.

    {PLANNER_ESSENTIALS}
    {DEPENDENCY_RULES}
    {STRICT_RULES}
    {REFERENCE_RULES}






    # ACTION SET
    Available actions: [
{tool_names_str}    "generate_final_answers",
    "generate_structured_data",
    "extract_data",
    "rank_data",
    "evaluate_data",
    "select_data"
]



{tools_desc_str}

  - "generate_final_answers": Generate final answers based on processed data and the original user question.
    Inputs:
      - `processed_data` (any): The processed data to generate answers from.
      - `original_question` (Optional[str]): The original question asked by the user (optional).
      - `format` (str): Output format ("markdown", "json", "text"). Default: "markdown".
    Output:
      Dict with keys:
        - `answer` (str): The generated answer in the specified format.
        - `sections` (list[dict[str, str]]): Extracted sections with "title" and "content".
        - `summary` (str): A brief summary of the answer.
        - `recommendations` (list[str]): Key recommendations or actionable insights.
  - "generate_structured_data": Generate a structured data file (e.g., json, csv, markdown) from input data.
    Inputs:
      - `input_data` (any): The data to be structured.
      - `output_type` (str): Type of output file ("json", "csv", "markdown").
      - `output_filename` (str): Name of the output file (without extension).
      - `num_pages` (Optional[int]): Number of pages or sections for paginated output (optional).
    Output:
      Dict with keys:
        - `file_path` (str): Path to the generated file.
        - `content_preview` (str): Preview of the file content (first few lines).
        - `structure_description` (str): Brief description of the structure and any key insights.
        - `file_stats` (Dict): File statistics, including `size_bytes` (int) and `line_count` (int).
  - "extract_data": Extract structured information from arbitrary input (file, long text/markdown, JSON, HTML) based on a target description or schema.
    Inputs:
      - `input_data` (any): The source to extract from. Can be a file path, long string (markdown/text/HTML), dict/list.
      - `target` (str or Dict): What to extract. Either a natural language description (e.g., "names of astronauts") or a JSON-like schema.
      - `system_prompt` (Optional[str]): Custom system prompt to steer extraction (optional).
      - `max_items` (Optional[int]): Upper bound on number of extracted items (optional).
      - `schema_hint` (Optional[dict]): Field names/types to guide structured output (optional).
    Output:
      Dict with keys:
        - `extracted_items` (list[Dict]): Extracted objects following the target/schema where possible.
        - `notes` (str): Optional notes about ambiguities or assumptions.
  - "rank_data": Rank data based on specific criteria.
    Inputs:
      - `prompt` (str): **Crucial.** A detailed, self-contained instruction generated by the planner. This prompt tells the `rank_data` tool *what specific items to identify and extract* from the `input_data` for ranking, and *how to approach the ranking task conceptually*. For example: "From the provided web search snippets [input_data], identify all unique city names in Thailand. Then, rank these identified cities based on their suitability for tourists to determine the top 5."
      - `input_data` (List or Dict): The data source from which items will be identified (based on the `prompt`) and then ranked.
      - `criteria` (str or Dict): Specific criteria to rank the *identified items*. This complements the `prompt`. E.g., {{"tourist_attractions": "high", "safety": "high"}}.
    Output:
      Dict with keys: `items_identified_for_ranking` (List), `ranked_items` (List of {{{{ "rank": int, "item": "<item_object_or_string>", "score": "<numerical_score_0_to_100>", "explanation": str }}}}), `overall_ranking_summary` (str), `top_item_details` (Optional[dict]).
  - "evaluate_data": Evaluate data, compare options, and make judgments. Inputs: `input_data` (any), `criteria` (str or Dict). Output: Dict with keys: `summary` (str), `detailed_analysis` (Dict), `strengths` (list[str]), `weaknesses` (list[str]), `recommendations` (list[str]), `overall_assessment` (Dict with keys: `score` (int), `rating` (str), `conclusion` (str)).


  - "select_data": Choose options based on evaluation or criteria.
    Inputs:
      - `prompt` (str): **Crucial.** A detailed, self-contained instruction generated by the planner. This prompt tells the `select_data` tool *what specific items to consider for selection* from the `options` data, and *how to approach the selection task conceptually*. For example: "From the provided list of hotels [options], select the best hotel that offers a gym and has a rating above 4.5 stars."
      - `options` (List or Dict): The pool of items from which to select.
      - `criteria` (str or Dict): Specific criteria to select the items. This complements the `prompt`. E.g., {{"amenities": "gym", "min_rating": 4.5}}.
      - `topk` (int, default=1): Number of items to select.
      - `explain` (bool, default=True): Whether to include explanations.
    Output:
      Dict with keys: `selected_options` (List of {{{{ "option": option_object, "explanation": str, "confidence": float }}}}), `alternatives_considered` (List of {{{{ "option": option_object, "reason_not_selected": str }}}}), and `criteria_applied` (str).



# Built-in actions (always available – brief spec)
- "generate_final_answers": Produce final answer from processed data.
- "generate_structured_data": Convert input to structured file (json/csv/md).
- "extract_data": Extract structured items from arbitrary input given a target/schema.
- "rank_data": Identify + rank items given a generated prompt & criteria.
- "evaluate_data": Compare data; return strengths, weaknesses, assessment.
- "select_data": Select top-k options using generated prompt & criteria.

# USER QUERY

{main_query}

{context_section}

{STEP_BY_STEP}
{OUTPUT_FORMAT}
{feedback_block}

"""

    # Normalise whitespace for cleanliness
    return "\n".join(line.rstrip() for line in prompt.splitlines()).lstrip()

