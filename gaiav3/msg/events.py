from __future__ import annotations

from enum import Enum
from typing import NotRequired, TypedDict

from .types import JSONObject, JSONValue, RunId, TaskId


class MessageType(str, Enum):
    RUN_STARTED = "gaia.run.started"
    RUN_FINISHED = "gaia.run.finished"
    TASK_STARTED = "gaia.task.started"
    TASK_SUCCEEDED = "gaia.task.succeeded"
    TASK_FAILED = "gaia.task.failed"
    TOOL_CALLED = "gaia.tool.called"
    TOOL_RETURNED = "gaia.tool.returned"


class RunStartedData(TypedDict, total=False):
    run_id: RunId
    user_query: str
    metadata: JSONObject


class RunFinishedData(TypedDict, total=False):
    run_id: RunId
    status: str
    summary: JSONObject


class TaskStartedData(TypedDict, total=False):
    run_id: RunId
    task_id: TaskId
    task_name: str
    action: str
    attempt: int
    raw_parameters: JSONObject


class TaskSucceededData(TypedDict, total=False):
    run_id: RunId
    task_id: TaskId
    task_name: str
    action: str
    attempt: int
    resolved_parameters: JSONObject
    output: JSONValue
    timing_seconds: float


class TaskFailedData(TypedDict, total=False):
    run_id: RunId
    task_id: TaskId
    task_name: str
    action: str
    attempt: int
    resolved_parameters: JSONObject
    error: str
    timing_seconds: float


class ToolCalledData(TypedDict, total=False):
    run_id: RunId
    task_id: TaskId
    action: str
    attempt: int
    resolved_parameters: JSONObject
    timeout_seconds: NotRequired[float]


class ToolReturnedData(TypedDict, total=False):
    run_id: RunId
    task_id: TaskId
    action: str
    attempt: int
    output: JSONValue
    timing_seconds: float

