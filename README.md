# Gaia V3 Pipeline Module

This repository exposes the Gaia V3 planning and execution pipeline as a reusable Python package. Import it directly and wire in your own callbacks without relying on an interactive CLI.

## Installation

The package targets Python 3.10+. Install the repository in editable mode together with the runtime dependencies you use (for example, an LLM client SDK plus `networkx`, `matplotlib`, and `python-dotenv`). One option is:

```bash
pip install -e .
```

The core installation covers the orchestration components. Individual tools may require additional dependencies (for example, HTTP clients or vendor SDKs); install them as needed for your runtime environment.

## Quick Start

```python
import asyncio
from gaiav3 import generate_plan, execute

async def main() -> None:
    problem = "Plan a 5-day food and culture trip to Tokyo in April 2026"

    plan_result = await generate_plan(problem)
    print("Verifier score:", plan_result.score)
    for task in plan_result.plan.get("tasks", []):
        print(task["id"], task["name"], "->", task["orchestration_action"])

    execution_result = await execute(plan_result)
    print("Final answer:", execution_result.final_answer)

asyncio.run(main())
```

### With Custom Callbacks

```python
import asyncio
from gaiav3 import GaiaV3Pipeline

async def log_iteration(attempt: dict[str, object]) -> None:
    print("Iteration", attempt["iteration"], "score", attempt.get("score"))

async def main() -> None:
    pipeline = GaiaV3Pipeline()
    plan_result = await pipeline.generate_plan(
        "Find the best EU destinations for a remote work month in September",
        iteration_callback=log_iteration,
    )
    await pipeline.execute(plan_result)

asyncio.run(main())
```

## Exported API

- `gaiav3.generate_plan(problem: str, **options) -> PlanGenerationResult`
- `gaiav3.execute(plan, **options) -> ExecutionResult`
- `gaiav3.GaiaV3Pipeline` for advanced configuration

Both helper functions are async; use `asyncio.run` or integrate them into your existing event loop.

## Notes

- Load any required API keys through environment variables (for example with `python-dotenv`).
- Execution artifacts are written to the `context/` directory by default.
