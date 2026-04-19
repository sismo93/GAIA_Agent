from __future__ import annotations

"""Reference resolution wrapper for canonical plans.

All reference semantics are defined by gaiav3.msg (canonical $gaia_ref objects
and gaia:// URIs). This wrapper keeps the execution package API compact.
"""

from ..msg import MessageStore, Resolver


class ReferenceResolver:
    def __init__(
        self,
        store: MessageStore,
        *,
        context: dict[str, object] | None = None,
        strict: bool = True,
    ) -> None:
        self._resolver = Resolver(store, context=context, strict=strict)

    def resolve(self, data: object) -> object:
        return self._resolver.resolve(data)

