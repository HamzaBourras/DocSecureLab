#!/usr/bin/env bash
# Seed idempotent des comptes et documents fictifs du laboratoire DocSecure Lab.
# Ne supprime aucun volume, ne modifie aucun mot de passe existant.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if [[ ! -f .env ]]; then
  echo "Fichier .env absent : copier .env.example vers .env puis renseigner les valeurs locales." >&2
  exit 1
fi

docker compose exec -T backend python -m app.db.seed
