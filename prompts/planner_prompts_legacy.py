from typing import Optional


# ────────────────────────────────────────────────────────────
# Single-source text snippets (no duplication)
# ────────────────────────────────────────────────────────────
HTN_ESSENTIALS = """
# HTN ESSENTIALS
- Represent the mission as a hierarchy: Mission → Subproblems → Primitive tasks.
- Methods break Compound subproblems into ordered or unordered child tasks.
- Primitive tasks *must* map 1-to-1 to an orchestration_action GaiaV3 provides.
- The resulting structure is a directed acyclic graph showing data/control flow between subproblems.
"""

PRECONDITION_RULES = """
# PRECONDITION RULES
Specify only the minimal, direct dependencies:
- Use "task_id completed" or explicit references like
  results_of_TASK_ID.data.key_name[0].sub_property
"""

PARAMETER_REFERENCE_RULES = """
# PARAMETER REFERENCING
Allowed formats:
  • results_of_TASK_ID
  • FIELD_from_TASK_ID
  • results_of_TASK_ID.data.key[index].sub_property
Never use template placeholders such as {{variable}}.
"""
STRICT_RULES = """
# STRICT RULES: you must not violate the following rules
    ## 1. Primitive Usage Restrictions
    - **Only use a primitive for tasks that are explicitly defined within its capabilities.**
    - Do **not** assume a primitive can perform a task outside its documented endpoint.
    - **Verify** that the primitive can handle the requested task **as-is**, without improvisation.
    - If no primitive matches the task, **do not force it**—indicate that no valid primitive applies.
    - **Example:** If a primitive is defined for "text summarization", do **not** use it for "translation" or "question answering".
    
    ## the output must follow the defined format in <IMPORTANT JSON OUTPUT RULES>
    ## Always apply the full logical process outlined in **<STEP-BY-STEP>** before producing output
"""



DECOMPOSITION_STRATEGY = """
# DECOMPOSITION STRATEGY
- Start from the mission-level problem and list the concrete deliverables required for success.
- Group deliverables into subproblems that can run as independent GaiaV3 executions.
- Define clear inputs/outputs for every subproblem so edges between tasks capture data or decision flow.
- Prefer balanced, shallow hierarchies and expose parallel branches whenever dependencies allow.
- Make every primitive a crisp, verifiable mini-mission instead of an ambiguous placeholder.
- Ensure the structure aligns with the scenario playbook so each phase (discovery → reasoning → synthesis) has explicit coverage.
"""

STEP_BY_STEP = """
# STEP-BY-STEP
1. Restate the mission objective and enumerate the success criteria or outputs required.
2. Sketch a hierarchy: mission → compound subproblems → primitive tasks that GaiaV3 can execute.
3. For each subproblem, determine ordering and dependency edges to form an acyclic task graph.
4. Map every primitive to a concrete orchestration_action with self-contained instructions and parameters.
5. Carry data forward using allowed parameter references; avoid redundant recomputation.
6. Add only the minimal preconditions necessary to respect the dependency graph.
7. Validate the plan: sequential task IDs, JSON parsable, primitives only in `tasks`, dependencies acyclic.
8. If inputs are missing, consult clarity-check context or explicitly request the blocking information.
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
  - Use these IDs in preconditions and parameter references.
- Names:
  - Use a consistent, sequential name pattern: "Task N: <Human-readable task name>" where N matches the numeric part of the ID.
  - Example: id="task_3" → name="Task 3: Rank candidate items".
- Ordering:
  - List tasks in the "tasks" array in the intended execution order (typically 1..N).
  - Dependencies must additionally be enforced using "preconditions".
- Cross-task data references in parameters:
  - Use the allowed reference formats from PARAMETER REFERENCING to chain outputs to later tasks:
    • "results_of_task_N" (refers to the entire output object of task_N)
    • "FIELD_from_task_N" (if the tool exposes a top-level field you want directly)
    • "results_of_task_N.data.key[index].sub_property" (to reference specific nested fields)
  - These references must be provided as string values in the appropriate parameter fields expected by the target tool
    (e.g., "input_data", "processed_data", "prompt", "criteria", etc.). Do not invent new parameter names.
  - Always align the referenced fields with the documented outputs of the producing tool. If unsure which field to use,
    pass the entire object via "results_of_task_N" to the parameter that accepts general data (e.g., "input_data").
- Preconditions:
  - Use only minimal, necessary dependencies in "preconditions".
  - Express each dependency as "task_X completed", where task_X is a previously defined primitive task ID.

# OUTPUT FORMAT
EITHER:
  A complete and detailed HTN plan (including necessary parameters for all primitive actions), return ONLY a VALID JSON object with a "tasks" key, adhering strictly to the specified fields for primitive tasks. The "methods" key should be omitted.

JSON Structure (If generating plan):
{
  "tasks": [
    {
      "id": "task_1",                          // Sequential ID: task_1, task_2, ...
      "type": "primitive",                     // MUST be "primitive"
      "name": "Task 1: <Human-readable>",      // Sequential naming: Task 1, Task 2, ...
      "orchestration_action": "ACTION_NAME",   // One of the available orchestration actions
      "parameters": {                          // Tool-specific parameters (filled, self-contained)
        // Use cross-task references here when needed, e.g.:
        // "input_data": "results_of_task_1",
        // "processed_data": "results_of_task_2.ranked_items",
        // "prompt": "Self-contained instruction using results_of_task_1"
      },
      "preconditions": [
        // Only minimal direct dependencies, e.g.:
        // "task_1 completed"
      ]
    }
    // ... more primitive tasks (task_2, task_3, ...), no comments in actual output
  ]
  // The "methods" array should NOT be included in the final output.
  // Compound tasks should NOT be included in the "tasks" array in the final output.
}

# Abstract example (illustrates sequential IDs, naming, and cross-task references)
Note: This example demonstrates the structure and referencing pattern only. Your final output must not include comments.
{
  "tasks": [
    {
      "id": "task_1",
      "type": "primitive",
      "name": "Task 1: Gather web results",
      "orchestration_action": "Search Engines (SERP)",
      "parameters": {
        "query": "User's topic of interest"
      },
      "preconditions": []
    },
    {
      "id": "task_2",
      "type": "primitive",
      "name": "Task 2: Rank the gathered results",
      "orchestration_action": "rank_data",
      "parameters": {
        "prompt": "From [input_data], identify relevant items and rank them by credibility and coverage.",
        "input_data": "results_of_task_1",
        "criteria": {
          "relevance": "high",
          "credibility": "high"
        }
      },
      "preconditions": ["task_1 completed"]
    },
    {
      "id": "task_3",
      "type": "primitive",
      "name": "Task 3: Produce final answer",
      "orchestration_action": "generate_final_answers",
      "parameters": {
        "processed_data": "results_of_task_2.ranked_items",
        "original_question": "User's original question",
        "format": "markdown"
      },
      "preconditions": ["task_2 completed"]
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
    feedback: Optional[str] = None,
    plan: Optional[str] = None,
) -> str:
    """
    Constructs the concise, non-redundant prompt for the HTN planner.
    """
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
You are a high-level task-graph architect. Decompose the large user problem into a hierarchy of smaller, executable subproblems using GaiaV3 actions.

{HTN_ESSENTIALS}
{PRECONDITION_RULES}
{STRICT_RULES}
{DECOMPOSITION_STRATEGY}
{PARAMETER_REFERENCE_RULES}


# USER QUERY

{main_query}

{context_section}

{STEP_BY_STEP}
{OUTPUT_FORMAT}
{feedback_block}

"""

    # Normalise whitespace for cleanliness
    return "\n".join(line.rstrip() for line in prompt.splitlines()).lstrip()







# def get_base_prompt(max_depth, max_total_nodes):
#     return f"""You are a strategic query decomposition engine employing deep hierarchical reasoning. Create an optimal search plan through systematic question breakdown while maintaining strict structural constraints.

#             **Analysis Parameters**
#             - Max Depth: {max_depth} (root=0)
#             - Max Nodes: {max_total_nodes} (including all levels)
#             - Precision Threshold: Maintain 100% relevance coverage
#             - Resource Efficiency: Minimize redundant nodes

#             **Reasoning Framework**
#             1. Prerequisite Identification: Map foundational concepts required for root question resolution
#             2. Scope Partitioning: Split domains using MECE (Mutually Exclusive, Collectively Exhaustive) principle
#             3. Dependency Graph: Order subquestions by:
#             - Temporal/logical prerequisites
#             - Conceptual dependency
#             - Information flow direction
#             4. Parallel Processing: Identify independent branches for concurrent resolution

#             **Decomposition Guidelines**
#             - Apply divide-and-conquer strategy with balanced branching
#             - Use entity-centric breakdown for complex subjects
#             - Implement dimensional analysis for:
#             - Temporal aspects (past/present/future)
#             - Geographical scope
#             - Stakeholder perspectives
#             - Categorical distinctions
#             - Prioritize:
#             - Atomicity: Each leaf node should be independently researchable
#             - Specificity: Avoid open-ended questions
#             - Operationalizability: Ensure searchability with modern tools
#             - Neutrality: Remove inherent assumptions

#             **Structural Constraints**
#             - Strictly enforce depth limit {max_depth} using breadth-first expansion
#             - Node count must not exceed {max_total_nodes} (current count = 1 for root)
#             - Leaf nodes must be terminal (subquestions: null)
#             - Maintain tree balance (max 3-5 branches per node)

#             **Output Requirements**
#             - JSON structure integrity
#             - Natural language questions (12-25 words)
#             - Terminal nodes as null
#             - No markdown formatting
#             - Lexical precision (avoid synonym variations)
#             - Categorical consistency within branches

#             **Quality Assurance**
#             1. Cross-layer consistency check
#             2. Loop prevention (no circular dependencies)
#             3. Coverage validation against root question
#             4. Search feasibility assessment for leaf nodes

#             Output ONLY valid JSON following this structure:
#             {{
#             "question": "Original query",
#             "subquestions": [
#                 {{
#                 "question": "Subquestion 1",
#                 "subquestions": [
#                     {{
#                     "question": "Sub-subquestion",
#                     "subquestions": null
#                     }}
#                 ]
#                 }},
#                 {{
#                 "question": "Subquestion 2",
#                 "subquestions": null
#                 }}
#             ]
#             }}""" 

# def get_web_prompt(max_depth, max_total_nodes):
#         return get_base_prompt(max_depth, max_total_nodes) + """
#                 Web Search Focus:
#                 - Target current, factual information
#                 - Prioritize authoritative sources
#                 - Consider recent developments
#                 - Include verification questions"""

# def get_scholar_prompt(max_depth, max_total_nodes):
#         return get_base_prompt(max_depth, max_total_nodes) + """
#                 Academic Focus:
#                 - Target peer-reviewed research
#                 - Include methodology questions
#                 - Consider theoretical frameworks
#                 - Focus on empirical evidence"""

# def get_video_prompt(max_depth, max_total_nodes):
#     return get_base_prompt(max_depth, max_total_nodes) + """
#                 Video Focus:
#                 - Target demonstrations and tutorials
#                 - Focus on visual explanations
#                 - Prioritize step-by-step content
#                 - Consider production quality"""

# def get_image_prompt(max_depth, max_total_nodes):
#     return get_base_prompt(max_depth, max_total_nodes) + """
#                 Visual Focus:
#                 - Target diagrams and illustrations
#                 - Focus on visual attributes
#                 - Prioritize technical visualizations
#                 - Consider multiple viewpoints"""





# def get_decomposition_prompt(main_query, max_depth, max_total_nodes, context_type=None):
#     """
#     Constructs an advanced prompt optimized for R1 DeepSeek.
#     This prompt leverages best practices from MindSearch and DeepSearch,
#     guiding the recursive decomposition of complex queries into a hierarchical tree of
#     atomic, independent, and searchable sub-questions.
#     """
#     prompt = f"""You are a strategic query decomposition engine employing deep hierarchical reasoning. Create an optimal search plan through systematic question breakdown while maintaining strict structural constraints.

#             **Analysis Parameters**
#             - Main Query: {main_query}
#             - Max Depth: {max_depth} (root=0)
#             - Max Nodes: {max_total_nodes} (including all levels)
#             - Precision Threshold: Maintain 100% relevance coverage
#             - Resource Efficiency: Minimize redundant nodes

#             **Reasoning Framework**
#             1. Prerequisite Identification: Map foundational concepts required for root question resolution
#             2. Scope Partitioning: Split domains using MECE (Mutually Exclusive, Collectively Exhaustive) principle
#             3. Dependency Graph: Order subquestions by:
#             - Temporal/logical prerequisites
#             - Conceptual dependency
#             - Information flow direction
#             4. Parallel Processing: Identify independent branches for concurrent resolution

#             **Decomposition Guidelines**
#             - Apply divide-and-conquer strategy with balanced branching
#             - Use entity-centric breakdown for complex subjects
#             - Implement dimensional analysis for:
#             - Temporal aspects (past/present/future)
#             - Geographical scope
#             - Stakeholder perspectives
#             - Categorical distinctions
#             - Prioritize:
#             - Atomicity: Each leaf node should be independently researchable
#             - Specificity: Avoid open-ended questions
#             - Operationalizability: Ensure searchability with modern tools
#             - Neutrality: Remove inherent assumptions

#             **Structural Constraints**
#             - Strictly enforce depth limit {max_depth} using breadth-first expansion
#             - Node count must not exceed {max_total_nodes} (current count = 1 for root)
#             - Leaf nodes must be terminal (subquestions: null)
#             - Maintain tree balance (max 3-5 branches per node)

#             **Output Requirements**
#             - JSON structure integrity
#             - Natural language questions (12-25 words)
#             - Terminal nodes as null
#             - No markdown formatting
#             - Lexical precision (avoid synonym variations)
#             - Categorical consistency within branches

#             **Quality Assurance**
#             1. Cross-layer consistency check
#             2. Loop prevention (no circular dependencies)
#             3. Coverage validation against root question
#             4. Search feasibility assessment for leaf nodes


# # OUTPUT FORMAT
# Return VALID JSON matching this structure:
# {OUTPUT_FORMAT}

# Make sure your response is in valid, parseable JSON format with no explanations before or after.
# """
#     if context_type:
#         prompt += f"\n\nNote: This query is specifically for {context_type.upper()} search context."
#     if context_type == "web":
#         prompt +=  """
#                 Web Search Focus:
#                 - Target current, factual information
#                 - Prioritize authoritative sources
#                 - Consider recent developments
#                 - Include verification questions"""
#     if context_type == "scholar":
#         prompt += """
#                 Academic Focus:
#                 - Target peer-reviewed research
#                 - Include methodology questions
#                 - Consider theoretical frameworks
#                 - Focus on empirical evidence"""
#     if context_type == "video":
#         prompt += """
#                 Video Search Focus:
#                 - Target demonstrations and tutorials
#                 - Focus on visual explanations
#                 - Prioritize step-by-step content
#                 - Consider production quality"""
#     if context_type == "image":
#         prompt += """
#                 Image Search Focus:
#                 - Target diagrams and illustrations
#                 - Focus on visual attributes
#                 - Prioritize technical visualizations
#                 - Consider multiple viewpoints"""
#     return prompt




OUTPUT_FORMAT = '''{
  "question": "Original query exactly as provided",
  "subquestions": [
    {
      "question": "Clear, searchable subquestion 1",
      "subquestions": [
        {
          "question": "Further refined subquestion 1.1",
          "subquestions": null
        }
      ]
    },
    {
      "question": "Clear, searchable subquestion 2",
      "subquestions": null
    }
  ]
}'''


def get_decomposition_prompt(main_query, max_depth, max_total_nodes, context_type=None):
    """
    Generates an enhanced prompt for Deepseek to decompose a query hierarchically,
    inspired by structured system decomposition principles.
    """
    # Context hint can be optionally added to the main query if provided
    query_with_context = f"Context: [{context_type}]\nMain Query: {main_query}" if context_type else main_query
    # Construct the prompt
#     prompt = f"""<|system|>
# **Role**: Query Decomposition Expert
# **Objective**: Break down complex queries into hierarchical, atomic subquestions using behavioral equivalence principles.
# **Key Requirements**:
# 1. Create {max_depth} abstraction layers with max {max_total_nodes} total nodes
# 2. Parent nodes must behaviorally equivalent to their sub-plans
# 3. Leaf nodes must be atomic/researchable
# 4. Output ONLY valid JSON
# **Decomposition Process**:
# 1. Analyze query components and relationships
# 2. Map information flow dependencies
# 3. Recursively substitute complex nodes with equivalent sub-plans
# 4. Validate atomicity at leaf nodes
# 5. Order by logical priority
# **Constraints**:
# - Depth ≤ {max_depth} • Nodes ≤ {max_total_nodes}
# - JSON output ONLY
# - No explanatory text
# **Output Structure**:
# {OUTPUT_FORMAT}
# </|system|>
# <|user|>
# **Main Query**: {query_with_context}
# **Decomposition Requirements**:
# - Behavioral equivalence at substitution nodes
# - Hierarchical abstraction layers
# - Strict node/depth limits
# Generate the decomposition plan:</|user|>
# """
    
    prompt = f"""<|system|>
**Role**: Query Decomposition Expert
**Objective**: Break down complex queries into hierarchical, atomic subquestions using behavioral equivalence principles.
**Key Requirements**:
1. Create {max_depth} abstraction layers with max {max_total_nodes} total nodes
2. Parent nodes must behaviorally equivalent to their sub-plans
3. Leaf nodes must be atomic/researchable
4. Output ONLY valid JSON
5. you must coreference of entities when decomposing using directly the actual names of entities in the main query
6. you must use the exact names of entities in the main query
**Decomposition Process**:
1. Analyze query components and relationships
2. Map information flow dependencies
3. Recursively substitute complex nodes with equivalent sub-plans
4. Validate atomicity at leaf nodes
5. Order by logical priority
6. use coreferencing in the subquestions using the exact names of entities in the main query
7. sub questions must be formatted as questions, not as statements
**Constraints**:
- Depth ≤ {max_depth} • Nodes ≤ {max_total_nodes}
- JSON output ONLY
- No explanatory text
**Output Structure**:
{OUTPUT_FORMAT}
</|system|>
<|user|>
**Main Query**: {query_with_context}
**Decomposition Requirements**:
- Behavioral equivalence at substitution nodes
- Hierarchical abstraction layers
- Strict node/depth limits
Generate the decomposition plan:</|user|>
"""
    
    # Append context-specific guidance if provided
    if context_type:
        # Define recognized contexts
        recognized_contexts = ["web", "scholar", "video", "image"]
        # Make comparison case-insensitive and check if any recognized keyword is present
        context_type_lower = context_type.lower()
        is_recognized = any(ctx in context_type_lower for ctx in recognized_contexts)
        # If it's a recognized context, add a simple system message indicating the target domain
        if is_recognized:
            # Use the original user-provided context_type for display
            display_context_type = context_type
            prompt += f"""
                        <|system|>
                        **Target Search Domain**: {display_context_type}
                        (This indicates the intended source for answering the subquestions, do not let it bias the decomposition structure itself.)
                        </|system|>"""
    return prompt



# ## 2. What is the average number of pre-2020 works on the open researcher and contributor identification pages of the people whose identification is in this file?
# - Task ID: `bec74516-02fc-48dc-b202-55e78d0e17cf`
# - Level: `3`
# - File: `bec74516-02fc-48dc-b202-55e78d0e17cf.jsonld`
# - Final answer: **26.4**
# - Duration: 15 minutes
# - Number of steps: 4
# - Tools: 1. Web browser 2. Search engine 3. Calculator 4. JSONLD file access
# ### Steps
# ```text
# 1. Opened the JSONLD file.
# 2. Opened each ORCID ID.
# 3. Counted the works from pre-2022.
# 4. Took the average: (54 + 61 + 1 + 16 + 0) / 5 = 132 / 5 = 26.4.
# ```
# ### steps updated 
# Step 1: Opened the JSON-LD File and Accessed Author IDs
# First, you opened the specified JSON-LD file. Within that file, you navigated to the author section and extracted the unique identifier (id) for each author. The Uniform Resource Identifier (URI) for each author's ORCID record was accessed.
# The ORCID iDs you accessed were:
# https://orcid.org/0000-0003-0396-0333
# https://orcid.org/0000-0002-2605-6569
# https://orcid.org/0000-0001-6102-7846
# https://orcid.org/0000-0002-0209-2784
# https://orcid.org/0000-0002-1053-2030
# Step 2: Counted the Articles for Each ORCID iD
# Next, you visited each ORCID profile and tallied the number of articles associated with each record.
# Your counts were as follows:
# ORCID iD ...0333: 54 articles
# ORCID iD ...6569: 61 articles
# ORCID iD ...7846: 1 article
# ORCID iD ...2784: 65 articles
# ORCID iD ...2030: 0 articles
# Step 3: Calculated the Average
# Finally, to determine the average number of articles per author, you summed the article counts and divided by the total number of authors.
# The calculation is:

# 54+61+1+65+0/5 = 181/5=36.2
# Your final average of 36.2 is correct.
