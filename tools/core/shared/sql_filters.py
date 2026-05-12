from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable

from core.shared.project_common import read_text_safe


SQL_TECHNICAL_TABLE_NAMES = frozenset(
    {
        "hibernate_sequence",
        "flyway_schema_history",
        "qrtz_blob_triggers",
        "qrtz_calendars",
        "qrtz_cron_triggers",
        "qrtz_fired_triggers",
        "qrtz_job_details",
        "qrtz_locks",
        "qrtz_paused_trigger_grps",
        "qrtz_scheduler_state",
        "qrtz_simple_triggers",
        "qrtz_simprop_triggers",
        "qrtz_triggers",
    }
)


def normalize_sql_identifier(value: object) -> str:
    raw = str(value or "").strip().strip("`\"'[]")
    raw = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", raw)
    return re.sub(r"[^A-Za-z0-9_]+", "_", raw).strip("_").lower()


def is_technical_sql_table(value: object) -> bool:
    key = normalize_sql_identifier(value)
    if not key:
        return False
    if key in SQL_TECHNICAL_TABLE_NAMES:
        return True
    return key.startswith("qrtz_")


def sql_technical_table_names() -> frozenset[str]:
    return SQL_TECHNICAL_TABLE_NAMES


def business_sql_table_names(names: Iterable[object]) -> list[str]:
    result: list[str] = []
    seen: set[str] = set()
    for raw_name in names:
        name = str(raw_name or "").strip().strip("`\"'[]")
        key = normalize_sql_identifier(name)
        if not name or not key or is_technical_sql_table(key) or key in seen:
            continue
        seen.add(key)
        result.append(name)
    return result


def sql_table_name_score(database_file: Path | None) -> int:
    if database_file is None or not database_file.exists() or database_file.is_dir():
        return 0
    text = read_text_safe(database_file)
    if not text:
        return 0
    names = re.findall(r"CREATE\s+TABLE(?:\s+IF\s+NOT\s+EXISTS)?\s+`?([A-Za-z0-9_]+)`?", text, flags=re.IGNORECASE)
    business_count = len(business_sql_table_names(names))
    technical_count = sum(1 for name in names if is_technical_sql_table(name))
    return business_count * 10 - technical_count


def is_sql_ddl_line(value: object) -> bool:
    text = re.sub(r"\s+", " ", str(value or "").strip())
    if not text:
        return False
    return bool(
        re.match(
            r"^(?:--\s*)?(?:create|drop|alter|truncate)\s+(?:temporary\s+)?(?:table|index|sequence|view)\b",
            text,
            flags=re.IGNORECASE,
        )
    )


def contains_technical_sql_table(value: object) -> bool:
    text = str(value or "")
    for token in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", text):
        if is_technical_sql_table(token):
            return True
    return False


def is_non_business_sql_hint(value: object) -> bool:
    return is_sql_ddl_line(value) or contains_technical_sql_table(value)
