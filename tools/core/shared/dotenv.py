from __future__ import annotations

import os
import re
from pathlib import Path


_KEY_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _strip_inline_comment(value: str) -> str:
    in_single = False
    in_double = False
    escaped = False
    for index, char in enumerate(value):
        if escaped:
            escaped = False
            continue
        if char == "\\" and in_double:
            escaped = True
            continue
        if char == "'" and not in_double:
            in_single = not in_single
            continue
        if char == '"' and not in_single:
            in_double = not in_double
            continue
        if char == "#" and not in_single and not in_double:
            if index == 0 or value[index - 1].isspace():
                return value[:index].rstrip()
    return value.strip()


def _unquote_value(value: str) -> str:
    value = _strip_inline_comment(value)
    if len(value) >= 2 and value[0] == value[-1] == '"':
        inner = value[1:-1]
        return (
            inner.replace(r"\n", "\n")
            .replace(r"\r", "\r")
            .replace(r"\t", "\t")
            .replace(r"\"", '"')
            .replace(r"\\", "\\")
        )
    if len(value) >= 2 and value[0] == value[-1] == "'":
        return value[1:-1]
    return value


def dotenv_path_from_file(file_path: Path) -> Path:
    for parent in Path(file_path).resolve().parents:
        if (parent / "tools" / "cli.py").exists() and (parent / "workflow").is_dir():
            return parent / ".env"
    return Path(file_path).resolve().parents[1] / ".env"


def parse_dotenv(text: str) -> dict[str, str]:
    values: dict[str, str] = {}
    for line_no, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export ") :].lstrip()
        if "=" not in line:
            raise ValueError(f"invalid .env line {line_no}: missing '='")
        key, raw_value = line.split("=", 1)
        key = key.strip()
        if not _KEY_RE.match(key):
            raise ValueError(f"invalid .env line {line_no}: invalid key {key!r}")
        values[key] = _unquote_value(raw_value.strip())
    return values


def load_dotenv(path: Path, *, override: bool = False) -> dict[str, str]:
    if not path.exists():
        return {}
    values = parse_dotenv(path.read_text(encoding="utf-8-sig"))
    applied: dict[str, str] = {}
    for key, value in values.items():
        if override or key not in os.environ:
            os.environ[key] = value
            applied[key] = value
    return applied
