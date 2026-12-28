#!/usr/bin/env bash
# Réinitialisation VOLONTAIRE de l'environnement de laboratoire.
# ATTENTION : supprime le volume PostgreSQL pgdata et toutes les données locales.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

echo "ATTENTION : cette action arrête les conteneurs et supprime le volume PostgreSQL pgdata."
echo "Toutes les données locales de laboratoire seront perdues."
read -r -p "Taper RESET pour confirmer : " answer

if [[ "${answer}" != "RESET" ]]; then
  echo "Réinitialisation annulée. Aucune donnée supprimée."
  exit 1
fi

docker compose down -v
echo "Environnement de laboratoire réinitialisé (volume pgdata supprimé)."
