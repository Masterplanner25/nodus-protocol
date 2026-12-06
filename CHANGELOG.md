# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versioning: [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

## [0.2.1] - 2026-12-05

### Added

- **`py.typed`.** The package already had type hints, but without this marker mypy
  and other type checkers ignored them in an installed copy.
- **PyPI metadata.** Adds classifiers (Python 3.11–3.13, `Typing :: Typed`), keywords,
  and Changelog and Issues links. `license` is now the SPDX expression `"MIT"`
  rather than the deprecated `{ text = ... }` table.
- **README: "Wire format" and "Compatibility".** They describe the JSON a
  non-Python peer sends and receives, and which envelope changes are safe for peers
  that have not upgraded.

### Fixed

- **`decode` raises `ValueError` for every malformed message, as documented**
  (#3). JSON that is not an object (`[1]`, `5`, `"x"`, `null`) used to raise
  `TypeError` or `AttributeError`. A non-string `_type` raised `TypeError`, and so
  did a message missing a required envelope field. Now each raises `ValueError`, and
  the missing-field error names the fields
  (`missing required field(s) 'method', 'params'`). The wire format is unchanged.
  nodus-gateway already caught `Exception` around `decode`, so it was not affected.

## [0.2.0] - 2026-12-05

### Changed

- **`decode` refuses a request whose `protocol_version` is not accepted.** It raises
  `ValueError("Unsupported protocol_version ...")` unless `is_compatible` accepts the
  version (`{"1.0"}`). `is_compatible` was never called in 0.1.0, so a request for any
  version was accepted. A request with no `protocol_version` is still read as
  `PROTOCOL_VERSION`, and responses and events are unaffected. nodus-gateway turns the
  error into its `"Parse error"` reply.
- `RequestEnvelope.protocol_version` defaults to `PROTOCOL_VERSION` rather than a
  second copy of the literal `"1.0"`.

---

## [0.1.0] — 2026-05-31

Initial release.

### Added

> Corrected 2026-12-05 against the published 0.1.0 wheel, whose sources are
> identical to `main` at the time of correction. The entry as first written
> gave `params` and `payload` as optional, `timestamp` as a float epoch, and
> `is_compatible` as a major-version check; none of those shipped.

- **`RequestEnvelope`** — inbound request. Fields: `id`, `method`, `params` (dict, required), `idempotency_key` (defaults to `id`), `trace_id`, `protocol_version` (default `"1.0"`).
- **`ResponseEnvelope`** — response. Fields: `id`, `ok`, `result` (dict | None), `error`, `error_code`, `trace_id`, `duration_ms`.
- **`EventEnvelope`** — server-pushed event. Fields: `event_type`, `payload` (dict, required), `source`, `correlation_id`, `trace_id`, `timestamp` (UTC `datetime`, auto-set; ISO 8601 on the wire).
- **`encode(envelope)`** — JSON serialisation with `_type` discriminator field.
- **`decode(raw)`** — JSON deserialisation routing on `_type`. Raises `ValueError` on unknown type or malformed JSON.
- **`PROTOCOL_VERSION`** — `"1.0"`.
- **`is_compatible(version)`** — True if `version` is in the accepted set, `{"1.0"}`.
- **13 tests** in `tests/test_messages.py`.
- **No required dependencies** — pure stdlib.

[0.2.1]: https://github.com/Masterplanner25/nodus-protocol/releases/tag/v0.2.1
[0.2.0]: https://github.com/Masterplanner25/nodus-protocol/releases/tag/v0.2.0
[0.1.0]: https://pypi.org/project/nodus-protocol/0.1.0/
