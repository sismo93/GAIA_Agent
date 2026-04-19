from __future__ import annotations

import datetime as _dt
import uuid
from dataclasses import dataclass
from typing import cast

from .errors import InvalidMessageError, SchemaVersionError
from .types import JSONObject
from .version import PROTOCOL, SCHEMA_VERSION, SPEC_VERSION


def _utc_now_iso() -> str:
    return _dt.datetime.now(tz=_dt.timezone.utc).isoformat().replace("+00:00", "Z")


@dataclass(frozen=True, slots=True)
class Message:
    protocol: str
    schema_version: str
    specversion: str
    id: str
    type: str
    source: str
    time: str
    subject: str
    data: JSONObject
    trace_id: str | None = None
    correlation_id: str | None = None
    tags: JSONObject | None = None

    @classmethod
    def create(
        cls,
        *,
        type: str,
        source: str,
        subject: str,
        data: JSONObject,
        trace_id: str | None = None,
        correlation_id: str | None = None,
        tags: JSONObject | None = None,
        message_id: str | None = None,
        time: str | None = None,
    ) -> "Message":
        return cls(
            protocol=PROTOCOL,
            schema_version=SCHEMA_VERSION,
            specversion=SPEC_VERSION,
            id=message_id or str(uuid.uuid4()),
            type=type,
            source=source,
            time=time or _utc_now_iso(),
            subject=subject,
            data=data,
            trace_id=trace_id,
            correlation_id=correlation_id,
            tags=tags,
        )

    def to_dict(self) -> dict[str, object]:
        out: dict[str, object] = {
            "protocol": self.protocol,
            "schema_version": self.schema_version,
            "specversion": self.specversion,
            "id": self.id,
            "type": self.type,
            "source": self.source,
            "time": self.time,
            "subject": self.subject,
            "data": self.data,
        }
        if self.trace_id is not None:
            out["trace_id"] = self.trace_id
        if self.correlation_id is not None:
            out["correlation_id"] = self.correlation_id
        if self.tags is not None:
            out["tags"] = self.tags
        return out

    @classmethod
    def from_dict(cls, obj: dict[str, object]) -> "Message":
        required = {"protocol", "schema_version", "specversion", "id", "type", "source", "time", "subject", "data"}
        missing = required - set(obj)
        if missing:
            raise InvalidMessageError(f"Missing message fields: {sorted(missing)}")

        protocol = obj["protocol"]
        if protocol != PROTOCOL:
            raise InvalidMessageError(f"Unsupported protocol: {protocol!r}")

        schema_version = obj["schema_version"]
        if schema_version != SCHEMA_VERSION:
            raise SchemaVersionError(f"Unsupported schema_version: {schema_version!r}")

        data = obj["data"]
        if not isinstance(data, dict):
            raise InvalidMessageError("Message 'data' must be a JSON object (dict).")

        tags = obj.get("tags")
        if tags is not None and not isinstance(tags, dict):
            raise InvalidMessageError("Message 'tags' must be a JSON object (dict) when provided.")

        return cls(
            protocol=PROTOCOL,
            schema_version=SCHEMA_VERSION,
            specversion=str(obj["specversion"]),
            id=str(obj["id"]),
            type=str(obj["type"]),
            source=str(obj["source"]),
            time=str(obj["time"]),
            subject=str(obj["subject"]),
            data=cast(JSONObject, data),
            trace_id=(str(obj["trace_id"]) if "trace_id" in obj and obj["trace_id"] is not None else None),
            correlation_id=(
                str(obj["correlation_id"])
                if "correlation_id" in obj and obj["correlation_id"] is not None
                else None
            ),
            tags=(cast(JSONObject, tags) if tags is not None else None),
        )
