from nodus_protocol import EventEnvelope, RequestEnvelope, ResponseEnvelope, encode, decode, is_compatible, PROTOCOL_VERSION


# ── RequestEnvelope ───────────────────────────────────────────────────────────

def test_request_defaults():
    req = RequestEnvelope(id="r1", method="agent.run", params={})
    assert req.idempotency_key == "r1"   # defaults to id
    assert req.protocol_version == "1.0"
    assert req.trace_id is None


def test_request_explicit_idempotency_key():
    req = RequestEnvelope(id="r1", method="m", params={}, idempotency_key="idem-1")
    assert req.idempotency_key == "idem-1"


# ── ResponseEnvelope ──────────────────────────────────────────────────────────

def test_response_success():
    resp = ResponseEnvelope(id="r1", ok=True, result={"nodes": []})
    assert resp.ok is True
    assert resp.result == {"nodes": []}
    assert resp.error is None


def test_response_error():
    resp = ResponseEnvelope(id="r1", ok=False, error="not found", error_code="NOT_FOUND")
    assert resp.ok is False
    assert resp.error_code == "NOT_FOUND"


# ── EventEnvelope ─────────────────────────────────────────────────────────────

def test_event_defaults():
    evt = EventEnvelope(event_type="agent.block", payload={"text": "hello"})
    assert evt.event_type == "agent.block"
    assert evt.payload["text"] == "hello"
    assert evt.timestamp is not None


# ── encode / decode round-trips ───────────────────────────────────────────────

def test_request_round_trip():
    req = RequestEnvelope(id="r1", method="session.get",
                          params={"session_id": "abc"}, trace_id="t1")
    restored = decode(encode(req))
    assert isinstance(restored, RequestEnvelope)
    assert restored.id == "r1"
    assert restored.params["session_id"] == "abc"
    assert restored.trace_id == "t1"


def test_response_round_trip():
    resp = ResponseEnvelope(id="r1", ok=True, result={"count": 5}, duration_ms=12)
    restored = decode(encode(resp))
    assert isinstance(restored, ResponseEnvelope)
    assert restored.ok is True
    assert restored.result["count"] == 5
    assert restored.duration_ms == 12


def test_event_round_trip():
    from datetime import datetime, timezone
    evt = EventEnvelope(event_type="flow.completed", payload={"run_id": "x"},
                        source="scheduler", correlation_id="c1")
    raw = encode(evt)
    restored = decode(raw)
    assert isinstance(restored, EventEnvelope)
    assert restored.event_type == "flow.completed"
    assert restored.source == "scheduler"
    assert restored.correlation_id == "c1"
    assert isinstance(restored.timestamp, datetime)


def test_decode_unknown_type_raises():
    import json
    raw = json.dumps({"_type": "unknown", "id": "x"})
    import pytest
    with pytest.raises(ValueError, match="Unknown envelope"):
        decode(raw)


def test_decode_malformed_json_raises():
    import pytest
    with pytest.raises(ValueError):
        decode("not json at all")


# ── Versioning ────────────────────────────────────────────────────────────────

def test_protocol_version_exists():
    assert PROTOCOL_VERSION == "1.0"


def test_is_compatible_current():
    assert is_compatible("1.0") is True


def test_is_compatible_unknown():
    assert is_compatible("99.0") is False
