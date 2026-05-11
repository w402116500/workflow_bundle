from __future__ import annotations

import sys
from pathlib import Path


def _example_script() -> Path:
    return Path(__file__).resolve().parent / "examples" / "health_record" / "generate_thesis_diagrams.py"


def main() -> int:
    print("[compat] use `python3 tools/cli.py example generate-diagrams --example health_record`", file=sys.stderr)
    script_path = _example_script()
    if not script_path.exists():
        print(
            "bundled health_record example assets are unavailable in this checkout; "
            "this compat entrypoint cannot run without `tools/examples/health_record/`.",
            file=sys.stderr,
        )
        return 1
    sys.path.insert(0, str(script_path.parent.parent))
    from examples.health_record.generate_thesis_diagrams import main as generate_diagrams_main

    generate_diagrams_main()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
