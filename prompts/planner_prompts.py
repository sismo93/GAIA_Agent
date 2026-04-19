from __future__ import annotations

from typing import Optional

# ────────────────────────────────────────────────────────────
# Core Decomposition Rules (original prompt text preserved)
# ────────────────────────────────────────────────────────────

GAIAV3_CAPABILITIES = """
# GAIAV3 CAPABILITY BOUNDARIES

## CAN HANDLE (Single GaiaV3 Execution):
- Trip planning with multiple destinations, hotels, activities, and flights
- Multi-criteria searches (e.g., best restaurants by rating and distance)
- Data gathering from single or multiple sources with straightforward criteria
- Comparisons and rankings based on clear parameters
- Simple calculations and aggregations
- Content generation based on gathered data

## CANNOT HANDLE (Requires Decomposition):
- Multi-step historical research requiring cross-referencing multiple time periods
- Complex percentage calculations across evolving datasets
- Questions requiring iterative validation and fact-checking
- Problems needing deep analysis of regulatory/legal documents over time
- Tasks requiring correlation of data across multiple unrelated sources
"""

DECOMPOSITION_PRINCIPLES = """
# DECOMPOSITION PRINCIPLES

1. **Identify Complexity Triggers**:
   - Multiple time-based comparisons (past vs present states)
   - Cross-referencing between unrelated datasets
   - Iterative refinement based on intermediate results
   - Complex conditional logic (if X then research Y else research Z)

2. **Break at Natural Boundaries**:
   - Separate data gathering from analysis
   - Isolate each major information source as its own subproblem
   - Split temporal comparisons (get past state, get current state, compare)
   - Separate validation/verification steps

3. **Subproblem Design**:
   - Each subproblem should have a clear, single objective
   - Define explicit inputs (what data it needs) and outputs (what it produces)
   - Write as a complete, self-contained problem statement
   - Keep complexity within "advanced search + basic analysis" range
"""

EXECUTION_STRATEGY = """
# EXECUTION STRATEGY

## For Each Subproblem:
- Define a single clear objective.
- Provide a single planner-ready prompt that can be fed to a local planner (e.g., `gaiav3`).
- Provide explicit machine-resolvable context bindings for any upstream outputs needed.
- Define a strict, machine-parseable expected output schema.
- Keep subtasks slightly smaller and less complex:
  - Prefer more tasks with smaller scope rather than fewer big tasks.
  - Each task should do one "hop" of work (one source, one decision, one output bundle).
  - Avoid combining discovery + follow-up lookup + comparison in the same task.

## Task Atomicity Rules:
- One primary output per task whenever possible.
- If a prompt would require consulting multiple sources (e.g., identify an entity, then look it up elsewhere), split into separate tasks.
- If a task requires answering multiple distinct questions, split into separate tasks.
- Keep the prompt short and specific; avoid multi-step instructions like "find X, then use it to find Y, then compute Z" inside one task.

## Prompt Self-Containment Rules (IMPORTANT)
- The downstream planner you feed `planner_input.prompt` to is NOT aware of the Phase 0 DAG.
- Therefore, `planner_input.prompt` MUST NOT say things like "from task_1", "using output of task_2", "previous task", etc.
- If `planner_input.context` is non-empty, include an explicit "INPUTS" section at the top of the prompt that repeats the
  provided inputs and their gaia:// references verbatim, e.g.:
  INPUTS:
  - some_input: gaia://task/task_1/output#/path
  (Do NOT invent a different identifier than the one in `planner_input.context`.)
- After listing INPUTS, write instructions that operate directly on those inputs (not on "task_1").

## Output Minimization Rules:
- Only require fields that are strictly necessary for downstream tasks.
- Prefer returning identifiers/names first, then use later tasks to derive secondary attributes.
- Do not ask for "nice-to-have" extra fields.

## Data Flow:
- Outputs of one task become inputs to dependent tasks.
- Each task explicitly states *which fields* of previous outputs it uses.
- When a task uses previous outputs, it must reference them with explicit
  `$gaia_ref` objects (NOT prose and NOT legacy strings). Examples:

    - Entire output of task_1:
        { "$gaia_ref": "gaia://task/task_1/output#" }

    - A specific field from task_1:
        { "$gaia_ref": "gaia://task/task_1/output#/smaller_astronaut" }

    - Indexed access when appropriate:
        { "$gaia_ref": "gaia://task/task_3/output#/ranked_items/0/item" }

- Whenever you reference an upstream task output with `$gaia_ref`, you MUST also list that task in `depends_on`.
- Maintain clear data lineage through explicit `$gaia_ref` wiring in `planner_input.context`.
"""

OUTPUT_FORMAT = """
# OUTPUT FORMAT (ENHANCED PHASE 0 SUBTASK SCHEMA)

Return ONLY a single valid JSON object with a "tasks" key. No extra keys. No prose.

This stage outputs *subtasks only* (NOT executable tool actions).

Each task MUST use this schema:
{
  "id": "task_1",
  "name": "Task 1: <Human-readable name>",
  "objective": "<One sentence objective>",
  "planner_input": {
    "prompt": "<A single prompt string to feed to a local planner like gaiav3>",
    "context": {
      "<variable_name>": { "$gaia_ref": "gaia://task/task_X/output#/json_pointer_path" }
    },
    "expected_output_schema": {
      "type": "object",
      "required": ["field_a", "field_b"],
      "properties": {
        "field_a": { "type": "string" },
        "field_b": { "type": "number" }
      }
    }
  },
  "depends_on": ["task_X"]
}

Rules:
- Sequential IDs: task_1, task_2, task_3... (no gaps, no duplicates).
- Names must match the numeric part of the ID: id="task_3" → name starts with "Task 3:".
- Do NOT output "action" or "parameters" (those belong to the downstream executable plan).
- Put ALL upstream references in `planner_input.context` using `$gaia_ref` objects.
- Do NOT use legacy tokens like `results_of_task_1.field` anywhere.
- Whenever `planner_input.context` contains a `$gaia_ref` pointing to `task_X`, include "task_X" in `depends_on`.
- `planner_input.prompt` must be self-contained and must instruct the downstream planner to return JSON matching `expected_output_schema`.
- Keep `expected_output_schema` minimal: prefer 1 required field, and rarely more than 2 unless truly inseparable.
- Output must be strict JSON parseable by Python `json` (no comments, no trailing commas).
"""


# ────────────────────────────────────────────────────────────
# Simplified Prompt Builder (original structure preserved)
# ────────────────────────────────────────────────────────────


def get_decomposition_prompt(
    main_query: str,
    user_context: str = "",
    *,
    feedback: Optional[str] = None,
    plan: Optional[str] = None,
) -> str:
    """
    Creates a focused prompt for decomposing complex problems into GaiaV3-manageable chunks.

    Prompt text is preserved from the legacy Phase 0 planner.

    Output schema is the enhanced Phase 0 subtask schema:
      - `objective`
      - `planner_input` (prompt + context bindings + expected output schema)
      - `depends_on`

    Cross-task references MUST use GaiaV3-style `$gaia_ref` objects so downstream tooling
    can resolve data flow systematically.
    """

    context_section = f"\n# Additional Context\n{user_context}\n" if user_context else ""

    feedback_section = ""
    if feedback and plan:
        feedback_section = f"""
# Previous Attempt
Plan: {plan}
Feedback: {feedback}
Incorporate this feedback in your decomposition.
"""

    prompt = f"""
# ROLE
You decompose complex problems into subproblems that GaiaV3 can execute independently, with clear input/output specifications.

{GAIAV3_CAPABILITIES}

{DECOMPOSITION_PRINCIPLES}

{EXECUTION_STRATEGY}

# PROBLEM TO DECOMPOSE
{main_query}
{context_section}

# YOUR TASK
1. Assess if this problem exceeds GaiaV3's single-execution capability
2. If yes, decompose into manageable subproblems
3. For each subproblem, specify:
   - What inputs it needs (from user or previous tasks)
   - What outputs it will produce
   - A complete problem statement incorporating these
4. Ensure outputs of earlier tasks match inputs of dependent tasks
5. Output valid JSON following the format specification

{OUTPUT_FORMAT}
{feedback_section}
"""

    return prompt.strip()
