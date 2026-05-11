#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parent


def nonwhite_count(path: Path) -> int:
    img = Image.open(path).convert("RGB")
    count = 0
    for y in range(img.height):
        for x in range(img.width):
            if img.getpixel((x, y)) != (255, 255, 255):
                count += 1
    return count


def main() -> None:
    results = []
    failures = []
    for manifest_path in sorted(ROOT.glob("*/export_manifest.json")):
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        export_name = manifest["primary_export"]
        export_path = manifest_path.parent / export_name
        record = {
            "diagram_id": manifest["diagram_id"],
            "primary_export": export_name,
            "exists": export_path.exists(),
        }
        if export_path.exists():
            img = Image.open(export_path)
            record["size"] = list(img.size)
            record["nonwhite_pixels"] = nonwhite_count(export_path)
            if record["nonwhite_pixels"] <= 0:
                failures.append(
                    {
                        "diagram_id": manifest["diagram_id"],
                        "reason": "blank_png",
                    }
                )
        else:
            failures.append(
                {
                    "diagram_id": manifest["diagram_id"],
                    "reason": "missing_export",
                }
            )
        results.append(record)

    report = {
        "status": "ok" if not failures else "failed",
        "checked": len(results),
        "failures": failures,
        "results": results,
    }
    (ROOT / "plantuml_validation_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
