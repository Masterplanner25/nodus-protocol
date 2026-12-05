# nodus-protocol — Claude instructions

## What this is, and where it sits

Typed control-plane message contracts: `RequestEnvelope`, `ResponseEnvelope`,
`EventEnvelope` (dataclasses in `nodus_protocol/messages.py`), a JSON codec that adds and
routes on a `_type` discriminator (`encode` / `decode` in `codec.py`), and
`PROTOCOL_VERSION` / `is_compatible` (`versions.py`). Pure stdlib, no required
dependencies. Published to **PyPI** as `nodus-protocol` (0.1.0 is the only release).

It is a standalone package in the Nodus ecosystem (Tier 1, zero-dependency, in the
language repo's `docs/ecosystem/README.md`):

- It does **not** depend on `nodus-lang`, and it is **not** a registered dependent: the
  language repo's release gate (`C:\dev\Coding Language\tools\nodus_lang_dependents.json`)
  does not run this suite.
- **Who uses it, so a wire-format change reaches them:**
  - `nodus-gateway` imports `decode` inside `GatewayServer._handle_message` to parse every
    inbound message, **without declaring the dependency** in its `pyproject.toml`.
  - `nodus-sdk` lists `nodus-protocol>=0.1.0` as a required dependency (it does not
    import it today).
  - `C:\dev\claw` (repo `infinityclaw`) lists it as a dependency.

## Running and testing

```powershell
cd C:\dev\nodus-protocol
& "C:/dev/Coding Language/.venv/Scripts/python.exe" -m pytest -q
```

The language repo's `.venv` has this package installed editable from this checkout.
**There is no CI in this repo** (no `.github/workflows/`): a local run is the only check
before merge.

Ruff is not configured here and `ruff check .` is not clean (unused imports in `codec.py`
and the tests). It is not a gate in this repo; do not read its output as a regression
you caused.

## Rules

- **The code is the API; the README and the 0.1.0 CHANGELOG entry are not.** Checked
  2026-12-05: the README says `is_compatible` checks the major version only, so
  `is_compatible("1.1")` is `True`. The code checks membership in `_COMPATIBLE_VERSIONS`
  (`{"1.0"}`), so it returns `False`. The CHANGELOG also documents
  `EventEnvelope.timestamp` as a float epoch and `params` as optional; the code has a
  UTC `datetime` and a required `params`. `CONTRIBUTING.md` repeats the major-version
  claim. Read `messages.py` and `versions.py` before relying on either.
- **`encode` always writes `_type`, and `decode` routes on it**, raising `ValueError` on an
  unknown `_type` or malformed JSON (stated in `CONTRIBUTING.md`, and what nodus-gateway
  relies on: its server turns any `decode` failure into a `"Parse error"` response).
- A field added to an envelope, or a change to `_type` values, is a wire change for
  nodus-gateway. Check `C:\dev\nodus-gateway\nodus_gateway\server.py` before making one.
- `llms.txt` still says "v0.1.0 — prepared, not yet published". It is published.

## Version

One place: `pyproject.toml` (`version =`). There is no `__version__` and no test that pins
it. `PROTOCOL_VERSION` in `versions.py` is the **wire** version, independent of the
package version; it also appears in `RequestEnvelope.protocol_version`'s default.

## Release

1. `CHANGELOG.md` `[Unreleased]` → `[X.Y.Z] - date`; bump `pyproject.toml`.
2. Run the suite. PR to `main` and merge it (`main` requires a PR).
3. Clear `dist/` (it holds the 0.1.0 build), then from a clean tree:
   `python -m build` → `python -m twine check dist/*`.
4. `python -m twine upload dist/nodus_protocol-X.Y.Z*` (account-scoped token in
   `~/.pypirc`). **Never write a token into any file in any repo.**
5. Tag `vX.Y.Z` and create the GitHub release **only after** the upload succeeds. No tag
   or GitHub release exists for 0.1.0, although the CHANGELOG links to one.
6. `pip install nodus-protocol==X.Y.Z` in a fresh venv to confirm. PyPI's JSON API and
   simple index lag for minutes after an upload; that is not a failed upload.

## Repo mechanics

- **Default branch is `main`**, and merging requires a PR. Branch, PR, the user merges.
- Commit with the `Co-Authored-By: Claude <model you are running> <noreply@anthropic.com>`
  trailer.
- A commit or PR body with `fix`/`close`/`resolve` before `#N` closes issue N on merge,
  even after "not". Only use them for issues the change resolves.
- `CHANGELOG.md` entries go in `[Unreleased]` in the same PR as the change.
- `Session Handoff Summary.md` at the root is gitignored: local notes on where work
  stopped, never committed.
- Write files containing backslashes with the editor tools, not shell heredocs.
