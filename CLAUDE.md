# CLAUDE.md — DE Interview Academy

Unified local interview-prep app: one FastAPI backend + one React/Vite SPA
serving both DSA Academy and DE Academy with shared code. Design:
`docs/superpowers/specs/2026-12-31-de-interview-academy-design.md`; plan:
`docs/superpowers/plans/2026-12-31-de-interview-academy.md`. Original repos
`../dsa_academy` and `../de_academy` stay untouched.

## Commands

- `make install` — `cd backend && uv sync` and `cd frontend && npm install`.
- `make setup-jre` — ensure Java 17 in `backend/.tools/` (copies from sibling
  repos or downloads Temurin 17).
- `make dev-backend` — uvicorn `app.main:app` on `0.0.0.0:8000`.
- `make dev-frontend` — Vite on `0.0.0.0:5173`, proxies `/api` to 8000.
- `make test`, `make check` (ruff, mypy, pytest, oxlint, tsc, vitest),
  `make validate-content` (runs both domain validators), `make build`,
  `make import-leetcode`, `make fetch-leetcode`, `make convert-quizzes`.
- `uv run ...` can exit 120 silently; use `backend/.venv/bin/...` directly.

## Backend architecture (`backend/app`)

- `shared/` — common code, never imports `app.dsa`/`app.de`:
  - `core/` mastery/streaks/xp; `db/base.py` `SharedBase`; `db/session.py`
    `create_engine`, `init_db(db_path, engine, base=...)`, `session_factory`.
  - `models.py` `LeetCodeQuestion` (`SharedBase`, `leetcode.db`).
  - `schemas/{common,profile,run,leetcode}.py` shared `HealthOut`/`MetaOut`,
    `ProfileOut`, `CaseOut`/`RunSummaryOut`/`RunErrorOut`/`CodeDraftRequest`/
    `RunRequest`, LeetCode schemas.
  - `services/`: `runner.py` + `harness_source.py` (unified DE `PythonRunner`
    superset supporting call/ops/script, `run_isolated`, limits, output
    capture, `playground_support.emit_event` no-op; `SubprocessRunner` alias
    for DSA), `grading.py` (`redact_for_client` blanks hidden stdout/stderr,
    `run_error`), `tutor_providers.py`, LeetCode bank/import/fetch/sync/html.
  - `api/meta.py` (`/api/health`, `/api/meta`, `/api/config`),
    `api/leetcode.py` (`/api/leetcode/...`); shared deps in `app/api/deps.py`.
- `dsa/` — DSA models (`DsaBase`), content schema/registry/validator,
  playground loader/service/traces/tutor, DSA schemas/services
  (`ProgressService` uses a per-request session), routers prefixed
  `/api/dsa` (`playground` `/api/dsa/playground`), `dsa/api/deps.py`.
- `de/` — DE models (`DeBase`), content schema/registry/validator, DE
  schemas/services (SQL/PySpark runners/harnesses stay domain-local; tutor/
  interview/progress), routers prefixed `/api/de`, `de/api/deps.py`.
- `main.py` lifespan: creates three engines (`data/dsa-academy.db`,
  `data/de-academy.db`, `data/leetcode.db`), initializes each with its own
  Base metadata, loads both content registries + DSA playground, builds one
  tutor provider, sets `app.state.dsa_*` / `de_*` / `leetcode_bank`, serves
  built SPA fallback.
- `config.py`: `Settings` env prefix `IA_`; paths `dsa_db_path`, `de_db_path`,
  `leetcode_db_path`, `dsa_content_dir`, `de_content_dir`, `leetcode_data_dir`;
  tutor/SQL/PySpark timeouts; key aliases `OPENCODE_API_KEY`,
  `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `LEETCODE_SESSION`/`CSRF`.
- `content/commands`: `python -m app.dsa.content.validate` and
  `python -m app.de.content.validate`; `python -m app.shared.services.leetcode_import`.

## Frontend architecture (`frontend/src`)

- `api/` — shared `client.ts` (`apiGet/apiPost/apiPut/apiDelete`) and combined
  `types.ts`; conflicting domain types are prefixed (`DsaProgress`,
  `DsaRunResponse`, `DeProgress`, `DeRunResponse`, `DsaInterviewSession`,
  `DeInterviewSession`, `DsaQuizOption`, `DeQuizOption`, etc.).
- `components/`, `hooks/`, `lib/` — shared UI/editor (`CodeEditor` supports
  `language: "python" | "sql"`), merged `ResultsPanel` (output + SQL tables +
  mistake picker/debrief), merged `ProblemStatement` (optional examples),
  `AppShell` (primary nav Dashboard/DSA/DE/Bank + section sub-nav + mobile
  bottom bar), `usePeriodicSave`, layout/editor/sse hooks, shared stream hook
  bases (`useTutorStream`, `useInterviewStream`), LeetCode components
  and `hooks/leetcode.ts`.
- `dsa/` — DSA pages (`Patterns`, `Problem`, `Quiz`, `Interview`, `Playground`),
  DSA components (playground/*, interview/*, TutorPanel, PatternCard,
  ContinueCard, RecentActivity), DSA hooks (`queries`, `playground`, thin
  wrappers over shared `useTutorStream`/`useInterviewStream`).
- `de/` — DE pages (`Tracks`, `Question`, `Study`, `Quiz`, `Interview`), DE
  components (ApproachPanel, QuizRunner, StudyPanel, TrackCard, interview/*,
  TutorPanel), DE hooks (`queries`, thin wrappers over shared
  `useTutorStream`/`useInterviewStream`).
- `pages/` — unified `Dashboard` (fetches `/api/dsa/dashboard` +
  `/api/de/dashboard`, per-domain stats, combined recent activity),
  `LeetCodeBank` (`/api/leetcode`), `NotFound`.
- Routes: `/`, `/dsa/*`, `/de/*`, `/leetcode`, `/leetcode/:slug`. Internal
  links/back fallbacks use the prefixed routes; LeetCode shared.

## Gotchas / rulings

- Each domain has its own `DeclarativeBase` (`DsaBase`, `DeBase`,
  `SharedBase`) because both define same-named tables; `init_db` takes
  `base=` and writes to the domain engine only.
- Unified Python runner/harness must keep `playground_support` no-op module,
  ops/script modes, 8 KB capped stdout/stderr (`output` JSONL record + per
  case), and hidden-case redaction. `pyspark_runner.find_java_home` and
  `scripts/convert_databricks_quizzes.py` were updated for the new directory
  depth (`parents[3]`, `content/de/quizzes`).
- Backend tests live in `tests/shared`, `tests/dsa`, and `tests/de` with unique
  basenames (`test_shared_*.py`, `test_dsa_*.py`, `test_de_*.py`) to avoid
  pytest module collisions; each has its own `conftest.py`
  (`tests/shared/fixtures/leetcode/` holds the shared LeetCode fetch fixtures)
  and `content_fixtures.py` lives in `tests/de`.
- Code autosave drafts: DSA `PUT /api/dsa/problems/{slug}/code` and
  `/api/dsa/playground/.../code`; DE `PUT /api/de/questions/{slug}/code`;
  recording a run/submit/trace deletes the draft. Draft writes never create
  attempts/XP/streaks.
- Toolbar first four controls are ← ↑ ↓ →; editor settings key is
  `de-interview-academy:editor-settings`.
- PySpark tests need Java 17 (`make setup-jre`); full `make check` runs both
  backend suites (incl PySpark) and all frontend tests.
