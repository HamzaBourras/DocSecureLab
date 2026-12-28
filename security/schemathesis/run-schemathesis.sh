#!/usr/bin/env bash
# Lance Schemathesis contre le contrat OpenAPI de l'API locale.
# Usage : bash security/schemathesis/run-schemathesis.sh [BASE_URL] [options...]
set -euo pipefail

BASE_URL="${1:-http://localhost:18000}"
shift || true

if ! command -v schemathesis >/dev/null 2>&1; then
  echo "Erreur : schemathesis n'est pas installé (pip install schemathesis)." >&2
  exit 127
fi

echo "[schemathesis] Cible : ${BASE_URL}/openapi.json"
exec schemathesis run "${BASE_URL}/openapi.json" --checks all "$@"
