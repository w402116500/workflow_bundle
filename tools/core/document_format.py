"""Compatibility shim for the migrated document-format facade module.

Re-exports all non-dunder names, including underscore-prefixed helpers, to
preserve older imports.
"""

from core.docformat import facade as _impl

globals().update({name: getattr(_impl, name) for name in dir(_impl) if not name.startswith("__")})

__all__ = [name for name in dir(_impl) if not name.startswith("__")]
