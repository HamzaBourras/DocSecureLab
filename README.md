# DocSecure Lab

Application Web d'**audit offensif et de sécurisation** d'une API REST de gestion de documents
confidentiels, réalisée dans le cadre du module **« Sécurité des applications »** (Master SDIA,
ENSET Mohammedia, Université Hassan II de Casablanca).

> **État actuel : Phase 3 — préparation du rapport et de la méthodologie d'audit V1.**
> L'application FastAPI/React/PostgreSQL est opérationnelle et la branche
> `audit/v1-vulnerable` contient les huit vulnérabilités intentionnelles `LAB-01` à `LAB-08`.
> La campagne complète Burp/ZAP/Semgrep/Schemathesis de Phase 4 reste à exécuter et à prouver.
> Voir la section
> [État d'avancement](#état-davancement).

---

## 1. Objet du projet

Le projet consiste à développer une application simple de gestion de documents confidentiels, puis à :

1. modéliser les menaces (STRIDE) ;
2. réaliser un audit offensif sur une version **volontairement vulnérable** (8 scénarios `LAB-01`
   à `LAB-08`) ;
3. corriger les vulnérabilités et comparer les résultats avant / après sécurisation ;
4. vérifier les protections à l'aide d'OWASP ASVS 5.0.

Toutes les attaques sont réalisées **exclusivement en local**, sur notre propre application et avec
des **données fictives**. Aucun secret réel ne doit être versionné.

---

## 2. Stack technique

| Couche | Technologie |
|---|---|
| Backend | Python 3.12, FastAPI, SQLAlchemy 2.x (synchrone), psycopg 3, Pydantic v2, Alembic |
| Authentification (phase 2) | JWT HS256 via PyJWT, mots de passe hachés en Argon2id (`argon2-cffi`) |
| Base de données | PostgreSQL 16 (image `postgres:16-alpine`) |
| Frontend | React 19, TypeScript, Vite, Vitest + React Testing Library |
| Serveur Web frontend | Nginx 1.27 (SPA + proxy `/api/` vers le backend) |
| Conteneurisation | Docker, Docker Compose |
| Qualité | Ruff, mypy, ESLint, TypeScript, pytest, Vitest |
| Sécurité | Semgrep (SAST), Schemathesis (tests API), OWASP ZAP (DAST), Burp Suite Community (manuel), ASVS 5.0 |

**Écart assumé par rapport au PDF** : le sujet cite Spring Boot / Spring Security / Java comme
exemple de stack. Le groupe a retenu **Python/FastAPI** (équivalent fonctionnel : JWT, rôles,
OpenAPI, conteneurs). Cet écart est documenté dans `PROJECT_CONTEXT.md` et reste à valider avec
l'enseignant.

---

## 3. Prérequis

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) avec Docker Compose v2 (`docker compose version`) ;
- Git ;
- Node.js 22+ et npm (uniquement pour le développement/tests frontend hors conteneur) ;
- Python 3.12 (uniquement pour le développement/tests backend hors conteneur — la version 3.12 est
  requise par `backend/pyproject.toml`).

Les ports hôtes par défaut sont **`127.0.0.1:18000`** (API) et **`127.0.0.1:13000`** (frontend).
Ils ont été choisis pour éviter les conflits avec d'autres projets Docker locaux (8000/3000) ; les
ports internes aux conteneurs restent `8000` et `80`.

---

## 4. Démarrage rapide (Docker Compose)

### 4.1 Configurer l'environnement local

```bash
cp .env.example .env
```

Remplacer ensuite dans `.env` (fichier **ignoré par Git**) les valeurs `CHANGE_ME...` :

- `POSTGRES_PASSWORD` et le mot de passe dans `DATABASE_URL` (même valeur) ;
- `JWT_SECRET` : au moins 32 caractères aléatoires, par exemple
  `python -c "import secrets; print(secrets.token_hex(32))"` ;
- `SEED_USER_A_PASSWORD`, `SEED_USER_B_PASSWORD`, `SEED_ADMIN_PASSWORD` (mots de passe des comptes
  fictifs du seed).

> `.env.example` ne contient que des placeholders. Ne jamais commiter `.env`, ni aucun secret réel.

### 4.2 Démarrer la pile

```bash
docker compose up --build -d
docker compose ps
```

Le démarrage du backend exécute automatiquement `alembic upgrade head`, puis le seed idempotent
des comptes et documents fictifs définis dans `.env`. La pile est saine lorsque les trois services
sont `healthy`.

### 4.3 Vérifier

```bash
curl http://127.0.0.1:18000/health          # {"status":"ok"}
curl http://127.0.0.1:18000/openapi.json    # contrat OpenAPI complet (auth, documents, admin)
curl http://127.0.0.1:13000/                # interface React (titre « DocSecure Lab »)
```

Vérifier la migration et les tables :

```bash
docker compose exec -T db psql -U docsecure -d docsecure_lab -c "SELECT version_num FROM alembic_version;"
docker compose exec -T db psql -U docsecure -d docsecure_lab -c "\dt"
```

La migration attendue est `0002_document_files_and_username`. Le seed est exécuté automatiquement
au démarrage et peut aussi être relancé manuellement via :

```bash
docker compose exec -T backend python -m app.db.seed
```

Le seed est idempotent (redémarrage ou 2e exécution : aucun doublon, aucun écrasement de mot de
passe existant) et refuse les mots de passe absents,
placeholders ou trop courts.

### 4.4 Arrêt

```bash
docker compose down        # arrête et supprime les conteneurs, CONSERVE le volume pgdata
```

> Ne **jamais** utiliser `docker compose down -v` sans décision explicite : cela supprime le volume
> `pgdata`. Le script `scripts/reset-lab.sh` existe pour une réinitialisation volontaire et demande
> une confirmation `RESET`.

### 4.5 Commandes utiles

| Action | Commande |
|---|---|
| Voir les logs | `docker compose logs -f backend` |
| Appliquer les migrations | `docker compose exec -T backend alembic upgrade head` |
| Ouvrir un shell backend | `docker compose exec backend sh` |
| Seed des comptes et documents fictifs | `docker compose exec -T backend python -m app.db.seed` |
| Réinitialiser le lab (destructif) | `bash scripts/reset-lab.sh` |

---

## 5. Développement et tests hors conteneur

### 5.1 Frontend

```bash
cd frontend
npm ci
npm run typecheck
npm run lint
npm test
npm run build
```

Serveur de développement : `npm run dev` (écoute sur `127.0.0.1:5173`, proxy `/api` vers
`http://localhost:18000`).

### 5.2 Backend (Python 3.12)

```bash
cd backend
python3.12 -m venv .venv
source .venv/Scripts/activate   # Windows Git Bash
pip install -e ".[dev]"
ruff format --check .
ruff check .
mypy app
pytest tests/unit
```

Les tests d'intégration (`tests/integration/`) nécessitent une base PostgreSQL **isolée** dont le
nom contient `test` (garde-fou dans `conftest.py` qui refuse toute autre base ou l'environnement
`production`). Ils tronquent les tables entre chaque test et utilisent un répertoire d'upload
temporaire. Exemple avec une base de test dédiée :

```bash
cd backend
export DATABASE_URL="postgresql+psycopg://<user>:<password>@localhost:5432/docsecure_test"
export ENVIRONMENT=test
export JWT_SECRET="<secret-de-test-de-32-caracteres-minimum>"
export CORS_ORIGINS="http://localhost:13000"
alembic upgrade head
pytest tests
```

Sous Windows sans Python 3.12 local, utiliser un conteneur :

```bash
MSYS_NO_PATHCONV=1 docker run --rm -v "$(pwd -W):/src" -w /src python:3.12-slim \
  sh -c "pip install --no-cache-dir -q -e '.[dev]' && ruff format --check . && ruff check . && mypy app && pytest tests/unit"
```

**Résultats vérifiés en phase 2** : 44 tests backend passent (unitaires + intégration sur
PostgreSQL 16 isolé), Ruff/mypy passent ; 16 tests frontend Vitest passent, typecheck, lint et build
Vite passent ; migration `0002` vérifiée sur données `0001` (upgrade/downgrade/ré-upgrade) ; seed
vérifié (idempotence, connexion des 3 comptes) ; pile Docker Compose locale reconstruite et smoke
test API/frontend réussi.

---

## 6. Outils de sécurité

| Outil | Usage | Emplacement / commande |
|---|---|---|
| Semgrep | SAST Python (règles locales + `p/python`) | `security/semgrep/semgrep.yml`, job Backend CI |
| Schemathesis | Tests automatisés à partir d'OpenAPI | `security/schemathesis/run-schemathesis.sh`, workflow manuel `schemathesis-ci.yml` |
| OWASP ZAP | DAST passif/actif local | `security/zap/README.md` |
| Burp Suite Community | Tests manuels | Consignes dans `PROJECT_CONTEXT.md`, preuves dans `docs/evidence/burp/` |
| ASVS 5.0 | Matrice de vérification | `docs/ASVS_MATRIX.md` |

Exemples locaux :

```bash
# Semgrep (Docker, sans installation Python locale)
MSYS_NO_PATHCONV=1 docker run --rm -v "$(pwd -W):/src" -w /src semgrep/semgrep:latest \
  semgrep scan --config security/semgrep/semgrep.yml --config p/python --metrics off backend

# Schemathesis (nécessite pip install schemathesis et l'API démarrée)
bash security/schemathesis/run-schemathesis.sh http://localhost:18000

# Script agrégateur (outils installés localement)
bash scripts/security-checks.sh http://localhost:18000
```

**Politique Semgrep** : en phase audit (version vulnérable), le job Semgrep est **non bloquant**
(rapport SARIF archivé en artefact CI) ; en phase sécurisée, il devient **bloquant** via la variable
de dépôt GitHub `SEMGREP_ENFORCE=true` (pas de contournement global, seules des exceptions
justifiées et documentées sont admises).

**État réel à ce jour** : Semgrep a été exécuté localement sur le squelette initial (0 résultat,
5 règles locales + `p/python`) et Schemathesis sur `/health` (succès) ; ces scans n'ont pas été
réexécutés sur le code de la phase 2. Aucun scan ZAP ni Burp n'a encore été réalisé sur
l'application. Le workflow `Integration CI` (configuration CI isolée, smoke Compose, préservation des volumes) a
été poussé et exécuté avec succès sur GitHub Actions lors du dernier passage sur `develop`. Le
`Frontend CI` a échoué sur le mock de téléchargement (incompatibilité Node 22/jsdom/Undici) ; la
correction est prête localement et attend son push puis sa réexécution.

---

## 7. Structure du dépôt

```text
.
├── .env.example                  # modèle de configuration (placeholders uniquement)
├── .gitignore                    # ignore .env, secrets, caches, rapports locaux
├── .gitattributes                # fins de ligne normalisées (scripts en LF)
├── docker-compose.yml            # db (réseau interne) + backend + frontend
├── backend/
│   ├── Dockerfile                # image Python 3.12 non-root, migrations + seed au démarrage
│   ├── pyproject.toml            # dépendances + Ruff / mypy / pytest
│   ├── alembic.ini
│   ├── alembic/                  # env.py + migrations 0001_initial et 0002
│   ├── app/
│   │   ├── main.py               # FastAPI, middlewares sécurité/CORS, erreurs génériques
│   │   ├── api/                  # routeur /api, deps, routes auth/documents/admin/health
│   │   ├── core/                 # config Pydantic Settings, sécurité Argon2id
│   │   ├── db/                   # Base, session SQLAlchemy, seed idempotent
│   │   ├── models/               # User, Document, RevokedToken, LoginAttempt
│   │   ├── schemas/              # schémas Pydantic stricts + validators email
│   │   └── services/             # auth, token, permissions, admin, document, storage, erreurs
│   └── tests/                    # tests unitaires + intégration (PostgreSQL isolé)
├── frontend/
│   ├── Dockerfile                # build Node 22 -> Nginx 1.27
│   ├── nginx.conf                # SPA + proxy /api/ + en-têtes de sécurité
│   ├── package.json / package-lock.json
│   └── src/                      # React/TS, client API, auth, pages, tests Vitest
├── security/                     # règles Semgrep, script Schemathesis, procédure ZAP
├── scripts/                      # reset-lab.sh, security-checks.sh
├── .github/
│   ├── workflows/                # backend-ci, frontend-ci, integration-ci, schemathesis-ci
│   └── pull_request_template.md
├── docs/
│   ├── ARCHITECTURE.md
│   ├── API.md
│   ├── THREAT_MODEL.md
│   ├── SECURITY_SCENARIOS.md     # 8 fiches LAB-01 à LAB-08
│   ├── ASVS_MATRIX.md
│   ├── AUDIT_REPORT.md           # rapport et état de préparation Phase 3
│   ├── AUDIT_METHODOLOGY.md      # méthodologie Phase 4
│   ├── AUDIT_FINDINGS_REGISTER.md# registre LAB-01 à LAB-08
│   └── evidence/                 # preuves d'audit assainies (dossiers par outil)
├── PROJECT_CONTEXT.md            # contexte, périmètre, décisions, gouvernance
├── README.md
└── Projet1_CCN_SDIA.pdf          # sujet officiel du projet
```

---

## 8. Git, branches et intégration continue

- `main` : branche stable.
- `develop` : branche d'intégration (dernier commit poussé `1217f6f` : phase 2 P2.1–P2.7).
- Branches de travail : `feat/*`, `test/*`, `fix/*`.
- Étiquettes : `v1.0-vulnerable` (version vulnérable de référence), puis `v2.0.0-secure`
  (version corrigée à venir).
- Dépôt distant `origin` configuré (`HamzaBourras/DocSecureLab`) ; la phase 2 est poussée sur
  `develop`. La correction locale du `Frontend CI` reste non commitée/non poussée en attente
  d'autorisation explicite.

Côté GitHub : protéger `main` et `develop` (PR obligatoire, checks requis `backend`, `frontend`,
`integration`), et définir la variable Actions `SEMGREP_ENFORCE=false` en phase audit (puis `true`
en phase sécurisée). Ne jamais stocker de secret dans le dépôt : utiliser les secrets/variables
GitHub si nécessaire.

Workflows préparés :

| Workflow | Déclencheur | Contenu |
|---|---|---|
| `backend-ci.yml` | PR, push `main`/`develop`/`feat/**`/`test/**`/`fix/**`, manuel | Ruff, mypy, pytest unitaire, Semgrep + SARIF, build image |
| `frontend-ci.yml` | idem | `npm ci`, typecheck, lint, Vitest, build |
| `integration-ci.yml` | idem | PostgreSQL 16, migration Alembic, seed, smoke API/OpenAPI, tests d'intégration, smoke Docker Compose |
| `schemathesis-ci.yml` | `workflow_dispatch` uniquement | API + Schemathesis sur OpenAPI, rapport JUnit |

---

## 9. Documentation

- [`PROJECT_CONTEXT.md`](PROJECT_CONTEXT.md) — contexte, objectifs, périmètre, décisions et règles du lab.
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — architecture, réseaux, modèle de données, contrôles de base.
- [`docs/API.md`](docs/API.md) — contrat API effectivement implémenté (phase 2).
- [`docs/THREAT_MODEL.md`](docs/THREAT_MODEL.md) — actifs, surfaces d'attaque, matrice STRIDE.
- [`docs/SECURITY_SCENARIOS.md`](docs/SECURITY_SCENARIOS.md) — fiches des 8 scénarios `LAB-01` à `LAB-08`.
- [`docs/ASVS_MATRIX.md`](docs/ASVS_MATRIX.md) — matrice OWASP ASVS 5.0 (≥ 8 exigences).
- [`docs/AUDIT_REPORT.md`](docs/AUDIT_REPORT.md) — modèle du rapport d'audit (champs obligatoires du PDF).
- [`docs/evidence/README.md`](docs/evidence/README.md) — organisation des preuves.

---

## 10. État d'avancement

| Étape | Contenu | Statut |
|---|---|---|
| I.1 | Git, `.gitignore`, `.env.example` | Terminé |
| I.2 | Squelette backend FastAPI + modèles + migration initiale | Terminé et vérifié (Ruff, mypy, pytest, Alembic, `/health`) |
| I.3 | Squelette frontend React/TS/Vite | Terminé et vérifié (typecheck, lint, Vitest, build) |
| I.4 | Docker Compose (db/backend/frontend, healthchecks, réseaux, volume) | Terminé et vérifié (3 services `healthy`) |
| I.5 | Workflows CI, outillage sécurité, scripts, dossiers de preuves | Terminé (validé localement) |
| I.6 | Documentation initiale | Terminé |
| P2.1–P2.4 | Modèles/migration `0002`, auth JWT/Argon2id, permissions/rôles/admin, documents + stockage fichiers | Terminé et vérifié (44 tests backend, Ruff, mypy, smoke local) |
| P2.5 | Frontend complet (auth, documents, profil, administration, 404, responsive) | Terminé et vérifié (16 tests Vitest, typecheck, lint, build) |
| P2.6 | Seed fictif idempotent | Terminé et vérifié (idempotence, connexion, refus placeholders) |
| P2.7 | Tests, validation migration/seed/Docker, documentation, CI | Implémenté et poussé ; validation locale complète ; `Backend CI` et `Integration CI` verts, `Frontend CI` en attente de réexécution après correction locale |
| Phase 2bis | Introduction et validation locale des 8 vulnérabilités V1 | Terminé sur `audit/v1-vulnerable` |
| Phase 3 | Préparation du rapport technique et de la méthodologie | En cours |
| Phase 4 | Audit offensif et collecte des preuves | À venir |
| Phase 5 | Fiches de vulnérabilités et rapport final | À venir |
| Phase 6 | Sécurisation et validation avant/après | À venir |

### Limites connues et points d'attention

- **Stack** : Python/FastAPI au lieu de Spring Boot/Java (écart à valider).
- **HSTS** : non émis sur HTTP local ; la production imposerait HTTPS + HSTS. Limite documentée.
- **JWT en `localStorage`** : choix assumé pour le laboratoire (vulnérable au XSS) ; l'alternative
  cookies `HttpOnly`/`Secure`/`SameSite` + protection CSRF sera évaluée en phase de sécurisation.
- **CSP** : le socle actuel utilise une CSP Nginx sans script inline (`style-src 'unsafe-inline'`
  uniquement) et une CSP API `default-src 'none'`. La version vulnérable utilisera `unsafe-inline`
  pour le scénario `LAB-05` XSS stocké ; ce choix sera corrigé et documenté en phase sécurisée.
- **Endpoints `/actuator/*`** : équivalents de laboratoire prévus uniquement en version vulnérable
  (`LAB-08`), avec des **données fictives uniquement**, jamais de secrets réels.
- **CI** : dernier passage GitHub Actions sur `develop` : `Backend CI` et `Integration CI` réussis,
  `Frontend CI` en échec sur le mock de téléchargement (Node 22/jsdom/Undici). La correction locale
  n'a pas encore été poussée ni revérifiée sur GitHub (autorisation explicite requise).
- **Vulnérabilités intentionnelles** : `LAB-01` à `LAB-08` sont présentes dans la V1 ; aucune
  correction V2 ne doit être appliquée pendant l'audit.
- **Documents legacy migrés** : la migration `0002` conserve les contenus texte dans `description`
  mais ne crée pas de fichier physique pour les anciens documents (téléchargement `404` jusqu'à
  remplacement du fichier).

---

## 11. Consignes de sécurité du laboratoire

- Tester **uniquement** l'application du groupe sur l'environnement local autorisé.
- Utiliser exclusivement des **données fictives**.
- Ne jamais publier de secrets, mots de passe réels, clés privées ou jetons.
- Ne pas supprimer le volume `pgdata` sans décision explicite.
- Ne pas lancer d'outil offensif contre un système tiers.
