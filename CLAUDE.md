# nodus-protocol — Claude instructions

## What this is, and where it sits

Typed control-plane message contracts: `RequestEnvelope`, `ResponseEnvelope`,
`EventEnvelope` (dataclasses in `nodus_protocol/messages.py`), a JSON codec that adds and
routes on a `_type` discriminator (`encode` / `decode` in `codec.py`), and
`PROTOCOL_VERSION` / `is_compatible` (`versions.py`). Pure stdlib, no required
dependencies. Published to **PyPI** as `nodus-protocol` (0.1.0; 0.2.0 on 2026-12-05, which made
`decode` enforce `is_compatible`; 0.2.1 the same day, which made every `decode` failure
a `ValueError` and shipped `py.typed`).

It is a standalone package in the Nodus ecosystem (Tier 1, zero-dependency, in the
language repo's `docs/ecosystem/README.md`):

- It does **not** depend on `nodus-lang`, and it is **not** a registered dependent: the
  language repo's release gate (`C:\dev\Coding Language\tools\nodus_lang_dependents.json`)
  does not run this suite.
- **Who uses it, so a wire-format change reaches them:**
  - `nodus-gateway` parses every inbound message with `decode`. Since gateway 0.1.2
    (2026-12-05) it declares `nodus-protocol>=0.1.0` and imports it at module level;
    through 0.1.1 it was undeclared.
  - `nodus-sdk` listed `nodus-protocol>=0.1.0` as a required dependency through 0.3.0
    without importing it; its `main` dropped the dependency after 0.3.0 (nodus-sdk #15).
  - `C:\dev\claw` (repo `infinityclaw`) lists it as a dependency.

## Running and testing

```powershell
cd C:\dev\nodus-protocol
& "C:/dev/Coding Language/.venv/Scripts/python.exe" -m pytest -q
```

The language repo's `.venv` has this package installed editable from this checkout.
**CI** (`.github/workflows/ci.yml`, since 2026-12-05) runs one job, `test`, on every push
and PR. It runs pytest on Python 3.11 (the floor), 3.12 and 3.13, the versions the
classifiers in `pyproject.toml` list, so a new classifier needs a matching version in
the job. Then, on 3.11, it builds the wheel and sdist, runs `twine check`, and imports
the installed wheel from outside the checkout. That import also checks that the wheel
ships `py.typed`. `test` is the required status check on `main`, and the branch must be up to
date with `main`. The protection applies to admins too. Renaming the job means changing
the protection rule in the same change.

Ruff is not configured here and `ruff check .` is not clean (unused imports in `codec.py`
and the tests). It is not a gate in this repo; do not read its output as a regression
you caused.

## Rules

- **The code is the API.** Until 2026-12-05 the README, `CONTRIBUTING.md` and the 0.1.0
  CHANGELOG entry said `is_compatible` checks the major version only, so
  `is_compatible("1.1")` would be `True`. The code checks membership in
  `_COMPATIBLE_VERSIONS` (`{"1.0"}`), so it returns `False`; the docs now say so. The
  CHANGELOG also documented `EventEnvelope.timestamp` as a float epoch and `params` as
  optional; the code has a UTC `datetime` and a required `params`, now documented.
  Read `messages.py` and `versions.py` before writing an example, and run any README
  block you change.
- **`encode` always writes `_type`, and `decode` routes on it**, raising `ValueError` on an
  unknown `_type`, malformed or non-object JSON, a missing required field (since #3), or a request `protocol_version` that `is_compatible`
  rejects (enforced in `decode` since 0.2.0; nothing called
  `is_compatible` before) (stated in `CONTRIBUTING.md`, and what nodus-gateway
  relies on: its server turns any `decode` failure into a `"Parse error"` response).
- A field added to an envelope, or a change to `_type` values, is a wire change for
  nodus-gateway. Check `C:\dev\nodus-gateway\nodus_gateway\server.py` before making one.

## Version

One place: `pyproject.toml` (`version =`). There is no `__version__` and no test that pins
it. `PROTOCOL_VERSION` in `versions.py` is the **wire** version, independent of the
package version; it also appears in `RequestEnvelope.protocol_version`'s default.

## Release

1. `CHANGELOG.md` `[Unreleased]` → `[X.Y.Z] - date`; bump `pyproject.toml`.
2. Run the suite. PR to `main` and merge it (`main` requires a PR).
3. Build from a clean `git worktree` of the merged `main` into a scratch directory
   (`dist/` is gitignored and holds the 0.1.0 build; leave it alone):
   `python -m build` → `python -m twine check dist/*`.
4. `python -m twine upload dist/nodus_protocol-X.Y.Z*` (account-scoped token in
   `~/.pypirc`). **Never write a token into any file in any repo.**
5. Tag `vX.Y.Z` and create the GitHub release **only after** the upload succeeds. 0.1.0 has
   no tag or GitHub release (its CHANGELOG link points at PyPI); 0.2.0 does.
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
