# generate_plan Parameters (Default Behaviour)

- `problem`: user request string that drives the pipeline (prompt sent to tool selector, planner, etc.).
- `evaluate`: callback receiving `PlanGenerationResult`; defaults to `None` (no post-evaluation hook).
- `claritycheck`: optional function `(problem, selected_tools) -> clarity_result`; defaults to the built-in `ClarityCheck.run` implementation.
- `clarity_answers`: callable that provides answers to clarity questions; defaults to `None` (the pipeline prompts via stdin when needed).
- `save_plan`: callback invoked with the final `PlanGenerationResult` to persist output; defaults to `save_plan_default` (writes JSON into `saved_plans/`).
- `visualize`: callback invoked with the final `PlanGenerationResult` to render a DAG; defaults to `visualize_plan_default` (PNG via `DAGVisualizer`).
- `threshold`: minimum verifier score required to accept a plan; default `0` reproduces the legacy main behaviour.
- `max_iterations`: optimization passes when the verifier score is below threshold; default `6` like the original CLI.
- `models`: optional map overriding LLM model names for each stage; `None` keeps the pipeline defaults (`openai/gpt-oss-120b`, etc.).
  - Default mapping mirrors the legacy flow: `{"tool_selector": "openai/gpt-oss-120b", "clarity": "openai/gpt-oss-120b", "planner": "openai/gpt-oss-120b", "constraint": "openai/gpt-oss-120b", "verifier": "openai/gpt-oss-120b"}`. Each key maps to a specific block in the pipeline.
- `iteration_callback`: per-iteration hook receiving attempt metadata; default is `iteration_logger_default` (logs plan/constraint info).
- `tool_selection_kwargs`: extra kwargs forwarded to the tool selector; defaults to `None` (legacy settings).
- `selected_tools`: explicit list/dict of tools to skip automatic selection; defaults to `None` so the selector picks tools.
- `return_iterations`: whether to include attempt history in `PlanGenerationResult.iterations`; default `True` matches legacy introspection.
