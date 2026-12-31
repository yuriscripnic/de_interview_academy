# DE Interview Academy

Unified local interview-prep web application combining **DSA Academy**
(algorithm patterns, problems, quiz, interview practice, Algorithm Playground)
and **DE Academy** (data-engineering Python, SQL/DuckDB, PySpark, conceptual
questions, Databricks quizzes, interview practice, LeetCode Bank) in one
FastAPI backend and one React/Vite SPA with shared code.

- One backend (`backend/app/shared` + `app/dsa` + `app/de`)
- One frontend (`frontend/src` shared components/hooks + `src/dsa` + `src/de`)
- One port pair: backend `8000`, frontend `5173`

Design: `docs/superpowers/specs/2026-12-31-de-interview-academy-design.md`
Plan: `docs/superpowers/plans/2026-12-31-de-interview-academy.md`

## What is included

- **DSA section (`/dsa/*`)** — 6 patterns, 38 authored problems with hints,
  visible/hidden tests, XP/mastery/streaks, pattern quiz, conversational
  interview practice, and the Algorithm Playground (6 projects, 24 stages,
  traces, visualizers, comparisons, stage coach).
- **DE section (`/de/*`)** — 4 tracks, 49 coding questions (37 Python, 6 SQL,
  6 PySpark), 30 conceptual questions, 2 Databricks certification quiz banks,
  conversational interviews, and concept reviews.
- **Shared LeetCode Bank (`/leetcode`, `/leetcode/:slug`)** — 338 local
  database/pandas LeetCode questions with filters, pagination, statements,
  solved status, study-plan membership, attribution, and outbound links.
- **Unified Dashboard (`/`)** — per-domain stats/XP/streaks, continue links,
  pattern/track cards, and combined recent activity.
- **Shared workspace UX** — CodeMirror editor (Python + SQL), visible
  stdout/stderr output (8 KB cap, hidden cases redacted), periodic 5-second
  code autosave via drafts cleared on runs, back buttons, mobile layouts,
  arrow toolbar order ← ↑ ↓ →.
- **Shared backend** — XP/streak/mastery rules, async SQLite helpers, unified
  Python runner/harness (call/ops/script + playground support + output
  capture), grading redaction, tutor providers, LeetCode bank/fetch/import,
  and shared API schemas.

## Layout

```text
backend/
  app/
    shared/     core rules, db helpers, unified runner, grading, tutor providers,
                LeetCode services/API, shared schemas, meta API
    dsa/        DSA models/content/playground/schemas/services/API (/api/dsa)
    de/         DE models/content/schemas/services/API (/api/de)
  tests/
    dsa/        migrated DSA backend tests
    de/         migrated DE backend tests
    shared/     shared backend tests
  scripts/      quiz conversion helper (repo-level scripts/)
content/dsa/    DSA patterns, problems, quizzes, playground, techniques
content/de/     DE tracks, questions, quizzes
data/           local SQLite DBs (gitignored): dsa-academy.db, de-academy.db, leetcode.db
scrap_data/     local fetched LeetCode catalog.json (gitignored)
frontend/src/
  api/          shared client + combined TypeScript types
  components/   shared UI, CodeEditor, ResultsPanel, ProblemStatement, LeetCode UI
  hooks/, lib/  shared hooks (autosave, editor, layout) and libs
  dsa/          DSA pages, components, hooks
  de/           DE pages, components, hooks
  pages/        unified Dashboard, LeetCode Bank, NotFound
```

Existing `dsa_academy` and `de_academy` repos are untouched; their existing
SQLite databases and content trees were copied into this project.

## Requirements

- Python 3.12 via `uv`
- Node.js 20+ and npm
- Java 17 runtime for PySpark: `make setup-jre`

## Commands

```bash
make install          # backend uv sync + frontend npm install
make setup-jre        # ensure Java 17 runtime for PySpark
make start            # start backend + frontend (./start.sh)
make dev-backend      # FastAPI on http://0.0.0.0:8000
make dev-frontend     # Vite on http://0.0.0.0:5173 (proxies /api -> 8000)
make test             # backend pytest + frontend vitest
make check            # ruff, mypy, pytest, oxlint, tsc, vitest
make validate-content # validate DSA problems+playground and DE reference solutions
make import-leetcode  # import scrap_data/leetcode/catalog.json into data/leetcode.db
make fetch-leetcode   # optional authenticated LeetCode catalog refresh (needs cookies in .env)
make convert-quizzes  # regenerate DE Databricks quiz banks from sibling scraped data
make build            # production frontend build (served by backend if present)
```

After `uv sync`, call `backend/.venv/bin/...` directly (in this environment
`uv run ...` can exit 120 silently; the Makefile does this).

## API namespaces

- Shared: `/api/health`, `/api/meta` (`/api/config` alias),
  `/api/leetcode/questions`, `/api/leetcode/questions/{slug}`
- DSA: `/api/dsa/patterns`, `/api/dsa/problems...`, `/api/dsa/quiz`,
  `/api/dsa/interview...`, `/api/dsa/playground...`, `/api/dsa/tutor...`
- DE: `/api/de/tracks`, `/api/de/questions...`, `/api/de/quizzes...`,
  `/api/de/interview...`, `/api/de/tutor...`

## Data and configuration

- Three SQLite databases live under `data/` (gitignored): DSA progress
  (`dsa-academy.db`), DE progress (`de-academy.db`), and shared LeetCode bank
  (`leetcode.db`). Each domain has its own SQLAlchemy declarative base, so
  same-named tables (`attempts`, `code_drafts`, ...) never collide.
- `content/dsa` and `content/de` are separate source-of-truth content trees
  with their own schemas/validators.
- Env uses the `IA_` prefix (`.env` gitignored; see `.env.example`). Tutor
  settings support `OPENCODE_API_KEY`, `OPENAI_API_KEY`,
  `ANTHROPIC_API_KEY`, and `LEETCODE_SESSION`/`LEETCODE_CSRF_TOKEN` aliases.
  Remote OpenAI-compatible endpoints require an API key; localhost/private
  URLs work without one. `IA_TUTOR_PROVIDER=none` disables LLM features.

## Local-only safety

- Single user, no authentication. Dev servers bind `0.0.0.0` for trusted-LAN
  access (phones); never expose to the public internet. Set
  `IA_*_HOST=127.0.0.1` equivalents or run uvicorn/vite with localhost binding
  if you want loopback-only.
- Submissions run in isolated subprocesses with CPU/memory/file/wall limits
  (Python, DuckDB SQL, local PySpark). They contain accidents, not malicious
  code.
- Hidden test details — inputs, expected/actual values, error
  messages/tracebacks, and stdout/stderr — never leave the server.
- Secrets come only from environment/`.env` and are never stored in DB/logs.
- LeetCode data is personal local study reference material, attributed to
  LeetCode with outbound links; premium items are catalog-only; not graded
  in-app.

## Credits

DSA and DE curricula, content, and domain rules are preserved from the
original `dsa_academy` and `de_academy` projects; this project unifies their
web applications and shares common code.
