# OWASP ZAP — procédure d'audit local

Les analyses ZAP sont exécutées **exclusivement en local** contre l'application du groupe
(`http://localhost:13000` pour l'interface, `http://localhost:18000` pour l'API).

## Prérequis

- Application lancée avec `docker compose up --build -d`.
- Rapport à conserver dans `docs/evidence/zap/` après vérification et nettoyage des données sensibles.

## Option A — ZAP Desktop (recommandé pour le rapport DAST)

1. Configurer le proxy local de ZAP (ex. `127.0.0.1:8081`) et y diriger le navigateur.
2. Explorer l'application : page d'accueil, connexion, documents, administration.
3. **Analyse passive** : laisser ZAP observer le trafic, examiner les alertes, exclure les faux positifs.
4. **Analyse active** : lancer uniquement sur les URLs locales de l'application.
5. Exporter le rapport HTML/JSON et l'enregistrer dans `docs/evidence/zap/` (sans cookies, jetons ni données réelles).

## Option B — ZAP en conteneur sur le réseau Compose

Le réseau applicatif créé par Compose s'appelle `docsecure-lab_app-net` (nom vérifiable avec
`docker network ls`).

```bash
# Analyse passive (baseline)
docker run --rm --network docsecure-lab_app-net \
  -v "$(pwd)/docs/evidence/zap:/zap/wrk:rw" \
  zaproxy/zap-stable zap-baseline.py -t http://frontend:80 -r zap-baseline.html

# Analyse active (full scan) — uniquement sur l'environnement local autorisé
docker run --rm --network docsecure-lab_app-net \
  -v "$(pwd)/docs/evidence/zap:/zap/wrk:rw" \
  zaproxy/zap-stable zap-full-scan.py -t http://frontend:80 -r zap-full-scan.html

# Analyse API à partir du contrat OpenAPI
docker run --rm --network docsecure-lab_app-net \
  -v "$(pwd)/docs/evidence/zap:/zap/wrk:rw" \
  zaproxy/zap-stable zap-api-scan.py -t http://backend:8000/openapi.json -f openapi -r zap-api.html
```

## Règles

- Ne jamais lancer ZAP contre une cible externe.
- Toute alerte ZAP est vérifiée manuellement avant d'être classée comme vulnérabilité confirmée.
- Les preuves archivées ne doivent contenir aucun secret réel (jetons, mots de passe, cookies).
- Les analyses ZAP ne sont pas exécutées automatiquement dans la CI : elles restent locales.
