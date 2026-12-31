#!/usr/bin/env bash
# Start the DE Interview Academy development servers (FastAPI API + Vite UI).
#
# Usage:
#   ./start.sh                 # start backend and frontend
#   ./start.sh --backend-only  # API only (http://localhost:8000)
#   ./start.sh --frontend-only # UI only (http://localhost:5173)

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

start_backend=true
start_frontend=true

for arg in "$@"; do
  case "$arg" in
    --backend-only) start_frontend=false ;;
    --frontend-only) start_backend=false ;;
    -h|--help)
      sed -n '2,7p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
      exit 0
      ;;
    *)
      echo "Unknown option: $arg" >&2
      exit 2
      ;;
  esac
done

if $start_backend && [[ ! -x "$ROOT/backend/.venv/bin/uvicorn" ]]; then
  echo "Backend virtualenv not found. Run 'make install' first." >&2
  exit 1
fi

if $start_frontend && [[ ! -d "$ROOT/frontend/node_modules" ]]; then
  echo "Frontend dependencies not installed. Run 'make install' first." >&2
  exit 1
fi

if $start_backend \
  && [[ -z "${JAVA_HOME:-}" ]] \
  && ! compgen -G "$ROOT/backend/.tools/jdk-*/bin/java" >/dev/null; then
  echo "Warning: no Java 17 runtime found; PySpark questions will report JreNotFound. Run: make setup-jre" >&2
fi

pids=()
cleanup() {
  local status=$?
  trap - EXIT INT TERM
  for pid in "${pids[@]}"; do
    kill "$pid" 2>/dev/null || true
  done
  wait 2>/dev/null || true
  exit "$status"
}
trap cleanup EXIT INT TERM

if $start_backend; then
  echo "Starting backend on http://0.0.0.0:8000"
  (
    cd "$ROOT/backend"
    exec .venv/bin/uvicorn app.main:app --reload --port 8000 --host 0.0.0.0
  ) &
  pids+=("$!")
fi

if $start_frontend; then
  echo "Starting frontend on http://0.0.0.0:5173"
  (
    cd "$ROOT/frontend"
    exec npm run dev -- --strictPort
  ) &
  pids+=("$!")
fi

if $start_frontend; then
  echo "UI:  http://localhost:5173"
fi
if $start_backend; then
  echo "API: http://localhost:8000/docs"
fi

wait -n "${pids[@]}"
