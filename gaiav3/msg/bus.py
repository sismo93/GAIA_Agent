from __future__ import annotations

import json
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from .envelope import Message


Handler = Callable[[Message], None]


@dataclass(frozen=True, slots=True)
class Subscription:
    _close: Callable[[], None]

    def close(self) -> None:
        self._close()


class MessageBus(ABC):
    @abstractmethod
    def publish(self, msg: Message) -> None: ...

    @abstractmethod
    def subscribe(self, handler: Handler, *, types: set[str] | None = None) -> Subscription: ...


class InMemoryBus(MessageBus):
    def __init__(self) -> None:
        self._next_id = 1
        self._subs: dict[int, tuple[Handler, set[str] | None]] = {}

    def publish(self, msg: Message) -> None:
        for handler, types in self._subs.values():
            if types is None or msg.type in types:
                handler(msg)

    def subscribe(self, handler: Handler, *, types: set[str] | None = None) -> Subscription:
        sub_id = self._next_id
        self._next_id += 1
        self._subs[sub_id] = (handler, types)

        def _close() -> None:
            self._subs.pop(sub_id, None)

        return Subscription(_close=_close)


class JsonlBus(MessageBus):
    def __init__(self, path: str | Path) -> None:
        self._path = Path(path)
        self._inner = InMemoryBus()

    def publish(self, msg: Message) -> None:
        line = json.dumps(msg.to_dict(), ensure_ascii=False, default=str)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with self._path.open("a", encoding="utf-8") as f:
            f.write(line + "\n")
        self._inner.publish(msg)

    def subscribe(self, handler: Handler, *, types: set[str] | None = None) -> Subscription:
        return self._inner.subscribe(handler, types=types)


class NullBus(MessageBus):
    def publish(self, msg: Message) -> None:
        return None

    def subscribe(self, handler: Handler, *, types: set[str] | None = None) -> Subscription:
        return Subscription(_close=lambda: None)
