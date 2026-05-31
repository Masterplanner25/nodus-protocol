"""nodus-protocol — typed control-plane message contracts.

Envelopes:
    RequestEnvelope  — inbound request (id, method, params)
    ResponseEnvelope — response (id, ok, result/error)
    EventEnvelope    — server-pushed event (event_type, payload, timestamp)

Codec:
    encode(envelope) → str    — JSON serialisation with _type discriminator
    decode(raw)      → envelope — JSON deserialisation

Versioning:
    PROTOCOL_VERSION  — current version string ("1.0")
    is_compatible(v)  — True if *v* is interoperable with this implementation
"""
from .codec import decode, encode
from .messages import EventEnvelope, RequestEnvelope, ResponseEnvelope
from .versions import PROTOCOL_VERSION, is_compatible

__all__ = [
    "RequestEnvelope",
    "ResponseEnvelope",
    "EventEnvelope",
    "encode",
    "decode",
    "PROTOCOL_VERSION",
    "is_compatible",
]
