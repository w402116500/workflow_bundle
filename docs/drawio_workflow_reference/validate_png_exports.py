#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from PIL import Image


ROOT = Path(__file__).resolve().parent


def nonwhite_stats(path: Path) -> dict[str, Any]:
    im = Image.open(path).convert("RGB")
    w, h = im.size
    nonwhite = 0
    xs: list[int] = []
    ys: list[int] = []
    for y in range(h):
        for x in range(w):
            if im.getpixel((x, y)) != (255, 255, 255):
                nonwhite += 1
                xs.append(x)
                ys.append(y)
    bbox = None if not xs else [min(xs), min(ys), max(xs), max(ys)]
    return {
        "size": [w, h],
        "nonwhite_pixels": nonwhite,
        "nonwhite_bbox": bbox,
    }


def main() -> int:
    manifests = sorted(ROOT.glob("*/export_manifest.json"))
    report: list[dict[str, Any]] = []
    failures: list[str] = []

    for manifest_path in manifests:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        primary = data.get("primary_export")
        if not primary:
            failures.append(f"{manifest_path}: missing primary_export")
            continue
        png_path = manifest_path.parent / primary
        if not png_path.exists():
            failures.append(f"{manifest_path}: primary export missing -> {primary}")
            continue
        if png_path.suffix.lower() != ".png":
            failures.append(f"{manifest_path}: primary export is not png -> {primary}")
            continue

        stats = nonwhite_stats(png_path)
        if stats["nonwhite_pixels"] == 0:
            failures.append(f"{manifest_path}: blank png -> {primary}")

        report.append(
            {
                "diagram_id": data.get("diagram_id"),
                "title": data.get("title"),
                "primary_export": primary,
                "stats": stats,
            }
        )

    report_path = ROOT / "png_validation_report.json"
    report_path.write_text(
        json.dumps(
            {
                "status": "ok" if not failures else "failed",
                "checked": len(report),
                "failures": failures,
                "items": report,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    if failures:
        for item in failures:
            print(f"FAIL {item}")
        print(f"wrote {report_path}")
        return 1

    for item in report:
        print(
            "OK",
            item["diagram_id"],
            item["primary_export"],
            item["stats"]["size"],
            item["stats"]["nonwhite_pixels"],
        )
    print(f"wrote {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
