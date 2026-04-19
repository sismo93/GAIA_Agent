from __future__ import annotations

import re


_INDEX_RE = re.compile(r"0|[1-9][0-9]*")


def parse_json_pointer(pointer: str) -> list[str | int]:
    ptr = pointer
    if ptr.startswith("#"):
        ptr = ptr[1:]
    if ptr == "":
        return []
    if not ptr.startswith("/"):
        raise ValueError("JSON Pointer must be empty or start with '/'.")

    tokens: list[str | int] = []
    for raw in ptr.lstrip("/").split("/"):
        token = raw.replace("~1", "/").replace("~0", "~")
        if _INDEX_RE.fullmatch(token):
            tokens.append(int(token))
        else:
            tokens.append(token)
    return tokens


def get_by_pointer(obj: object, pointer: str) -> object:
    current: object = obj
    for token in parse_json_pointer(pointer):
        if isinstance(current, dict):
            key = token if isinstance(token, str) else str(token)
            if key not in current:
                raise KeyError(key)
            current = current[key]
            continue

        if isinstance(current, (list, tuple)):
            if not isinstance(token, int):
                raise TypeError("List pointer token must be an integer.")
            current = current[token]
            continue

        raise TypeError(f"Cannot apply JSON Pointer token to object of type {type(current).__name__}.")

    return current

