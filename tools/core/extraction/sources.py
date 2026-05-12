from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from core.extraction.discovery import (
    abs_project_path,
    add_evidence,
    discover_supporting_docs,
    doc_priority,
)
from core.shared.project_common import read_text_safe
from core.shared.sql_filters import business_sql_table_names


def load_doc_texts(
    project_root: Path,
    document_paths: dict[str, list[str]],
    *,
    priority_doc_filename_rules: list[str],
    supporting_doc_keywords: list[str],
) -> list[tuple[Path, str]]:
    unique_docs: dict[Path, tuple[Path, str]] = {}
    for values in document_paths.values():
        for raw_path in values:
            path = abs_project_path(project_root, raw_path)
            if path and path.exists() and path.is_file():
                unique_docs[path.resolve()] = (path.resolve(), read_text_safe(path.resolve()))
    for path in discover_supporting_docs(project_root, set(unique_docs), supporting_doc_keywords):
        unique_docs[path.resolve()] = (path.resolve(), read_text_safe(path.resolve()))
    docs = list(unique_docs.values())
    docs.sort(key=lambda item: doc_priority(item[0], priority_doc_filename_rules))
    return docs


def extract_frontend_pages(project_root: Path, frontend_dir: Path | None) -> tuple[list[str], list[dict[str, Any]]]:
    if frontend_dir is None or not frontend_dir.exists():
        return [], []
    pages: list[str] = []
    evidence: list[dict[str, Any]] = []
    for path in sorted(frontend_dir.rglob("*")):
        if path.suffix.lower() not in {".vue", ".tsx", ".jsx"}:
            continue
        if not any(part in path.parts for part in ("views", "pages", "layout", "components")):
            continue
        name = path.stem
        pages.append(name)
        add_evidence(evidence, f"frontend page detected: {name}", path, project_root, name)
    return pages, evidence


def extract_backend_apis(project_root: Path, backend_dir: Path | None) -> tuple[list[str], list[dict[str, Any]]]:
    if backend_dir is None or not backend_dir.exists():
        return [], []
    apis: list[str] = []
    evidence: list[dict[str, Any]] = []
    spring_pattern = re.compile(r"@(GetMapping|PostMapping|PutMapping|DeleteMapping|RequestMapping)\(([^)]*)\)")
    method_pattern = re.compile(r"public\s+[^\(]+\s+(\w+)\s*\(")
    for path in sorted(backend_dir.rglob("*.java")):
        text = read_text_safe(path)
        if "@RestController" not in text and "@Controller" not in text:
            continue
        base = ""
        lines = text.splitlines()
        for idx, line in enumerate(lines):
            match = spring_pattern.search(line)
            if not match:
                continue
            route = match.group(2)
            route_match = re.search(r'"([^"]+)"', route)
            route_value = route_match.group(1) if route_match else ""

            next_lines = "\n".join(lines[idx + 1 : idx + 4])
            if match.group(1) == "RequestMapping" and "class " in next_lines:
                base = route_value
                continue

            method_name = path.stem
            for probe in lines[idx + 1 :]:
                method_match = method_pattern.search(probe)
                if method_match:
                    method_name = method_match.group(1)
                    break
                if probe.strip().startswith("@"):
                    continue
            full_route = f"{base}{route_value}"
            api_label = f"{match.group(1)} {full_route or '[unresolved-route]'}"
            apis.append(api_label)
            add_evidence(evidence, f"backend api detected: {api_label}", path, project_root, method_name)
    gin_pattern = re.compile(r"\.(GET|POST|PUT|DELETE|PATCH)\(\"([^\"]+)\"")
    for path in sorted(backend_dir.rglob("*.go")):
        text = read_text_safe(path)
        if "gin-gonic/gin" not in text and ".GET(" not in text and ".POST(" not in text:
            continue
        for method, route in gin_pattern.findall(text):
            api_label = f"{method.upper()} {route}"
            apis.append(api_label)
            add_evidence(evidence, f"backend api detected: {api_label}", path, project_root, route)
    return list(dict.fromkeys(apis)), evidence


def extract_sql_tables(project_root: Path, database_file: Path | None) -> tuple[list[str], list[dict[str, Any]]]:
    if database_file is None or not database_file.exists():
        return [], []
    text = read_text_safe(database_file)
    tables = business_sql_table_names(
        re.findall(r"CREATE TABLE(?: IF NOT EXISTS)?\s+`?([A-Za-z0-9_]+)`?", text, flags=re.IGNORECASE)
    )
    evidence: list[dict[str, Any]] = []
    for table in tables:
        add_evidence(evidence, f"database table detected: {table}", database_file, project_root, table)
    return tables, evidence


def extract_solidity_contracts(project_root: Path, contracts_dir: Path | None) -> tuple[list[str], list[dict[str, Any]]]:
    if contracts_dir is None or not contracts_dir.exists():
        return [], []
    contracts: list[str] = []
    evidence: list[dict[str, Any]] = []
    for path in sorted(contracts_dir.rglob("*.sol")):
        text = read_text_safe(path)
        contract_names = re.findall(r"\bcontract\s+([A-Za-z0-9_]+)", text)
        function_names = re.findall(r"\bfunction\s+([A-Za-z0-9_]+)\s*\(", text)
        for name in contract_names:
            contracts.append(name)
            add_evidence(evidence, f"solidity contract detected: {name}", path, project_root, name)
        for function_name in function_names:
            add_evidence(evidence, f"contract function detected: {function_name}", path, project_root, function_name)
    return contracts, evidence


def extract_fabric_chaincode(project_root: Path, chaincode_dir: Path | None) -> tuple[list[str], list[dict[str, Any]]]:
    if chaincode_dir is None or not chaincode_dir.exists():
        return [], []
    chaincodes: list[str] = []
    evidence: list[dict[str, Any]] = []
    for path in sorted(chaincode_dir.rglob("*")):
        if path.suffix.lower() not in {".go", ".js", ".ts"}:
            continue
        text = read_text_safe(path)
        names = re.findall(r"func\s+\([^\)]*\)\s*([A-Za-z0-9_]+)\s*\(", text)
        names += re.findall(r"async\s+([A-Za-z0-9_]+)\s*\(", text)
        if "contractapi" in text.lower() or "fabric-contract-api" in text.lower():
            chaincodes.append(path.stem)
            add_evidence(evidence, f"fabric chaincode module detected: {path.stem}", path, project_root, path.stem)
        for name in names:
            add_evidence(evidence, f"chaincode transaction detected: {name}", path, project_root, name)
    return chaincodes, evidence
