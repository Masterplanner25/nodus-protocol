"""Protocol version constants and compatibility checks."""
from __future__ import annotations

PROTOCOL_VERSION = "1.0"

# Versions this implementation can interoperate with
_COMPATIBLE_VERSIONS: frozenset[str] = frozenset({"1.0"})


def is_compatible(version: str) -> bool:
    """Return True if *version* is compatible with this implementation."""
    return version in _COMPATIBLE_VERSIONS
