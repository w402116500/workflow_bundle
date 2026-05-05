# Repository Guidelines

## Project Structure & Module Organization
`tools/cli.py` is the primary entry point for contributors. Put core Python logic in `tools/core/` and keep Windows-specific post-processing in `tools/windows/`. Treat `workflow/` as the canonical process layer: it holds operating docs, configs, templates, shell wrappers, skills, and the smoke fixture in `workflow/fixtures/fabric_trace_demo/`. The bundled skill mirrors in `paper-reader/` and `paper-research-agent/` are consumed by intake flows. Release notes live in `docs/releases/`; `VERSION` and `CHANGELOG.md` are the top-level release sources of truth.

## Build, Test, and Development Commands
Prefer the CLI from the repo root:

- `python3 tools/cli.py version`: print the bundle version from `VERSION`.
- `python3 tools/cli.py selftest`: run the bundled fixture regression suite.
- `python3 tools/cli.py selftest --workspace-config <workspace.json>`: add a real workspace release regression.
- `python3 tools/cli.py release-preflight --config <workspace.json>`: validate workspace state before building.
- `python3 tools/cli.py release-build --config <workspace.json>`: build the release DOCX and summaries.
- `python3 tools/cli.py release-verify --config <workspace.json>`: rebuild and verify citations, fields, and release artifacts.

Use `bash workflow/scripts/*.sh` only when you specifically need the wrapper behavior.

## Coding Style & Naming Conventions
Python follows the existing style: 4-space indentation, `snake_case` for modules/functions, `UPPER_CASE` for constants, `Path`-based filesystem handling, and explicit type hints where the code already uses them. Keep helpers small and side effects obvious. Shell scripts should remain POSIX-friendly Bash with `set -euo pipefail`. Markdown in `workflow/` should stay task-oriented and concise. There is no committed formatter config, so match surrounding style and avoid unrelated reformatting.

## Testing Guidelines
This repo uses workflow regression checks instead of a conventional unit-test tree. Add new regression assertions to `tools/core/selftest.py` when changing CLI behavior, release steps, figure generation, or workflow rules. For changes in `tools/cli.py`, `tools/core/`, `workflow/scripts/`, `workflow/*.md`, or `workflow/skills/`, run `python3 tools/cli.py selftest` before opening a PR. If your change touches release, AI figure, or workspace validation flows, also run the relevant `release-preflight`, `release-build`, and `release-verify` commands against a workspace config. `selftest` now runs under an isolated active-workspace pointer, so fixture/workspace regression coverage should not leave `workflow/configs/active_workspace.json` pointing at a temporary `/tmp/workflow_bundle_selftest_*` workspace after the run.

## Commit & Pull Request Guidelines
Recent history uses short conventional prefixes such as `feat:`, `fix:`, `docs:`, `chore:`, `release:`, and `workflow:`. Keep subjects imperative and scoped to one change. If behavior or shipped content changes, update `CHANGELOG.md`, and update `VERSION` for actual releases. PRs should describe the affected commands or paths, call out workspace/config impacts, link the issue when available, and include the key regression commands you ran. Attach screenshots only for rendering- or document-formatting changes.
