# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versioning: [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

---

## [0.1.0] — 2026-05-31

Initial release — prepared, not yet published.

### Added

- **`RequestEnvelope`** — inbound request. Fields: `id`, `method`, `params` (dict | None).
- **`ResponseEnvelope`** — response. Fields: `id`, `ok`, `result` (any | None), `error` (str | None).
- **`EventEnvelope`** — server-pushed event. Fields: `event_type`, `payload` (dict | None), `timestamp` (float, UTC epoch, auto-set).
- **`encode(envelope)`** — JSON serialisation with `_type` discriminator field.
- **`decode(raw)`** — JSON deserialisation routing on `_type`. Raises `ValueError` on unknown type or malformed JSON.
- **`PROTOCOL_VERSION`** — `"1.0"`.
- **`is_compatible(version)`** — True if major version matches.
- **13 tests** in `tests/test_messages.py`.
- **No required dependencies** — pure stdlib.

[0.1.0]: https://github.com/Masterplanner25/nodus-protocol/releases/tag/v0.1.0
