"""lifekit.store -- text cleanup and legacy chapter splitting.

Ingest a book with `lifekit ingest <file>`; this package keeps the helpers the
structure stage still uses.
"""
from __future__ import annotations

from lifekit.store.clean_text import clean_and_sanitize, sanitize

__all__ = ["clean_and_sanitize", "sanitize"]
