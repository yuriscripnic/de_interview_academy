# DE Interview Academy — Unified DSA + DE App Design

Date: 2026-12-31
Status: Draft for approval

## Intent and why

`dsa_academy` and `de_academy` are two local, single-user interview-prep web
apps with substantial duplicated code. Measured overlap before this project:

- Backend: 43 shared filenames across 53 (DSA) / 51 (DE) app files; core rules,
  DB helpers, tutor providers, LeetCode bank, and large parts of the runner,
  grading, progress, tutor, and interview services are identical or near-identical.
- Frontend: 75 shared filenames; 47 are byte-identical (all `ui/*`, editor
  toolbar/commands, `pythonCompletion`, `CodeEditor`, `HintLadder`,
  `RunControls`, `ResultsPanel`, LeetCode components, most hooks/libs).

The user wants a new single unified web application that serves both curricula
with common shared code to diminish redundancy, located at
`/home/yss/workspace/de_interview_academy`.

## Goals

- One FastAPI backend process and one React/Vite SPA serving both DSA and DE
  curricula under a single URL/port.
- Shared backend modules for genuinely common code (core mastery/streak/XP
  rules, DB/session helpers, unified Python runner/harness, grading redaction,
  tutor providers, LeetCode bank, profile/run schemas, shared API helpers).
- Shared frontend modules for common UI/editor/hooks/styles/API client,
  including merged supersets of near-identical components (CodeEditor with
  Python+SQL, ResultsPanel with output/tables/mistake picker).
- Preserve existing behavior and domain rules for both curricula, including
  both existing SQLite progress databases and all content.
- Unified navigation and dashboard, with DSA and DE sections clearly separated
  by route prefix and sub-navigation.
- Full migrated test suites for both domains plus shared tests; `make check`
  and `make validate-content` green in the new project.
- Existing `dsa_academy` and `de_academy` repos remain untouched.

## Non-goals

- Merging the two curricula into one mixed problem list or one content schema.
- Merging the two progress databases into one set of tables or unifying XP,
  streak, and mastery computations across domains.
- Changing grading semantics, hint ordering, hidden-test redaction, XP rules,
  synthesis constraints, or content authoring formats.
- Authentication, multi-user support, deployment/containerization.
- New product features beyond combining the apps and sharing code.

## Approaches considered

1. **Monorepo, two apps + shared packages** — keep separate app entry points
   and ports with shared libraries. Lowest risk, but not a single app.
2. **Single unified app (chosen)** — one backend process, one React SPA, one
   port, combined navigation, shared code in shared modules. Maximum
   deduplication; requires merging routes and tech stacks and migrating both
   test suites.
3. **Shared packages referenced in place** — extract libraries and rewire the
   existing repos. No new standalone project; not what the user chose.

## Chosen architecture (single unified app)

### Project layout

```text
de_interview_academy/
  Makefile
  start.sh
  README.md
  CLAUDE.md
  .env.example
  .gitignore
  data/                         # gitignored SQLite databases
  content/
    dsa/                        # copied dsa_academy/content tree
    de/                         # copied de_academy/content tree
  scrap_data/leetcode/          # gitignored, copied catalog.json
  backend/
    pyproject.toml              # unified deps (DSA + DE: duckdb, pyspark, etc.)
    app/
      main.py                   # single create_app() wiring both domains
      config.py                 # unified Settings
      shared/                   # common code (see below)
      dsa/                      # DSA domain modules
      de/                       # DE domain modules
    tests/
      shared/ dsa/ de/          # migrated tests by domain
  frontend/
    package.json                # single Vite app (deps union incl lang-sql)
    src/
      shared/                   # common components/hooks/lib/api
      dsa/                      # DSA-only pages/components/hooks
      de/                       # DE-only pages/components/hooks
      pages/                    # unified Dashboard, LeetCodeBank, NotFound
      App.tsx, main.tsx, index.css, App.css
```

### Backend

- **Shared package `app.shared`**:
  - `core/`: `mastery.py`, `streaks.py`, `xp.py` (identical rules).
  - `db/`: `base.py`, `session.py` helpers (`create_engine`, `init_db`,
    `session_factory`).
  - `models.py`: shared `LeetCodeQuestion` (and any shared stateless models).
  - `schemas/`: shared `common` (health/meta/config), `run` primitives
    (`CaseOut` with `stdout`/`stderr`, `RunSummaryOut`, `RunErrorOut`,
    `CodeDraftRequest`), shared `profile` output shape where compatible,
    `leetcode` schemas.
  - `services/`: `tutor_providers.py`, unified `runner.py` +
    `harness_source.py` (superset: call/ops/script cases, per-case and
    top-level stdout/stderr capture cap 8 KB, playground_support no-op,
    `run_isolated` with limits/env_extra/temp_prefix, JSONL parse including
    `output` record), shared `grading.py` (`redact_for_client`, `run_error`,
    shared spec helpers), `leetcode_bank.py`, `leetcode_import.py`.
  - `api/`: unified `meta.py` (`GET /api/health`, `GET /api/meta` with both
    apps' fields; keep `GET /api/config` as alias for DSA compatibility),
    shared `leetcode.py`.
- **DSA domain `app.dsa`**: moved from `dsa_academy/backend/app/` with imports
  rewired to `app.shared`. Keeps DSA-specific models (`ProblemProgress`,
  `Attempt`, `CodeDraft`, `Playground*`, etc.), content schema/registry/loader
  and validator, playground loader/service/traces/tutor, schemas, services
  (progress, grading specs, tutor, prompts, interview, playground), routers.
- **DE domain `app.de`**: moved from `de_academy/backend/app/` with imports
  rewired to `app.shared`. Keeps DE-specific models (`QuestionProgress`,
  `Attempt`, `CodeDraft`, `ConceptReview`, `Interview*`, etc.), content
  schema/registry/validator, services (progress, grading specs, SQL/PySpark
  runners and harnesses, tutor, prompts, interview), routers.
- **Domain isolation**: no cross-domain imports except through `app.shared`.
  Shared code never imports `app.dsa` or `app.de`.
- **Unified `create_app()` lifespan**:
  - Loads both content registries from `content/dsa` and `content/de` (and DSA
    playground registry), validating both.
  - Creates three async SQLite engines/session factories:
    `data/dsa-academy.db` (copied existing), `data/de-academy.db` (copied
    existing), and `data/leetcode.db` (shared LeetCode bank seeded from
    `scrap_data/leetcode/catalog.json` via `make import-leetcode`).
  - Instantiates both domain services (progress, tutor, interview, playground
    for DSA) plus the shared LeetCode bank and one shared tutor provider.
  - Stores all state on `app.state` under explicit names (`dsa_*`, `de_*`).
  - Serves built frontend SPA with fallback for non-`/api` routes, as DSA does.
- **API namespaces**:
  - Shared: `/api/health`, `/api/meta` (+ `/api/config` alias),
    `/api/leetcode/questions`, `/api/leetcode/questions/{slug}`.
  - DSA: `/api/dsa/...` for patterns, problems, hints, run, mistakes, code
    drafts, profile, dashboard, quiz, tutor, interview, playground, progress.
  - DE: `/api/de/...` for tracks, questions, hints, run, mistakes, code
    drafts, approach, concept, profile, dashboard, quizzes, tutor, interview.
  - All domain route paths are prefixed at router registration; domain handler
    logic stays the same. Frontend hooks/tests use the new paths.

### Data and configuration

- Copy `dsa_academy/content` -> `content/dsa`, `de_academy/content` ->
  `content/de`.
- Copy existing SQLite DBs into `data/dsa-academy.db` and
  `data/de-academy.db` so progress is preserved; new `data/leetcode.db`
  populated by `make import-leetcode` from copied
  `scrap_data/leetcode/catalog.json`.
- Unified `Settings` (`IA_` env prefix) covering: app version, three DB paths,
  two content dirs, frontend dist, timezone, tutor provider/model/keys/base
  URL, CORS origin, Python/SQL/PySpark timeouts, playground trace limit,
  LeetCode data dir. `.env.example` documents both LLM setups and DB paths.
- Default ports: backend `8000`, frontend `5173` (proxying `/api` to 8000);
  dev servers bind `0.0.0.0` for trusted LAN as both existing apps do.

### Frontend

- Single Vite + React + TypeScript app, deps union of both (includes
  `@codemirror/lang-sql`).
- **Shared modules** (merged from both): `api/client.ts` (get/post/put/delete),
  combined `api/types.ts` (domain-specific conflicting names prefixed/renamed,
  e.g. `DsaProgress`/`DeProgress`, shared `CaseResult` etc.);
  `components/ui/*`, `CodeEditor` (DE superset with `language: "python" | "sql"`),
  `ResultsPanel` (superset: output blocks, SQL tables, mistake picker,
  debrief), `HintLadder`, `RunControls`, `ViewTabs`, `WorkspaceLayout`,
  `EmptyState`, `LevelBadge`, `MistakePicker`, `StreakPill`, `XPBar`,
  `RecentActivity`, `ContinueCard`, `ProblemStatement` where props allow;
  `components/editor/*`, `pythonCompletion.*`, `components/leetcode/*`;
  hooks `usePeriodicSave`, `useEditorSettings`, `useDeviceLayout`,
  `useMediaQuery`, `useVisualViewport`, shared SSE/stream hooks where mergeable;
  `lib/*` (`sse`, `editorSettings`, `format`, `queryClient`).
- **Domain modules**:
  - `dsa/`: pages Patterns, Problem, Quiz, Playground; playground
    components/visualizers; DSA interview components/pages; DSA hooks
    (`queries`, `playground`).
  - `de/`: pages Tracks, Question, Study, Quiz (bank runner); DE components
    (ApproachPanel, StudyPanel, QuizRunner, TrackCard, Interview*), DE hooks.
- **Unified pages/components**:
  - `AppShell`: primary nav Dashboard, DSA, DE, Bank; section-aware secondary
    nav (DSA: Patterns, Quiz, Interview, Playground; DE: Tracks, Quiz,
    Interview) shown under the header in that section; mobile bottom nav with
    the four primary items.
  - `Dashboard`: unified landing page fetching both `/api/dsa/dashboard` and
    `/api/de/dashboard`; shows DSA and DE profile/summary cards (each section's
    own XP/level/streak/mastery), continue links, and combined recent activity
    with domain labels. No cross-domain XP/streak merging.
  - `LeetCodeBank`: single shared page using `/api/leetcode`.
- **Routes**:
  - `/` unified Dashboard.
  - DSA: `/dsa/patterns`, `/dsa/problems/:slug`, `/dsa/quiz`, `/dsa/interview`,
    `/dsa/interview/:id`, `/dsa/playground`, `/dsa/playground/:project`,
    `/dsa/playground/:project/stages/:stage`.
  - DE: `/de/tracks`, `/de/tracks/:track`, `/de/questions/:slug`,
    `/de/study/:slug`, `/de/quiz`, `/de/quiz/:bank`, `/de/interview`,
    `/de/interview/:interviewId`.
  - Shared: `/leetcode`, `/leetcode/:slug`.
  - Existing internal links (Tracks -> Question/Study, Patterns -> Problem,
    Playground links, back buttons, quiz links) updated to prefixed routes.
- All previously implemented UX retained in both domains: visible print/stderr
  output, periodic 5s code autosave via drafts cleared on attempts, back
  buttons, arrow toolbar order ← ↑ ↓ →, mobile layouts/editor, LeetCode bank.

### Tooling

- `backend/pyproject.toml`: merged dependencies (`duckdb`, `pyspark`, etc.),
  same ruff/mypy/pytest config; single venv.
- `frontend/package.json`: merged scripts and deps; single `node_modules`.
- Root `Makefile`: `install`, `setup-jre`, `dev-backend`, `dev-frontend`,
  `start`, `test`, `validate-content` (runs both content validators/reference
  runners), `import-leetcode`, `build`, `check` (ruff, mypy, pytest, oxlint,
  tsc, vitest).
- `start.sh`: starts backend + frontend together (adapted from both apps).

### Testing and verification

- Migrate all DSA and DE backend tests into `backend/tests/{shared,dsa,de}`,
  adapting imports and API prefixes; add shared tests for unified runner,
  LeetCode bank/import, meta/config.
- Migrate all DSA and DE frontend tests alongside moved files, updating routes
  and API paths; add unified AppShell/Dashboard/LeetCode/back-button tests.
- `make check` must be fully green in the new project.
- `make validate-content` must validate both DSA (problems + playground) and
  DE (all coding questions) content through the production runners.
- Smoke test: `make import-leetcode`, build frontend, start backend, verify
  SPA routes and APIs for both sections.

## Calls made by the builder (not user decisions)

- Project root name/path: `/home/yss/workspace/de_interview_academy`.
- Keep three SQLite files (two existing domain DBs + shared LeetCode DB)
  rather than merging schemas; preserves existing progress and domain rules.
- Domain API prefixes `/api/dsa` and `/api/de`; unified `/api/meta`
  (`/api/config` alias) and `/api/leetcode`.
- Route prefixes `/dsa/*` and `/de/*`; primary nav Dashboard / DSA / DE / Bank.
- Unified Dashboard shows per-section stats rather than combined XP/streaks.
- Near-identical divergent files are merged only when behavior can be
  preserved; other differing modules remain domain-local under `dsa/` or `de/`.
- Existing repos are not modified or deleted; new project is self-contained.

## Risks / follow-ups

- Large mechanical migration of imports, API path prefixes, and tests; must run
  both full suites to confirm parity.
- Unified Python runner/harness must satisfy both DSA and DE runner tests
  (playground support, ops/script modes, limits, output capture).
- Two content trees remain separate because schemas/validation rules differ;
  only shared primitives are reused.
- PySpark tests require Java 17; `make setup-jre` carries over from DE.

