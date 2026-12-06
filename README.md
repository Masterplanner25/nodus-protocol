# nodus-protocol

**Typed control-plane message contracts for Nodus AI systems.**

Defines the wire format for request/response/event envelopes exchanged
between Nodus components (gateway, agents, channels). JSON codec with a
`_type` discriminator for safe deserialization. No required external
dependencies — pure stdlib.

> **Status:** v0.2.1 — published on [PyPI](https://pypi.org/project/nodus-protocol/).

---

## Install

```bash
pip install nodus-protocol
```

---

## What it provides

| Component | Purpose |
|---|---|
| `RequestEnvelope` | Inbound request: `id`, `method`, `params`, plus idempotency/trace/version fields |
| `ResponseEnvelope` | Response: `id`, `ok`, `result` or `error` / `error_code` |
| `EventEnvelope` | Server-pushed event: `event_type`, `payload`, `timestamp` (UTC `datetime`) |
| `encode(envelope)` | Serialize to JSON string with `_type` discriminator |
| `decode(raw)` | Deserialize JSON string to typed envelope |
| `PROTOCOL_VERSION` | Current version string (`"1.0"`) |
| `is_compatible(v)` | True if this implementation accepts wire version `v` (only `"1.0"` today) |

---

## Quick start

```python
from nodus_protocol import RequestEnvelope, ResponseEnvelope, encode, decode

req = RequestEnvelope(id="req-001", method="agent.run", params={"objective": "hello"})
wire = encode(req)
print(wire)

decoded = decode(wire)
assert isinstance(decoded, RequestEnvelope)
assert decoded.method == "agent.run"

resp = ResponseEnvelope(id="req-001", ok=True, result={"run_id": "run-abc"})
print(encode(resp))
```

Output:

```
{"_type": "request", "id": "req-001", "method": "agent.run", "params": {"objective": "hello"}, "idempotency_key": "req-001", "trace_id": null, "protocol_version": "1.0"}
{"_type": "response", "id": "req-001", "ok": true, "result": {"run_id": "run-abc"}, "error": null, "error_code": null, "trace_id": null, "duration_ms": null}
```

---

## Envelopes

All three are plain (mutable) dataclasses.

**RequestEnvelope** — `id` (str), `method` (str), `params` (dict, **required**),
`idempotency_key` (str | None; defaults to `id`), `trace_id` (str | None),
`protocol_version` (str, default `"1.0"`)

**ResponseEnvelope** — `id` (str), `ok` (bool), `result` (dict | None),
`error` (str | None), `error_code` (str | None), `trace_id` (str | None),
`duration_ms` (int | None)

**EventEnvelope** — `event_type` (str), `payload` (dict, **required**),
`source` (str | None), `correlation_id` (str | None), `trace_id` (str | None),
`timestamp` (`datetime`, defaults to now in UTC; encoded as an ISO 8601
string and parsed back to a `datetime` by `decode`)

---

## Codec

```python
from nodus_protocol import EventEnvelope, encode, decode

event = EventEnvelope(event_type="agent.block", payload={"n": 1}, source="agent-1")
wire = encode(event)          # JSON str with "_type" discriminator
envelope = decode(wire)       # RequestEnvelope | ResponseEnvelope | EventEnvelope
print(type(envelope).__name__, envelope.payload, type(envelope.timestamp).__name__)

try:
    decode('{"_type": "nope"}')
except ValueError as exc:
    print("ValueError:", exc)
```

Output:

```
EventEnvelope {'n': 1} datetime
ValueError: Unknown envelope _type: 'nope'. Expected one of ['event', 'request', 'response']
```

`decode` routes on `_type` and ignores fields the target class does not
have. It raises `ValueError` on malformed JSON, an unknown or missing
`_type`, JSON that is not an object (`"[1]"`, `"5"`), a message missing a
required field (the error names it), an unparseable event `timestamp`, or a
request whose `protocol_version` is not accepted (see Versioning). Through 0.2.0,
non-object JSON and missing fields raised `TypeError` or `AttributeError` instead
(nodus-protocol#3). `decode` does not check field types: `"params": [1]` decodes.

---

## Versioning

```python
from nodus_protocol import PROTOCOL_VERSION, is_compatible

print(PROTOCOL_VERSION)       # "1.0"
print(is_compatible("1.0"))   # True
print(is_compatible("1.1"))   # False
print(is_compatible("2.0"))   # False
```

Output:

```
1.0
True
False
False
```

`is_compatible` checks membership in an explicit set of accepted wire
versions, which is `{"1.0"}`; it does not compare major versions.
`PROTOCOL_VERSION` is the wire version and is independent of the package
version.

`decode` enforces it: a request whose `protocol_version` is not accepted raises
`ValueError: Unsupported protocol_version '1.1'; this implementation accepts
['1.0']`, and a request with no `protocol_version` is read as `PROTOCOL_VERSION`.
Responses and events carry no version. In 0.1.0 nothing called `is_compatible`,
and `decode` accepted any version.

---

## Wire format

For code that does not use this package. A message is one JSON object, sent as
UTF-8 text. `_type` says which envelope it is: `"request"`, `"response"` or
`"event"`. The other keys are the envelope's fields, listed under
[Envelopes](#envelopes). `encode` writes every field, including those that are
`null`.

```json
{"_type": "request", "id": "req-001", "method": "agent.run", "params": {"objective": "hello"}, "idempotency_key": "req-001", "trace_id": null, "protocol_version": "1.0"}
{"_type": "response", "id": "req-001", "ok": false, "result": null, "error": "no such method", "error_code": "method_not_found", "trace_id": null, "duration_ms": null}
{"_type": "event", "event_type": "agent.block", "payload": {"n": 1}, "source": "agent-1", "correlation_id": "req-001", "trace_id": null, "timestamp": "2026-12-05T12:00:00+00:00"}
```

What a receiver using `decode` does with a message:

- **Required keys.** A request needs `id`, `method` and `params`. A response needs
  `id` and `ok`. An event needs `event_type` and `payload`. Any other field can be
  left out, and gets its default.
- **Unknown keys** are dropped. Every release so far, 0.1.0 included, does this.
- **`protocol_version`** applies only to requests. A version outside the accepted
  set (`"1.0"`) is refused, and a request that leaves it out is read as `"1.0"`.
- **`idempotency_key`**, when missing or `null`, is set to `id`.
- **`timestamp`** is an ISO 8601 string, in the form Python's `datetime.isoformat()`
  writes. `encode` always writes one: the time the event was created, in UTC
  (`+00:00`). An event received without a `timestamp` is given the receiver's
  current time.
- **Field types are not checked.** A sender that puts a list in `params` gets a
  list back.

## Compatibility

Senders and receivers upgrade at different times, so judge a change by what an
older peer does with it:

| Change | Effect on peers that have not upgraded | Kind |
|---|---|---|
| New **optional** field, with a default | Older receivers drop it | Compatible: minor release |
| New **required** field | Older senders leave it out, so newer receivers reject their messages | Breaking: new wire version |
| Field removed or renamed, or its type changed | Older peers send or expect the old one | Breaking: new wire version |
| New `_type` value | Older receivers reject it with `ValueError` | Breaking for older receivers |
| New version added to `_COMPATIBLE_VERSIONS` | Older receivers still refuse the new version | Deliberate; it is how a wire version rolls out |

A breaking change also needs a new `PROTOCOL_VERSION`, a CHANGELOG entry that
says what older peers will do, and a check against
[nodus-gateway](https://github.com/Masterplanner25/nodus-gateway), which parses
every inbound message with `decode`.

The package version (SemVer, in `pyproject.toml`) and the wire version
(`PROTOCOL_VERSION`) change independently. A package release that changes
neither the envelopes nor the accepted versions leaves the wire format alone.

---

## Design

- **No required dependencies.** Pure stdlib (`json`, `dataclasses`, `datetime`).
- **`_type` discriminator.** Every encoded envelope includes `_type` so
  `decode` can reconstruct the correct class without out-of-band schema info.

---

## Development

```bash
pip install -e ".[dev]"
pytest tests/ -q
```

---

## License

MIT — see [LICENSE](LICENSE).
