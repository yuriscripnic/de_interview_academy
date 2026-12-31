# DE Interview Academy Unified App Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build `/home/yss/workspace/de_interview_academy`: one FastAPI backend + one React/Vite SPA serving both DSA Academy and DE Academy with shared code.

**Architecture:** Single FastAPI app with `app.shared`, `app.dsa`, `app.de` packages; three SQLite DBs (DSA, DE, LeetCode); API namespaces `/api/dsa`, `/api/de`, shared `/api/meta` + `/api/leetcode`. Single React SPA with shared components under `src/components|hooks|lib|api`, domain sections under `src/dsa`, `src/de`, unified `AppShell`/`Dashboard`/`LeetCodeBank`.

**Tech Stack:** Python 3.12, FastAPI, SQLAlchemy async + aiosqlite, DuckDB, PySpark, pytest; React 19, Vite, TypeScript, CodeMirror, TanStack Query, Tailwind, vitest.

**Spec:** `docs/superpowers/specs/2026-12-31-de-interview-academy-design.md`

## Global Constraints

- Existing `dsa_academy` and `de_academy` repos stay untouched.
- Preserve all domain rules: hint order 1–5, XP/mastery/streak rules, hidden-case redaction (including stdout/stderr), draft autosave without attempts, LeetCode attribution.
- Domain API prefixes: `/api/dsa/...`, `/api/de/...`; shared `/api/meta` (`/api/config` alias), `/api/health`, `/api/leetcode/...`.
- Frontend route prefixes: `/dsa/*`, `/de/*`; shared `/`, `/leetcode`, `/leetcode/:slug`.
- Unified Dashboard shows per-domain stats; no cross-domain XP/streak merging.
- `make check` and `make validate-content` must pass in the new project.
- Local-only, single-user, no auth; dev servers bind `0.0.0.0` for trusted LAN.

## Review Focus

- A DSA and a DE SQLite database share table names (`attempts`, `code_drafts`, etc.): each domain must use its own declarative Base/metadata so importing both never collides and writes go to the right DB.
- Unified Python runner must keep DSA `playground_support.emit_event` working while also supporting DE `call`/`ops`/`script` cases and output capture.
- Shared `ResultsPanel` must render DE SQL tables, DSA mistake picker/debrief, and both domains' stdout/stderr without leaking hidden output.
- Domain routes/pages must not collide (`/dsa/quiz` vs `/de/quiz`, `Progress` types, interview/quiz types); TypeScript must stay strict.
- LeetCode bank must read one shared DB and preserve attribution/premium behavior.

---

### Task 1: Scaffold new project and copy assets

- [x] Create `de_interview_academy/{backend/app,backend/tests,frontend,content,data,scrap_data,docs}`.
- [x] Copy `dsa_academy/content` -> `content/dsa`, `de_academy/content` -> `content/de`, `de_academy/scrap_data/leetcode/catalog.json` -> `scrap_data/leetcode/`.
- [x] Copy `dsa_academy/data/dsa-academy.db` -> `data/dsa-academy.db`, `de_academy/data/de-academy.db` -> `data/de-academy.db`.
- [x] Create unified `backend/pyproject.toml` (union deps incl duckdb, pyspark), `frontend/package.json` (union deps incl `@codemirror/lang-sql`) plus tsconfig/vite/index.html/components.json/.oxlintrc from base.
- [x] Create root `Makefile`, `start.sh`, `.gitignore`, `.env.example`, `docs` placeholders.

### Task 2: Shared backend layer (`app/shared`)

**Files:** `backend/app/shared/core/{mastery,streaks,xp}.py`, `shared/db/{base,session}.py`, `shared/models.py` (`SharedBase`, `LeetCodeQuestion`), `shared/schemas/{common,run,leetcode}.py`, `shared/services/{runner,harness_source,grading,tutor_providers,leetcode_bank,leetcode_import}.py`, `shared/api/{meta,leetcode}.py`.

- [x] Copy identical core/db/tutor_providers/leetcode modules; adjust imports to `app.shared.*`.
- [x] Build unified runner from DE `PythonRunner` (call/ops/script, `run_isolated`, limits, output JSONL) with `SubprocessRunner = PythonRunner` alias; add DSA `playground_support.emit_event` no-op registration to harness; keep stdout/stderr capture cap 8 KB.
- [x] Shared grading exports `redact_for_client` and `run_error` (stdout/stderr redacted for hidden cases).
- [x] Shared meta router serves `/api/health`, `/api/meta`, `/api/config` using shared settings/provider.
- [x] Shared LeetCode uses `SharedBase`/`leetcode.db`; import CLI reads `scrap_data/leetcode/catalog.json`.

### Task 3: DSA backend domain (`app/dsa`)

**Files:** `models.py` (DsaBase without LeetCodeQuestion), `content/*`, `playground/*`, `schemas/*`, `services/*`, `api/*` with prefix `/api/dsa`.

- [x] Move DSA modules; rewrite imports to `app.dsa.*` / `app.shared.*`; drop `services/runner.py` and `harness_source.py`.
- [x] Set DSA routers to `/api/dsa` (playground `/api/dsa/playground`).
- [x] Create `app/dsa/api/deps.py` with DSA state getters.
- [x] Migrate DSA tests under `backend/tests/dsa`; adapt conftest/fixtures to unified Settings and API paths; keep all 259 tests passing.

### Task 4: DE backend domain (`app/de`)

**Files:** `models.py` (DeBase without LeetCodeQuestion), `content/*`, `schemas/*`, `services/*`, `api/*` with prefix `/api/de`.

- [x] Move DE modules; rewrite imports; keep SQL/PySpark runners/harnesses domain-local; drop old `runner.py`/`harness_source.py`.
- [x] Set DE routers to `/api/de`.
- [x] Create `app/de/api/deps.py`.
- [x] Migrate DE tests under `backend/tests/de`; adapt imports/API paths; keep all 160 tests passing.

### Task 5: Unified backend wiring

**Files:** `backend/app/config.py`, `backend/app/main.py`, `backend/tests/{conftest.py,shared/*}`.

- [x] `Settings` (`IA_` prefix) with `dsa_db_path`, `de_db_path`, `leetcode_db_path`, `dsa_content_dir`, `de_content_dir`, timeouts, tutor settings, `leetcode_data_dir`.
- [x] `create_app` lifespan initializes three engines/metadata, loads both content registries + DSA playground, builds one tutor provider, wires domain services and shared bank; serves built SPA fallback.
- [x] Shared tests for unified runner/meta/leetcode/import; full backend `ruff`, `mypy`, `pytest` green.

### Task 6: Shared frontend layer

**Files:** `frontend/src/{api,hooks,lib,components}` merged.

- [x] Merge `api/client.ts` (+put), combined `api/types.ts` with domain-prefixed conflicting types (`DsaProgress`, `DeProgress`, interview/quiz types).
- [x] Copy identical shared components (`ui/*`, editor/*, pythonCompletion, HintLadder, RunControls, ViewTabs, WorkspaceLayout, EmptyState, LevelBadge, MistakePicker, StreakPill, XPBar, RecentActivity, ContinueCard, leetcode/*), hooks (`usePeriodicSave`, `useEditorSettings`, `useDeviceLayout`, `useMediaQuery`, `useVisualViewport`), lib files.
- [x] Merge `CodeEditor` (DE SQL/Python superset) and `ResultsPanel` (output + SQL tables + mistake picker/debrief).
- [x] Add unified `AppShell` (Dashboard/DSA/DE/Bank primary nav + section sub-nav), shared meta/leetcode hooks.

### Task 7: DSA frontend section

**Files:** `frontend/src/dsa/{pages,components,hooks}`.

- [x] Move DSA-only pages (`Patterns`, `Problem`, `Quiz`, `Playground`, `Interview`) and playground/interview components/hooks.
- [x] Prefix DSA routes `/dsa/*` and API paths `/api/dsa/*`; update internal links/back fallbacks; keep autosave, output, back button, toolbar behavior.
- [x] Migrate DSA tests alongside files; green.

### Task 8: DE frontend section

**Files:** `frontend/src/de/{pages,components,hooks}`.

- [x] Move DE-only pages (`Tracks`, `Question`, `Study`, `Quiz`, `Interview`) and DE components/hooks.
- [x] Prefix DE routes `/de/*` and API paths `/api/de/*`; update internal links/back fallbacks; keep autosave/output/back/toolbar.
- [x] Migrate DE tests; green.

### Task 9: Unified pages, routes, dashboard, verification of frontend

- [x] Unified `pages/Dashboard.tsx` fetching `/api/dsa/dashboard` + `/api/de/dashboard`; per-domain cards and combined recent activity.
- [x] Unified `pages/LeetCodeBank.tsx` using `/api/leetcode`; shared route `/leetcode`.
- [x] `App.tsx` routes: `/`, `/dsa/*`, `/de/*`, `/leetcode*`; update tests for AppShell/routes.
- [x] Frontend `oxlint`, `tsc`, `vitest` all green.

### Task 10: Docs and end-to-end verification

- [x] Write `README.md`, `CLAUDE.md`, `.env.example`, `start.sh`.
- [x] Run `make import-leetcode`; verify 338 rows in `data/leetcode.db`.
- [x] Run `make check`; run `make validate-content` (both DSA and DE content); run `make build`; smoke-test backend serving SPA and `/api/meta`, `/api/dsa/...`, `/api/de/...`, `/api/leetcode/...`.
