"""Typed control-plane message envelopes."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional

from .versions import PROTOCOL_VERSION


@dataclass
class RequestEnvelope:
    """An inbound control-plane request.

    Attributes
    ----------
    id:               Unique request ID (used to correlate responses).
    method:           Method name (e.g. ``"agent.run"``, ``"session.get"``).
    params:           Method-specific parameters.
    idempotency_key:  Optional deduplication key; defaults to *id*.
    trace_id:         Distributed trace ID for observability.
    protocol_version: Sender's protocol version string.
    """

    id: str
    method: str
    params: dict[str, Any]
    idempotency_key: Optional[str] = None
    trace_id: Optional[str] = None
    protocol_version: str = PROTOCOL_VERSION

    def __post_init__(self) -> None:
        if self.idempotency_key is None:
            self.idempotency_key = self.id


@dataclass
class ResponseEnvelope:
    """The outcome of a control-plane request.

    Attributes
    ----------
    id:          Matches the ``RequestEnvelope.id`` this responds to.
    ok:          True on success, False on error.
    result:      Success payload (when ok=True).
    error:       Human-readable error message (when ok=False).
    error_code:  Machine-readable error code (when ok=False).
    trace_id:    Propagated trace ID.
    duration_ms: Server-side processing time in milliseconds.
    """

    id: str
    ok: bool
    result: Optional[dict[str, Any]] = None
    error: Optional[str] = None
    error_code: Optional[str] = None
    trace_id: Optional[str] = None
    duration_ms: Optional[int] = None


@dataclass
class EventEnvelope:
    """A server-pushed event, not a response to a specific request.

    Attributes
    ----------
    event_type:     Dot-separated type string (e.g. ``"agent.block"``, ``"session.ended"``).
    payload:        Event-specific data.
    source:         Component that emitted the event.
    correlation_id: Links related events in an execution chain.
    trace_id:       Distributed trace ID.
    timestamp:      UTC timestamp when the event was emitted.
    """

    event_type: str
    payload: dict[str, Any]
    source: Optional[str] = None
    correlation_id: Optional[str] = None
    trace_id: Optional[str] = None
    timestamp: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
