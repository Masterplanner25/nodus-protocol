# Contributing to nodus-protocol

## Setup

```bash
git clone https://github.com/Masterplanner25/nodus-protocol.git
cd nodus-protocol
pip install -e ".[dev]"
```

## Running tests

```bash
pytest tests/ -q
```

## Code style

- Python 3.11+
- No required external dependencies (stdlib only)
- `encode` must always add `_type`; `decode` must route on `_type`
- `is_compatible` checks membership in `_COMPATIBLE_VERSIONS` (`{"1.0"}`), not the
  major version; accepting a new wire version means adding it there
- `decode` refuses a request whose `protocol_version` `is_compatible` rejects; keep
  that check in `decode`, the one place every receiver passes through

## Submitting changes

1. Fork the repo and create a branch from `main`
2. Add tests for any new behaviour
3. Ensure `pytest tests/ -q` passes
4. Open a pull request with a description of what changes and why
