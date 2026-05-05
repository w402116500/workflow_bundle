from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def main() -> int:
    print("[compat] use `python3 tools/cli.py postprocess ...`", file=sys.stderr)
    repo_root = Path(__file__).resolve().parents[1]
    cli_path = repo_root / "tools" / "cli.py"
    completed = subprocess.run([sys.executable, str(cli_path), "postprocess", *sys.argv[1:]], check=False)
    return int(completed.returncode)


if __name__ == "__main__":
    raise SystemExit(main())
