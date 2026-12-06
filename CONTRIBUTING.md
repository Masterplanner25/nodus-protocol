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
- `decode` reports every bad message as `ValueError`, never as another exception
  type
- `is_compatible` checks membership in `_COMPATIBLE_VERSIONS` (`{"1.0"}`), not the
  major version; accepting a new wire version means adding it there
- `decode` refuses a request whose `protocol_version` `is_compatible` rejects; keep
  that check in `decode`, the one place every receiver passes through

## Wire changes

Adding, removing or renaming an envelope field, or changing a `_type` value, changes
what other components receive. Before making one, read
[Compatibility](README.md#compatibility) in the README. Then check
[nodus-gateway](https://github.com/Masterplanner25/nodus-gateway), which decodes
every inbound message with this package. In the PR, say what an older sender or
receiver will do with the new messages.

## Submitting changes

`main` is protected. Every change goes through a pull request, including the
maintainer's.

1. Fork the repo, or create a branch from `main`.
2. Add tests for any new behaviour.
3. Add an entry under `## [Unreleased]` in `CHANGELOG.md`, in the same PR.
4. Open a pull request saying what changes and why.
5. CI (`.github/workflows/ci.yml`) runs the `test` job. It runs pytest, builds the
   wheel and sdist, checks them with `twine check`, and imports the installed wheel.
   The PR can merge only when `test` passes and the branch is up to date with
   `main`. Use "Update branch" on the PR if it falls behind.
