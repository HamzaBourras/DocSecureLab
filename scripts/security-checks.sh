#!/usr/bin/env bash
# Outils de sécurité disponibles localement :
#   - Semgrep (SAST) ;
#   - Schemathesis (tests OpenAPI) si l'outil et l'API sont disponibles.
# Usage : bash scripts/security-checks.sh [BASE_URL_API]
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

BASE_URL="${1:-http://localhost:18000}"

if ! command -v semgrep >/dev/null 2>&1; then
  echo "Semgrep n'est pas installé (ex. : pip install semgrep)." >&2
  exit 127
fi

echo "[semgrep] Analyse statique du backend..."
semgrep scan \
  --config security/semgrep/semgrep.yml \
  --config p/python \
  --metrics off \
  backend

if command -v schemathesis >/dev/null 2>&1; then
  echo "[schemathesis] Tests API sur ${BASE_URL}..."
  bash security/schemathesis/run-schemathesis.sh "${BASE_URL}"
else
  echo "Schemathesis n'est pas installé : lancer l'étape API séparément."
fi
