import asyncio
import json
import logging
import re
import datetime
from pathlib import Path
from typing import Any, Awaitable

from gaiav3 import execute, generate_plan
from gaiav3.dag_visualizer import DAGVisualizer
from gaiav3.pipeline import PlanGenerationResult
from gaiav3.msg import MessageStore, Resolver
from gaiav3.utils import safe_extract_json
from pro_planner import run_phase_zero_demo

LOGGER = logging.getLogger(__name__)

SAVED_PLANS_DIR = Path("saved_plans")
PHASE0_RUNS_DIR = Path("context") / "phase0_runs"
DEFAULT_QUERY = (
    "plan my trip to thiland, find the top 3 cities and find me the best hotel in each city "
    "also find the best activity nearby the selected hotel for each city, plan for oct 1 to oct 30 "
    "2025 for 1 adult please use USD, find flights as well and also find filghts to travel between "
    "differetn cities in thiland"
)


class CLIError(RuntimeError):
    """Raised when the interactive CLI encounters a recoverable issue."""


def _run_async_task(task: Awaitable[Any]) -> Any:
    return asyncio.run(task)


def _visualize_plan(plan_payload: dict[str, Any], *, query: str | None = None, score: float | None = None,
                    plan_feedback: str | None = None) -> None:
    # Phase 0 plans are "subtask" plans (problem/inputs/outputs) without executable tool actions.
    # The DAG visualizer expects canonical tasks (action/parameters). If needed, adapt the plan
    # into a visualization-only canonical schema.
    tasks_obj = plan_payload.get("tasks") if isinstance(plan_payload, dict) else None
    if isinstance(tasks_obj, list) and tasks_obj:
        first = next((t for t in tasks_obj if isinstance(t, dict)), {})
        is_phase0_legacy = "action" not in first and "parameters" not in first and "problem" in first
        is_phase0_enhanced = "action" not in first and "parameters" not in first and "planner_input" in first
        if is_phase0_legacy or is_phase0_enhanced:
            adapted_tasks: list[dict[str, Any]] = []
            for task in tasks_obj:
                if not isinstance(task, dict):
                    continue
                task_id = task.get("id")
                if not isinstance(task_id, str):
                    continue
                adapted_tasks.append(
                    {
                        "id": task_id,
                        "name": task.get("name") or task_id,
                        "action": "phase0_subtask",
                        "parameters": {
                            "objective": task.get("objective", ""),
                            "planner_input": task.get("planner_input", {}),
                            "problem": task.get("problem", ""),
                            "inputs": task.get("inputs", {}),
                            "outputs": task.get("outputs", {}),
                        },
                        "depends_on": task.get("depends_on", []),
                    }
                )
            plan_payload = {"tasks": adapted_tasks}

    visualizer = DAGVisualizer()
    visualizer.parse_tasks(plan_payload)
    visualizer.print_analysis()

    feedback_payload: dict[str, Any] | None = None
    if score is not None or plan_feedback:
        feedback_payload = {
            "score": score if score is not None else "N/A",
            "plan_feedback": plan_feedback or "",
        }

    visualizer.plot_dag(show_details=True, user_input=query, verifier_feedback=feedback_payload)


def _maybe_execute(plan: PlanGenerationResult | dict[str, Any], *, problem: str | None = None) -> None:
    choice = input("Execute this plan? (y/n): ").strip().lower()
    if choice not in {"y", "yes"}:
        print("Execution skipped.")
        return

    print("\nStarting execution...\n")
    result = _run_async_task(execute(plan, problem=problem))

    if result.final_answer:
        print("\nFinal answer:\n", result.final_answer)
    else:
        print("Execution finished. Inspect the context directory for detailed outputs.")
        print(f"Context: {Path(result.context_dir).resolve()}")


def _generate_flow() -> None:
    query = input("Enter your travel request (leave blank for default): ").strip()
    if not query:
        query = DEFAULT_QUERY
        print("Using default request.\n")

    result = _run_async_task(generate_plan(query))

    if not isinstance(result.plan, dict) or not result.plan.get("tasks"):
        print("Generated plan did not include any tasks; nothing to visualize.")
        return

    print("\nPlan generated.")
    if result.score is not None:
        print(f"Verifier score: {result.score}")

    feedback_text = None
    if result.verifier_feedback:
        feedback_text = result.verifier_feedback.get("plan_feedback")

    _visualize_plan(result.plan, query=query, score=result.score, plan_feedback=feedback_text)
    _maybe_execute(result, problem=query)


def _list_saved_plan_paths() -> list[Path]:
    if not SAVED_PLANS_DIR.exists():
        return []
    return sorted(SAVED_PLANS_DIR.glob("*.json"))


def _load_plan_from_disk(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    tasks = data.get("tasks") if isinstance(data, dict) else None
    if not isinstance(tasks, list) or not tasks:
        raise CLIError(f"Plan file '{path}' does not contain a populated task list.")
    return data


def _slugify(text: str, length: int = 30) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    return slug[:length] or "plan"


def _save_phase_zero_plan(plan_payload: dict[str, Any], *, query: str) -> Path:
    tasks = plan_payload.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        raise CLIError("Phase 0 plan payload did not contain any tasks.")

    SAVED_PLANS_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.datetime.now(tz=datetime.timezone.utc).strftime("%Y%m%d_%H%M%S")
    slug = _slugify((query or "phase0").replace("\n", " ").strip())
    path = SAVED_PLANS_DIR / f"phase0_plan_{slug}_{timestamp}.json"

    metadata = {
        "plan_metadata": {
            "name": f"Phase 0 Plan - {slug.replace('_', ' ').title()}",
            "description": f"Phase 0 (decomposition demo) plan for: {query[:200]}",
            "created_date": datetime.datetime.now(tz=datetime.timezone.utc).isoformat().replace("+00:00", "Z"),
            "generation_info": {
                "query": query,
                "auto_generated": True,
                "phase": "phase0",
            },
        },
        "tasks": tasks,
    }

    path.write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def _is_phase0_plan(plan_payload: dict[str, Any]) -> bool:
    generation_info = plan_payload.get("plan_metadata", {}).get("generation_info", {})
    if generation_info.get("phase") == "phase0":
        return True

    tasks = plan_payload.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        return False
    first = next((t for t in tasks if isinstance(t, dict)), {})
    return "planner_input" in first or "problem" in first


def _choose_phase0_plan_path() -> Path | None:
    plans = _list_saved_plan_paths()
    if not plans:
        print("No plans found in 'saved_plans'. Generate one first.")
        return None

    phase0_plans: list[Path] = []
    for path in plans:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(data, dict) and _is_phase0_plan(data):
            phase0_plans.append(path)

    if not phase0_plans:
        print("No Phase 0 plans found in 'saved_plans'.")
        return None

    print("\nAvailable Phase 0 plans:")
    for index, plan_path in enumerate(phase0_plans, start=1):
        print(f"  {index}. {plan_path.name}")

    selection = input("Select a plan by number or enter a path (blank cancels): ").strip()
    if not selection:
        return None

    chosen_path: Path
    if selection.isdigit():
        idx = int(selection) - 1
        if 0 <= idx < len(phase0_plans):
            chosen_path = phase0_plans[idx]
        else:
            print("Invalid selection.")
            return None
    else:
        chosen_path = Path(selection)

    if not chosen_path.exists():
        print(f"Plan file not found: {chosen_path}")
        return None

    return chosen_path


def _iter_gaia_ref_uris(obj: object) -> set[str]:
    uris: set[str] = set()
    if isinstance(obj, dict):
        if "$gaia_ref" in obj and isinstance(obj.get("$gaia_ref"), str):
            uris.add(obj["$gaia_ref"])
            return uris
        for v in obj.values():
            uris |= _iter_gaia_ref_uris(v)
    elif isinstance(obj, list):
        for v in obj:
            uris |= _iter_gaia_ref_uris(v)
    return uris


def _render_phase0_prompt(task: dict[str, Any], *, resolver: Resolver) -> str:
    planner_input = task.get("planner_input") or {}
    prompt = (planner_input.get("prompt") or "").strip()
    context_obj = planner_input.get("context") or {}

    # Replace gaia:// URIs in the prompt with resolved values (JSON-serialized),
    # so the prompt is self-contained for a third-party planner.
    if isinstance(context_obj, dict):
        uris = sorted(_iter_gaia_ref_uris(context_obj))
        for uri in uris:
            try:
                resolved_value = resolver.resolve({"$gaia_ref": uri})
            except Exception:
                resolved_value = f"<UNRESOLVED:{uri}>"
            replacement = json.dumps(resolved_value, ensure_ascii=False, default=str)
            prompt = prompt.replace(uri, replacement)

    expected_schema = planner_input.get("expected_output_schema")
    if isinstance(expected_schema, dict):
        prompt = (
            prompt
            + "\n\n"
            + "Return ONLY valid JSON matching this schema:\n"
            + json.dumps(expected_schema, indent=2, ensure_ascii=False)
            + "\n"
        )

    return prompt.strip()


def _topological_order_phase0(tasks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    tasks_by_id: dict[str, dict[str, Any]] = {}
    for task in tasks:
        if isinstance(task, dict) and isinstance(task.get("id"), str):
            tasks_by_id[task["id"]] = task

    pending = set(tasks_by_id.keys())
    completed: set[str] = set()
    ordered: list[dict[str, Any]] = []

    while pending:
        ready = []
        for task_id in sorted(pending):
            deps = tasks_by_id[task_id].get("depends_on", [])
            deps = deps if isinstance(deps, list) else []
            if all(isinstance(d, str) and d in completed for d in deps):
                ready.append(task_id)

        if not ready:
            raise CLIError(f"Phase 0 plan has unresolved dependencies / cycle. Remaining: {sorted(pending)}")

        for task_id in ready:
            pending.remove(task_id)
            ordered.append(tasks_by_id[task_id])
            completed.add(task_id)

    return ordered


def _execute_phase0_plan(plan_payload: dict[str, Any], *, label: str) -> None:
    tasks = plan_payload.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        raise CLIError("Phase 0 plan does not contain tasks.")

    ordered = _topological_order_phase0([t for t in tasks if isinstance(t, dict)])

    run_id = datetime.datetime.now(tz=datetime.timezone.utc).strftime("%Y%m%d_%H%M%S")
    PHASE0_RUNS_DIR.mkdir(parents=True, exist_ok=True)
    run_dir = PHASE0_RUNS_DIR / f"{_slugify(label)}_{run_id}"
    run_dir.mkdir(parents=True, exist_ok=True)

    print(f"\nRunning Phase 0 plan ({len(ordered)} subtasks).")
    print(f"Run dir: {run_dir}\n")

    store = MessageStore()
    resolver = Resolver(store, strict=True)
    phase0_outputs: dict[str, object] = {}

    def _execute_one(task_index: int, task_obj: dict[str, Any]) -> tuple[object, Path]:
        task_id_local = task_obj.get("id", f"task_{task_index}")
        name_local = task_obj.get("name", task_id_local)
        objective_local = task_obj.get("objective", "")

        # Make upstream outputs available for $gaia_ref resolution.
        store.task_outputs = dict(phase0_outputs)

        prompt_local = _render_phase0_prompt(task_obj, resolver=resolver)
        prompt_path_local = run_dir / f"{task_id_local}_prompt.txt"
        prompt_path_local.write_text(prompt_local + "\n", encoding="utf-8")

        print(f"[{task_index}/{len(ordered)}] {task_id_local} — {name_local}")
        if objective_local:
            print(f"  objective: {objective_local}")

        plan_result_local = _run_async_task(generate_plan(prompt_local))
        exec_result_local = _run_async_task(execute(plan_result_local, problem=prompt_local))

        (run_dir / f"{task_id_local}_plan.json").write_text(
            json.dumps(plan_result_local.plan, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        (run_dir / f"{task_id_local}_execution.json").write_text(
            json.dumps(
                {
                    "completed_tasks": exec_result_local.completed_tasks,
                    "failed_tasks": exec_result_local.failed_tasks,
                    "final_answer": exec_result_local.final_answer,
                    "context_dir": exec_result_local.context_dir,
                    "tasks_dir": exec_result_local.tasks_dir,
                    "summary_path": exec_result_local.summary_path,
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        expected_schema_local = (task_obj.get("planner_input") or {}).get("expected_output_schema")
        parsed_local = safe_extract_json(exec_result_local.final_answer or "")

        if parsed_local:
            output_path_local = run_dir / f"{task_id_local}_output.json"
            output_path_local.write_text(
                json.dumps(parsed_local, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
            output_value: object = parsed_local
        else:
            output_path_local = run_dir / f"{task_id_local}_output.txt"
            output_path_local.write_text((exec_result_local.final_answer or "") + "\n", encoding="utf-8")
            output_value = exec_result_local.final_answer or ""

        if isinstance(expected_schema_local, dict) and isinstance(output_value, dict):
            required = expected_schema_local.get("required")
            if isinstance(required, list):
                missing = [k for k in required if isinstance(k, str) and k not in output_value]
                if missing:
                    print(f"  ⚠️  Missing required fields: {missing}")

        print(f"  saved: {output_path_local.name}")
        return output_value, output_path_local

    for index, task in enumerate(ordered, start=1):
        task_id = str(task.get("id", f"task_{index}"))
        while True:
            output_value, output_path = _execute_one(index, task)

            print("\nTask output preview:")
            if isinstance(output_value, dict):
                print(json.dumps(output_value, indent=2, ensure_ascii=False))
            else:
                text = str(output_value)
                print(text if len(text) <= 1200 else (text[:1200] + "\n... (truncated)"))

            print("\nNext action:")
            print("  [enter] continue")
            print("  r      rerun this subtask")
            print("  e      edit/override output (JSON)")
            print("  q      quit run")
            choice = input("> ").strip().lower()

            if choice in {"", "c", "continue"}:
                phase0_outputs[task_id] = output_value
                print("")
                break

            if choice in {"r", "rerun"}:
                print("\nRerunning...\n")
                continue

            if choice in {"e", "edit", "override"}:
                expected_schema = (task.get("planner_input") or {}).get("expected_output_schema")
                print("\nPaste a JSON object to override this task output (blank cancels):")
                override_text = input("> ").strip()
                if not override_text:
                    print("Override canceled.\n")
                    continue
                try:
                    override_obj = json.loads(override_text)
                except json.JSONDecodeError as exc:
                    print(f"Invalid JSON: {exc}\n")
                    continue

                if isinstance(expected_schema, dict):
                    required = expected_schema.get("required")
                    if isinstance(required, list) and isinstance(override_obj, dict):
                        missing = [k for k in required if isinstance(k, str) and k not in override_obj]
                        if missing:
                            print(f"Override missing required fields: {missing}\n")
                            continue

                phase0_outputs[task_id] = override_obj
                output_path.write_text(
                    json.dumps(override_obj, indent=2, ensure_ascii=False),
                    encoding="utf-8",
                )
                print(f"Override saved to: {output_path.name}\n")
                break

            if choice in {"q", "quit", "exit"}:
                print("\nStopping Phase 0 run.\n")
                print(f"Outputs so far: {run_dir}\n")
                return

            print("Unrecognized choice.\n")

    print("Phase 0 plan execution complete.")
    print(f"Outputs: {run_dir}\n")


def _coerce_phase_zero_result(payload: Any) -> dict[str, Any] | None:
    """Normalize Phase 0 responses into a task dictionary when possible."""

    if isinstance(payload, dict):
        tasks = payload.get("tasks")
        if isinstance(tasks, list) and tasks:
            return payload
        return None

    if isinstance(payload, str):
        text = payload.strip()
        if not text:
            return None
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError:
            return None
        tasks = parsed.get("tasks") if isinstance(parsed, dict) else None
        if isinstance(tasks, list) and tasks:
            return parsed
        return None

    return None


def _choose_plan_path() -> Path | None:
    plans = _list_saved_plan_paths()
    if not plans:
        print("No plans found in 'saved_plans'. Generate one first.")
        return None

    print("\nAvailable saved plans:")
    for index, plan_path in enumerate(plans, start=1):
        print(f"  {index}. {plan_path.name}")

    selection = input("Select a plan by number or enter a path (blank cancels): ").strip()
    if not selection:
        return None

    chosen_path: Path
    if selection.isdigit():
        idx = int(selection) - 1
        if 0 <= idx < len(plans):
            chosen_path = plans[idx]
        else:
            print("Invalid selection.")
            return None
    else:
        chosen_path = Path(selection)

    if not chosen_path.exists():
        print(f"Plan file not found: {chosen_path}")
        return None

    return chosen_path


def _load_flow() -> None:
    plan_path = _choose_plan_path()
    if plan_path is None:
        return

    plan_payload = _load_plan_from_disk(plan_path)

    generation_info = plan_payload.get("plan_metadata", {}).get("generation_info", {})
    query = generation_info.get("query") or plan_payload.get("plan_metadata", {}).get("name")

    print(f"\nLoaded plan from {plan_path}.")
    _visualize_plan(plan_payload, query=query)
    _maybe_execute(plan_payload, problem=query)


def _run_phase_zero() -> None:
    mission = input(
        "\nPhase 0 mission prompt (leave blank to use the sample scenario):\n> "
    ).strip()
    if not mission:
        print("\nUsing default Phase 0 mission.\n")
    else:
        print("\nRunning Phase 0 decomposition demo...\n")
    mission_label = mission or "Phase 0 mission"
    raw_result = _run_async_task(run_phase_zero_demo(mission=mission or None))
    result = _coerce_phase_zero_result(raw_result)

    if result is None:
        print("\n⚠️  Phase 0 planner did not return a structured plan. Raw response:\n")
        print(raw_result)

        retry = input("\nRetry with the default sample mission? (y/n): ").strip().lower()
        if retry not in {"y", "yes"}:
            return

        raw_result = _run_async_task(run_phase_zero_demo())
        mission_label = "Phase 0 mission"
        result = _coerce_phase_zero_result(raw_result)
        if result is None:
            print("\n⚠️  Phase 0 sample mission also failed to produce a structured plan.\n")
            print(raw_result)
            raise CLIError("Phase 0 sample mission failed to produce a structured plan.")

    if isinstance(raw_result, str):
        print("\nRecovered Phase 0 tasks from raw response; plotting generic task graph.\n")

    print(json.dumps(result, indent=2, ensure_ascii=False))
    try:
        saved_path = _save_phase_zero_plan(result, query=mission_label)
        print(f"\nSaved Phase 0 plan to: {saved_path}")
    except Exception as exc:  # noqa: BLE001 - saving is best-effort for demo flow
        LOGGER.warning("Failed to save Phase 0 plan: %s", exc)

    print("\nVisualizing Phase 0 task graph...\n")
    _visualize_plan(result, query=mission_label, score=None, plan_feedback=None)

def _run_phase_zero_plan() -> None:
    plan_path = _choose_phase0_plan_path()
    if plan_path is None:
        return

    plan_payload = _load_plan_from_disk(plan_path)
    generation_info = plan_payload.get("plan_metadata", {}).get("generation_info", {})
    label = generation_info.get("query") or plan_payload.get("plan_metadata", {}).get("name") or plan_path.stem

    _execute_phase0_plan(plan_payload, label=str(label))


def _print_menu() -> None:
    print("\n================ Gaia V3 ================")
    print("0. Phase 0: Run decomposition demo")
    print("1. Generate new plan")
    print("2. Load saved plan")
    print("4. Phase 0: Run saved Phase 0 plan")
    print("3. Exit")


def _handle_choice(choice: str) -> bool:
    if choice in {"0", "phase0", "p0"}:
        _run_phase_zero()
        return True
    if choice in {"1", "g", "generate"}:
        _generate_flow()
        return True
    if choice in {"2", "l", "load"}:
        _load_flow()
        return True
    if choice in {"4", "phase0run", "p0run"}:
        _run_phase_zero_plan()
        return True
    if choice in {"3", "q", "quit", "exit"}:
        print("Goodbye!")
        return False
    print("Unrecognized option. Please choose 0, 1, 2, or 3.")
    return True


def main() -> None:
    logging.basicConfig(level=logging.INFO)

    while True:
        _print_menu()
        choice = input("Select an option (0-3): ").strip().lower()

        try:
            if not _handle_choice(choice):
                break
        except CLIError as error:
            LOGGER.error("%s", error)
        except Exception:  # noqa: BLE001 - keep loop alive on unexpected errors
            LOGGER.exception("Unexpected error while handling menu choice")


if __name__ == "__main__":
    main()
