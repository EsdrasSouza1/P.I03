#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

API_PORT="${API_PORT:-5000}"
if ! python3 -c "import socket; s=socket.socket(); s.bind(('127.0.0.1', ${API_PORT})); s.close()" 2>/dev/null; then
  echo "Porta ${API_PORT} em uso; usando porta 5001 para a API."
  API_PORT=5001
fi

cleanup() {
  trap - EXIT INT TERM
  kill 0 2>/dev/null || true
}
trap cleanup EXIT INT TERM

echo "Iniciando API Flask em http://127.0.0.1:${API_PORT} ..."
(cd "$ROOT_DIR/api" && PORT="$API_PORT" FLASK_DEBUG=false .venv/bin/python wsgi.py) &

echo "Iniciando Frontend em http://localhost:3000 ..."
API_PORT="$API_PORT" python3 "$ROOT_DIR/portal-imobiliario/server.py" &

wait
