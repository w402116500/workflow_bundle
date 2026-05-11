"""Compatibility shim for the migrated citation verification module.

Re-exports all non-dunder names, including underscore-prefixed helpers, to
preserve older imports. Keeps direct script execution working.
"""

from pathlib import Path
import sys

THIS_DIR = Path(__file__).resolve().parent
TOOLS_DIR = THIS_DIR.parent
while str(THIS_DIR) in sys.path:
    sys.path.remove(str(THIS_DIR))
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from core.validation import citation_links as _impl

globals().update({name: getattr(_impl, name) for name in dir(_impl) if not name.startswith("__")})

__all__ = [name for name in dir(_impl) if not name.startswith("__")]


if __name__ == "__main__":
    raise SystemExit(main())
