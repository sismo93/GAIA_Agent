from __future__ import annotations

import os

from .errors import UnresolvedReferenceError
from .path import get_by_pointer
from .refs import ValueRef, format_ref, parse_ref
from .store import MessageStore


class Resolver:
    def __init__(
        self,
        store: MessageStore,
        *,
        context: dict[str, object] | None = None,
        strict: bool = True,
    ) -> None:
        self._store = store
        self._context = context or {}
        self._strict = strict

    def resolve(self, obj: object) -> object:
        ref = parse_ref(obj)
        if ref is not None:
            return self._resolve_ref(ref, raw=obj)

        if isinstance(obj, dict):
            if "$gaia_ref" in obj and set(obj.keys()) <= {"$gaia_ref", "default"}:
                ref2 = parse_ref(obj)
                if ref2 is None:
                    return obj
                return self._resolve_ref(ref2, raw=obj)
            return {k: self.resolve(v) for k, v in obj.items()}

        if isinstance(obj, list):
            return [self.resolve(v) for v in obj]

        return obj

    def _resolve_ref(self, ref: ValueRef, *, raw: object) -> object:
        try:
            return self._resolve_ref_strict(ref)
        except UnresolvedReferenceError as exc:
            if ref.default is not None:
                return ref.default
            if self._strict:
                uri = format_ref(ref, style="uri")
                raise UnresolvedReferenceError(f"Unresolved reference '{uri}': {exc}") from exc
            return raw

    def _resolve_ref_strict(self, ref: ValueRef) -> object:
        if ref.kind == "task_output":
            if not ref.task_id:
                raise UnresolvedReferenceError("task_output ref missing task_id")
            if ref.task_id not in self._store.task_outputs:
                raise UnresolvedReferenceError(f"Missing output for task '{ref.task_id}'")
            return self._apply_pointer(self._store.task_outputs[ref.task_id], ref.pointer, ref)

        if ref.kind == "task_input":
            if not ref.task_id:
                raise UnresolvedReferenceError("task_input ref missing task_id")
            if ref.task_id not in self._store.task_inputs:
                raise UnresolvedReferenceError(f"Missing input for task '{ref.task_id}'")
            return self._apply_pointer(self._store.task_inputs[ref.task_id], ref.pointer, ref)

        if ref.kind == "env":
            value = os.environ.get(ref.pointer)
            if value is None:
                raise UnresolvedReferenceError(f"Missing environment variable '{ref.pointer}'")
            return value

        raise UnresolvedReferenceError(f"Unsupported ref kind '{ref.kind}'")

    @staticmethod
    def _apply_pointer(obj: object, pointer: str, ref: ValueRef) -> object:
        if not pointer:
            return obj
        try:
            return get_by_pointer(obj, pointer)
        except (KeyError, IndexError, TypeError) as exc:
            uri = format_ref(ref, style="uri")
            raise UnresolvedReferenceError(f"Invalid pointer '{pointer}' for ref '{uri}'") from exc
