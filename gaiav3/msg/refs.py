from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlparse


@dataclass(frozen=True, slots=True)
class ValueRef:
    kind: str
    task_id: str | None
    pointer: str
    default: object | None = None


def parse_ref(value: object) -> ValueRef | None:
    if isinstance(value, dict) and "$gaia_ref" in value and set(value.keys()) <= {"$gaia_ref", "default"}:
        uri = value["$gaia_ref"]
        if not isinstance(uri, str):
            raise ValueError("Invalid $gaia_ref: must be a string URI.")
        default = value.get("default")
        ref = _parse_uri(uri)
        if default is None:
            return ref
        return ValueRef(kind=ref.kind, task_id=ref.task_id, pointer=ref.pointer, default=default)

    if isinstance(value, str) and value.startswith("gaia://"):
        return _parse_uri(value)

    return None


def format_ref(ref: ValueRef, *, style: str = "uri") -> str | dict[str, object]:
    if style not in {"uri", "object"}:
        raise ValueError("style must be 'uri' or 'object'")

    uri = _format_uri(ref)
    if style == "uri":
        return uri

    obj: dict[str, object] = {"$gaia_ref": uri}
    if ref.default is not None:
        obj["default"] = ref.default
    return obj


def _parse_uri(uri: str) -> ValueRef:
    parsed = urlparse(uri)
    if parsed.scheme != "gaia":
        raise ValueError(f"Unsupported ref scheme: {parsed.scheme!r}")

    if parsed.netloc == "task":
        parts = parsed.path.lstrip("/").split("/")
        if len(parts) != 2:
            raise ValueError("Task ref URI must be gaia://task/<task_id>/<output|input>#<json_pointer>")
        task_id, io_kind = parts
        if io_kind not in {"output", "input"}:
            raise ValueError("Task ref kind must be 'output' or 'input'")
        kind = "task_output" if io_kind == "output" else "task_input"
        pointer = parsed.fragment or ""
        if pointer and not pointer.startswith("/"):
            raise ValueError("Task ref fragment must be a JSON Pointer beginning with '/'.")
        return ValueRef(kind=kind, task_id=task_id, pointer=pointer)

    if parsed.netloc == "env":
        name = parsed.path.lstrip("/")
        if not name:
            raise ValueError("Env ref URI must be gaia://env/<NAME>")
        return ValueRef(kind="env", task_id=None, pointer=name)

    raise ValueError(f"Unsupported ref host: {parsed.netloc!r}")


def _format_uri(ref: ValueRef) -> str:
    if ref.kind in {"task_output", "task_input"}:
        if not ref.task_id:
            raise ValueError("task_id is required for task refs")
        io_kind = "output" if ref.kind == "task_output" else "input"
        fragment = f"#{ref.pointer}" if ref.pointer else "#"
        return f"gaia://task/{ref.task_id}/{io_kind}{fragment}"

    if ref.kind == "env":
        if not ref.pointer:
            raise ValueError("env ref requires pointer to be the environment variable name")
        return f"gaia://env/{ref.pointer}"

    raise ValueError(f"Unsupported ref kind: {ref.kind!r}")
