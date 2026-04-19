from __future__ import annotations


class InvalidMessageError(ValueError):
    pass


class SchemaVersionError(ValueError):
    pass


class UnresolvedReferenceError(LookupError):
    pass

