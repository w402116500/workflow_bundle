from __future__ import annotations

from pathlib import Path

from PIL import Image


def _process_image(src: Path, *, processed_img_dir: Path) -> Path:
    if not src.exists():
        raise FileNotFoundError(str(src))
    dst = processed_img_dir / src.name
    if src.resolve() == dst.resolve():
        return dst
    with Image.open(src) as im:
        im = im.convert("RGB")
        im.save(dst, format="PNG", optimize=True)
    return dst


def _resolve_markdown_image_source(
    md_path: Path,
    rel_path: str,
    *,
    diagram_dir: Path,
    workspace_root: Path,
    output_dir: Path,
    processed_img_dir: Path,
) -> Path:
    candidate = (md_path.parent / rel_path).resolve()
    if candidate.exists():
        return candidate

    basename = Path(rel_path).name
    search_roots = [
        diagram_dir,
        workspace_root / "images",
        workspace_root / "docs",
        output_dir / "processed_images",
        processed_img_dir,
    ]

    for root in search_roots:
        direct = root / basename
        if direct.exists():
            return direct

    for root in search_roots:
        if not root.exists():
            continue
        matches = list(root.rglob(basename))
        if matches:
            return matches[0]

    raise FileNotFoundError(str(candidate))
