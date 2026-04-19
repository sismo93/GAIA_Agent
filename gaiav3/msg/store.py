from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field

from .envelope import Message
from .errors import InvalidMessageError
from .events import MessageType


def _require_str(data: Mapping[str, object], key: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value:
        raise InvalidMessageError(f"Message data must include non-empty '{key}'.")
    return value


@dataclass(slots=True)
class MessageStore:
    messages: list[Message] = field(default_factory=list)
    task_status: dict[str, str] = field(default_factory=dict)
    task_outputs: dict[str, object] = field(default_factory=dict)
    task_raw_outputs: dict[str, object] = field(default_factory=dict)
    task_inputs: dict[str, object] = field(default_factory=dict)
    timings: dict[str, float] = field(default_factory=dict)

    def publish(self, msg: Message) -> None:
        self.messages.append(msg)

        if msg.type == MessageType.TASK_STARTED.value:
            data = msg.data
            task_id = _require_str(data, "task_id")
            self.task_status[task_id] = "started"
            if "raw_parameters" in data:
                self.task_inputs[task_id] = data["raw_parameters"]
            return

        if msg.type == MessageType.TOOL_CALLED.value:
            data = msg.data
            task_id = _require_str(data, "task_id")
            if "resolved_parameters" in data:
                self.task_inputs[task_id] = data["resolved_parameters"]
            return

        if msg.type == MessageType.TASK_SUCCEEDED.value:
            data = msg.data
            task_id = _require_str(data, "task_id")
            if "output" not in data:
                raise InvalidMessageError("TaskSucceeded message must include 'output'.")
            self.task_status[task_id] = "succeeded"
            raw_output = data["output"]
            self.task_raw_outputs[task_id] = raw_output
            self.task_outputs[task_id] = _payload_from_output(raw_output)
            if "timing_seconds" in data and isinstance(data["timing_seconds"], (int, float)):
                self.timings[task_id] = float(data["timing_seconds"])
            return

        if msg.type == MessageType.TASK_FAILED.value:
            data = msg.data
            task_id = _require_str(data, "task_id")
            self.task_status[task_id] = "failed"
            if "timing_seconds" in data and isinstance(data["timing_seconds"], (int, float)):
                self.timings[task_id] = float(data["timing_seconds"])
            return


def _payload_from_output(output: object) -> object:
    if not isinstance(output, dict):
        return output

    status = output.get("status")
    tool_name = output.get("tool_name")
    if isinstance(status, str) and isinstance(tool_name, str) and "data" in output:
        return output.get("data")

    return output
