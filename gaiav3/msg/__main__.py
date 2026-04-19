from __future__ import annotations

import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from gaiav3.msg.envelope import Message
from gaiav3.msg.events import MessageType
from gaiav3.msg.graph import DependencyGraph
from gaiav3.msg.plan import coerce_plan_tasks
from gaiav3.msg.resolve import Resolver
from gaiav3.msg.store import MessageStore


def main() -> None:
    store = MessageStore()
    run_id = "smoke_run"

    store.publish(
        Message.create(
            type=MessageType.RUN_STARTED.value,
            source="gaiav3.msg.smoke",
            subject=f"run/{run_id}",
            data={"run_id": run_id},
            trace_id=run_id,
            correlation_id=run_id,
        )
    )

    store.publish(
        Message.create(
            type=MessageType.TASK_SUCCEEDED.value,
            source="gaiav3.msg.smoke",
            subject=f"run/{run_id}/task/task_1",
            data={
                "run_id": run_id,
                "task_id": "task_1",
                "output": {"items": [{"name": "alice"}, {"name": "bob"}]},
                "timing_seconds": 0.01,
            },
            trace_id=run_id,
            correlation_id=run_id,
        )
    )

    plan = {
        "tasks": [
            {
                "id": "task_1",
                "name": "Produce deterministic output",
                "action": "noop",
                "parameters": {},
                "depends_on": [],
            },
            {
                "id": "task_2",
                "name": "Consume task_1 output",
                "action": "noop",
                "parameters": {
                    "selected_name": {"$gaia_ref": "gaia://task/task_1/output#/items/0/name"}
                },
                "depends_on": ["task_1"],
            },
        ]
    }

    tasks = coerce_plan_tasks(plan)
    graph = DependencyGraph(tasks)
    resolver = Resolver(store)
    resolved = resolver.resolve(tasks[1].parameters)

    print("Resolved parameters for task_2:")
    print(json.dumps(resolved, indent=2))
    print("Topological layers:")
    print([sorted(layer) for layer in graph.topological_layers()])


if __name__ == "__main__":
    main()
