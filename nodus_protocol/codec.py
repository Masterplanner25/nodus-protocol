"""JSON encode/decode for protocol envelopes."""
from __future__ import annotations

import json
from datetime import datetime
from typing import Any, Union

from .messages import EventEnvelope, RequestEnvelope, ResponseEnvelope
from .versions import _COMPATIBLE_VERSIONS, is_compatible

_ENVELOPE_TYPES = {
    "request": RequestEnvelope,
    "response": ResponseEnvelope,
    "event": EventEnvelope,
}


def _default_serialiser(obj: Any) -> Any:
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serialisable")


def encode(
    envelope: Union[RequestEnvelope, ResponseEnvelope, EventEnvelope]
) -> str:
    """Serialise an envelope to a compact JSON string.

    The JSON object includes a ``"_type"`` discriminator so :func:`decode`
    can reconstruct the correct class.
    """
    if isinstance(envelope, RequestEnvelope):
        type_key = "request"
    elif isinstance(envelope, ResponseEnvelope):
        type_key = "response"
    elif isinstance(envelope, EventEnvelope):
        type_key = "event"
    else:
        raise TypeError(f"Cannot encode {type(envelope).__name__}")

    data = {"_type": type_key, **_to_dict(envelope)}
    return json.dumps(data, default=_default_serialiser)


def decode(
    raw: str,
) -> Union[RequestEnvelope, ResponseEnvelope, EventEnvelope]:
    """Deserialise a JSON string into the appropriate envelope type.

    Raises:
        ValueError: If the JSON is malformed or is not an object, the ``_type``
            field is missing/unknown, a required envelope field is missing, or a
            request's ``protocol_version`` is not one :func:`is_compatible` accepts. A request with no ``protocol_version`` is read as the
            default, :data:`PROTOCOL_VERSION`.
    """
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Cannot decode protocol message: {exc}") from exc

    if not isinstance(data, dict):
        raise ValueError(
            f"Cannot decode protocol message: expected a JSON object, got {type(data).__name__}"
        )

    type_key = data.pop("_type", None)
    if not isinstance(type_key, str) or type_key not in _ENVELOPE_TYPES:
        raise ValueError(
            f"Unknown envelope _type: {type_key!r}. Expected one of {sorted(_ENVELOPE_TYPES)}"
        )

    cls = _ENVELOPE_TYPES[type_key]
    # Parse datetime fields
    if type_key == "event" and "timestamp" in data and isinstance(data["timestamp"], str):
        from datetime import timezone  # noqa: PLC0415
        data["timestamp"] = datetime.fromisoformat(data["timestamp"])

    # A request names the wire version it was written for. One accepted here is
    # one this implementation has been checked against; anything else is refused
    # before it is routed, so no receiver has to remember to ask.
    if type_key == "request" and "protocol_version" in data:
        version = data["protocol_version"]
        if not isinstance(version, str) or not is_compatible(version):
            raise ValueError(
                f"Unsupported protocol_version {version!r}; this implementation "
                f"accepts {sorted(_COMPATIBLE_VERSIONS)}"
            )

    import inspect  # noqa: PLC0415
    params = {
        name: p for name, p in inspect.signature(cls.__init__).parameters.items() if name != "self"
    }
    filtered = {k: v for k, v in data.items() if k in params}
    missing = [
        name for name, p in params.items()
        if p.default is inspect.Parameter.empty and name not in filtered
    ]
    if missing:
        raise ValueError(
            f"Cannot decode {type_key} envelope: missing required field(s) "
            + ", ".join(repr(m) for m in missing)
        )
    return cls(**filtered)


def _to_dict(obj: Any) -> dict[str, Any]:
    """Shallow convert a dataclass to a dict."""
    from dataclasses import asdict  # noqa: PLC0415
    return asdict(obj)
