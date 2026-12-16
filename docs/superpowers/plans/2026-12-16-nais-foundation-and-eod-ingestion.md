# NAIS Foundation and NSE EOD Ingestion Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Establish a safe Python 3.12 foundation and an NSE public EOD ingestion pipeline with provenance, schema validation and quarantine.

**Architecture:** Discover official NSE reports, preserve original artifacts, parse supported schemas into typed records and retain provenance. This plan excludes live broker feeds and analytical engines.

**Tech Stack:** Python 3.12, pytest, standard-library CSV/JSON/hashlib/pathlib/datetime/sqlite3; add an HTTP dependency only after review.

**Spec:** `docs/superpowers/specs/2026-12-16-nais-system-design.md`

## Global Constraints
- Python runtime target: 3.12.
- SQLite for operational records; CSV for research interchange.
- Preserve raw source artifacts and provenance.
- Never commit credentials, tokens, broker account data or private configuration.
- No order placement, Order Flow, or NIFTY-OFA modification/dependency.
- Collection must not depend on AI availability.
- Do not redistribute NSE data until permitted use is confirmed.
- Do not assume legacy NSE report formats remain current.
- No analytical engines in this plan.

## Review Focus
1. Changed NSE filenames/columns: quarantine unsupported schema; test unknown header and filename.
2. Exchange date differs from machine-local date: use validated report metadata/name and exchange-local date; test timezone boundary.
3. Duplicate download/replay: source identity and checksum make ingestion idempotent.
4. Malformed/truncated CSV: retain raw artifact and quarantine without partial DB writes.
5. Secrets/private data enter Git: ignore rules and placeholder-only configuration.

## Tasks

### Task 1 — Python project and repository safety
Files: `pyproject.toml`, `.gitignore`, `.env.example`, `src/nais/__init__.py`, `src/nais/config.py`, `tests/test_project_safety.py`, `tests/test_config.py`.
- [ ] Add tests for ignored secrets/local data, placeholder-only environment file and Python 3.12 target.
- [ ] Verify tests fail before implementation.
- [ ] Add package metadata, safe defaults and config loader.
- [ ] Run `python -m pytest -q`; require all tests to pass.
- [ ] Commit `chore: establish NAIS Python foundation`.

### Task 2 — NSE report discovery contract
Files: `src/nais/sources/models.py`, `src/nais/sources/nse/discovery.py`, `tests/sources/nse/test_discovery.py`.
- [ ] Test report categories, date filtering, missing reports, duplicate links and unknown report types.
- [ ] Implement injectable page-fetch interface and typed candidates using current official NSE evidence.
- [ ] Add sanitized official-page fixtures and verify tests.
- [ ] Commit `feat: add NSE report discovery`.

### Task 3 — Raw artifact download and provenance
Files: `src/nais/sources/nse/download.py`, `src/nais/provenance.py`, `tests/sources/nse/test_download.py`.
- [ ] Test successful download, HTTP failure, empty/truncated response, duplicate checksum and interrupted write.
- [ ] Implement timeouts, bounded retries, SHA-256, atomic write and provenance manifest.
- [ ] Verify failed downloads never appear as complete artifacts.
- [ ] Commit `feat: add NSE raw report capture`.

### Task 4 — Versioned CSV validation and quarantine
Files: `src/nais/sources/nse/schemas.py`, `parser.py`, `src/nais/quarantine.py`, `tests/sources/nse/test_parser.py`.
- [ ] Test supported fixtures, reordered/missing/additional columns, malformed values, invalid dates and truncated CSV.
- [ ] Implement explicit schema versions and strict conversion.
- [ ] Ensure invalid reports are quarantined without partial acceptance.
- [ ] Commit `feat: validate and parse NSE EOD reports`.

### Task 5 — SQLite ingestion ledger
Files: `src/nais/storage/sqlite.py`, `src/nais/storage/migrations/001_initial.sql`, `tests/storage/test_sqlite.py`.
- [ ] Test initialization, insert, duplicate ingestion, rollback and local database path isolation.
- [ ] Implement transactional ledger keyed by report type, exchange date and checksum.
- [ ] Verify provenance and idempotency.
- [ ] Commit `feat: persist NSE ingestion ledger`.

### Task 6 — CLI, fixture replay and validation report
Files: `src/nais/cli.py`, `src/nais/sources/nse/pipeline.py`, `tests/sources/nse/test_pipeline.py`, `docs/operations/nse-eod-ingestion.md`.
- [ ] Test successful fixture, duplicate rerun, missing report and invalid schema.
- [ ] Implement `nais nse-eod --date YYYY-MM-DD --report-type <type> [--dry-run]`.
- [ ] Run full suite and, if permitted/accessibly available, a read-only NSE smoke test.
- [ ] Produce validation report covering fixture results, live retrieval, unsupported formats and usage caveats.
- [ ] Commit `feat: add NSE EOD ingestion pipeline`.

## Freeze gate
Freeze only when Python 3.12 tests pass, schemas have official evidence, reruns are idempotent, invalid schemas are quarantined without partial writes, raw artifacts/provenance are retained, no secrets/private data are tracked, and live retrieval/data-use limits are documented.

Do not start Quarter Theory, Virgin, VWAP, volume or options engines under this plan. Each needs its own methodology review and plan.
