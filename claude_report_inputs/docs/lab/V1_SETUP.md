# Mise en route du laboratoire — DocSecure Lab V1 (version intentionnellement vulnérable)

> **Avertissement** : cette version contient **8 vulnérabilités volontaires**
> (`LAB-01` à `LAB-08`). Elle ne doit être exécutée qu'en **local** (`127.0.0.1`), avec les
> comptes et données **strictement fictifs** du laboratoire. Ne jamais l'exposer sur Internet,
> ne jamais la déployer sur un serveur partagé, ne jamais cibler un système tiers.
>
> **Référence Git** : branche `audit/v1-vulnerable`, tag **`v1.0-vulnerable`** (le tag est créé
> sur le commit final de documentation V1). `main` reste inchangée (socle sécurisé V0).

## 1. Prérequis

- Docker Desktop / Docker Engine avec **Docker Compose v2** (`docker compose version`).
- Git et un terminal bash (Git Bash sous Windows, shell POSIX sous Linux/macOS).
- Python 3 (optionnel, pour générer un secret local ou fabriquer un JWT de test).
- Ports hôtes libres : `127.0.0.1:18000` (API) et `127.0.0.1:13000` (frontend).
- Un clone du dépôt `HamzaBourras/DocSecureLab`.

> **Ne jamais exécuter `docker compose down -v`** : l'option `-v` supprime les volumes nommés
> `docsecure-lab_pgdata` (base PostgreSQL) et `docsecure-lab_uploads` (fichiers). Utiliser
> uniquement `docker compose down` si un arrêt est nécessaire.

## 2. Récupérer la version V1

```bash
git fetch --tags origin
git switch --detach v1.0-vulnerable
# ou, pour suivre la branche de travail :
# git switch audit/v1-vulnerable
```

Vérification de la référence :

```bash
git describe --tags --exact-match   # -> v1.0-vulnerable
git log --oneline -1
```

Ne jamais fusionner `audit/v1-vulnerable` dans `main` ni `develop` : cette branche est isolée
pour la phase d'audit offensif. La version sécurisée fera l'objet d'une branche/tag dédiés (V2).

## 3. Configurer l'environnement local

1. Créer le fichier `.env` local (ignoré par Git) à partir du modèle :

   ```bash
   cp .env.example .env
   ```

2. Renseigner des valeurs **locales et fictives** dans `.env` :

   - `POSTGRES_PASSWORD` : mot de passe PostgreSQL local ;
   - `DATABASE_URL` : même utilisateur/mot de passe/base que ci-dessus
     (`postgresql+psycopg://docsecure:<mot_de_passe_local>@db:5432/docsecure_lab`) ;
   - `JWT_SECRET` : chaîne aléatoire d'au moins 32 caractères
     (`python -c "import secrets; print(secrets.token_hex(32))"`) ;
   - `SEED_USER_A_PASSWORD`, `SEED_USER_B_PASSWORD`, `SEED_ADMIN_PASSWORD` : mots de passe
     fictifs locaux d'au moins 12 caractères, différents des placeholders `CHANGE_ME...` ;
   - conserver `ENVIRONMENT=lab`, `JWT_ALGORITHM=HS256`,
     `CORS_ORIGINS=http://localhost:13000,http://127.0.0.1:13000`.

3. Vérifier que `.env` n'est pas suivi par Git :

   ```bash
   git status --short -- .env
   ```

   Aucun secret réel, aucune valeur de production et aucun fichier `.env` ne doit être committé.
   Le démarrage Docker exécute automatiquement `python -m app.db.seed` ; la commande peut aussi
   être relancée manuellement. Les valeurs de `.env` restent locales et ne sont jamais exposées
   par `/actuator/env` (qui n'affiche que des valeurs fictives codées en dur).

## 4. Démarrer la pile

Reconstruire et démarrer **sans supprimer les volumes** :

```bash
docker compose up --build -d
docker compose ps
```

Attendre que les 3 services soient `healthy` : `db` (PostgreSQL 16), `backend` (FastAPI, port
`127.0.0.1:18000`) et `frontend` (Nginx, port `127.0.0.1:13000`).

Contrôle rapide :

```bash
curl -s http://127.0.0.1:18000/health              # {"status":"ok"}
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:13000/
```

## 5. Charger les données fictives (seed idempotent)

Le démarrage Docker exécute déjà le seed après les migrations. La commande suivante sert à le
relancer manuellement ou à restaurer les comptes/documents manquants :

```bash
bash scripts/seed-lab.sh
```

- Sur une base **déjà initialisée** avec les 5 documents de la phase 2, le premier passage après
  la V1 crée les 2 documents images manquants ; sur une base **vide**, il crée les 3 comptes et
  les 7 documents.
- Relancer la commande une seconde fois doit afficher `utilisateurs créés=0` et
  `documents créés=0` (idempotence). Le seed ne modifie jamais les mots de passe existants et ne
  supprime aucun volume.

Comptes fictifs (mots de passe dans `.env`) et documents seedés : voir
[`V1_TEST_DATA.md`](V1_TEST_DATA.md).

| Rôle | Email | Nom d'utilisateur | Mot de passe |
|---|---|---|---|
| `ADMIN` | `admin@lab.test` | `admin` | valeur locale de `SEED_ADMIN_PASSWORD` |
| `USER` (propriétaire A) | `user.a@lab.test` | `user_a` | valeur locale de `SEED_USER_A_PASSWORD` |
| `USER` (propriétaire B) | `user.b@lab.test` | `user_b` | valeur locale de `SEED_USER_B_PASSWORD` |

## 6. Vérification fonctionnelle rapide

```bash
# Connexion et récupération d'un jeton user.a sans afficher le mot de passe
TOKEN_A=$(curl -s -X POST http://127.0.0.1:18000/api/auth/login \
  -H 'Content-Type: application/json' \
  -d "{\"email\":\"user.a@lab.test\",\"password\":\"$(grep '^SEED_USER_A_PASSWORD=' .env | cut -d= -f2-)\"}" \
  | python -c "import json,sys; print(json.load(sys.stdin)['access_token'])")

# Profil et documents visibles (user.a doit voir ses 3 documents)
curl -s http://127.0.0.1:18000/api/auth/me -H "Authorization: Bearer $TOKEN_A"
curl -s http://127.0.0.1:18000/api/documents -H "Authorization: Bearer $TOKEN_A"
```

Interface Web : ouvrir `http://127.0.0.1:13000`, se connecter avec un compte fictif.

## 7. Reproduction des scénarios vulnérables

Le détail complet (cause, préconditions, procédure, critère de confirmation, correction V2
attendue) est dans [`V1_VULNERABILITY_PLAN.md`](V1_VULNERABILITY_PLAN.md). Les résultats observés
lors de la campagne de validation sont dans [`V1_VALIDATION_REPORT.md`](V1_VALIDATION_REPORT.md)
(**8/8 CONFIRMED**).

Quelques vérifications rapides en ligne de commande (adapter `$TOKEN_A`, `$TOKEN_B`, `$ID_A`,
`$ID_B`, `$ID_BDOC` aux identifiants réels retournés par l'API) :

| ID | Vérification minimale |
|---|---|
| LAB-01 | `curl -s http://127.0.0.1:18000/api/documents/$ID_BDOC -H "Authorization: Bearer $TOKEN_A"` → `200` avec le document de `user.b` |
| LAB-02 | `curl -X PUT http://127.0.0.1:18000/api/documents/$ID_BDOC -H "Authorization: Bearer $TOKEN_A" -F "title=Test" -F "description=Test"` → `200` ; `DELETE` → `204` |
| LAB-03 | `curl -s http://127.0.0.1:18000/api/admin/users -H "Authorization: Bearer $TOKEN_A"` → `200` (jeton `USER`) |
| LAB-04 | `curl -s -G http://127.0.0.1:18000/api/documents/search --data-urlencode "q=' OR '1'='1" -H "Authorization: Bearer $TOKEN_A"` → documents d'autres comptes |
| LAB-05 | Créer un document `user.a` avec `description="<img src=x onerror=alert(document.domain)>"` et ouvrir `/documents` ou `/documents/<id>` dans le navigateur ; vérifier la boîte `alert` et l'en-tête CSP (`script-src 'self' 'unsafe-inline'`) |
| LAB-06 | `curl -i -X OPTIONS http://127.0.0.1:18000/api/documents -H "Origin: http://attaquant.local" -H "Access-Control-Request-Method: DELETE" -H "Access-Control-Request-Headers: authorization,content-type"` → `200`, `Access-Control-Allow-Origin: *`, `DELETE` autorisé |
| LAB-07 | Fabriquer un JWT `alg:none` avec `sub=<ID_ADMIN>`, `role=ADMIN`, `jti` UUID, `exp` futur et appeler `/api/admin/users` → `200` |
| LAB-08 | `curl -i http://127.0.0.1:18000/actuator/health` → `200` sans authentification ; `curl -i http://127.0.0.1:18000/api/documents/abc -H "Authorization: Bearer $TOKEN_A"` → `500` avec trace de pile |

Notes pratiques :

- **LAB-01/LAB-02/LAB-03** : les identifiants sont énumérables (`GET /api/documents` et
  `GET /api/admin/users`) ; pour LAB-02, créer des documents de test dédiés ou relancer le seed
  après suppression.
- **LAB-03** modifie les rôles/l'état des comptes : après le test, `bash scripts/seed-lab.sh`
  rétablit `user.a`/`user.b` en `USER` actifs (se reconnecter pour obtenir un jeton à jour).
- **LAB-05** : le déclenchement navigateur n'est pas automatisé dans l'environnement de
  validation (pas de navigateur headless) ; la preuve automatisée est le test DOM Vitest
  `frontend/src/__tests__/v1_lab05.test.tsx`. Penser à supprimer le document XSS après le test.
- **LAB-07** : la cohérence de rôle en base reste active ; cibler le `sub` du compte admin
  (`admin@lab.test`).
- **LAB-08** : `/actuator/env` n'expose que des valeurs fictives (`CHANGE_ME_LAB_ONLY`,
  `lab-demo-password-only`), jamais les valeurs réelles de `.env`.

## 8. Lancer les tests automatisés

### 8.1 Frontend

```bash
cd frontend
npm ci
npm test          # Vitest : 19 tests dont frontend/src/__tests__/v1_lab05.test.tsx
npm run typecheck
npm run lint
npm run build
```

### 8.2 Backend — qualité et tests unitaires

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

### 8.3 Backend — tests d'intégration (base PostgreSQL isolée)

Les tests d'intégration **tronquent leurs tables** : ils refusent toute base dont le nom ne
contient pas `test` et l'environnement `production`. Ne jamais les lancer sur la base
applicative `docsecure_lab` du volume `pgdata`. Exemple avec une base temporaire dédiée :

```bash
# Base PostgreSQL temporaire isolée (conteneur jetable, sans volume applicatif)
docker network create docsecure-v1-test-net
docker run -d --rm --name docsecure-v1-test-db --network docsecure-v1-test-net \
  -e POSTGRES_DB=docsecure_test -e POSTGRES_USER=docsecure_test \
  -e POSTGRES_PASSWORD=v1-test-only-password postgres:16-alpine

docker run --rm --network docsecure-v1-test-net -v "$(pwd -W)/backend:/src" -w /src \
  -e DATABASE_URL="postgresql+psycopg://docsecure_test:v1-test-only-password@docsecure-v1-test-db:5432/docsecure_test" \
  -e ENVIRONMENT=test \
  -e JWT_SECRET="v1-test-secret-0123456789abcdef0123456789abcdef" \
  -e CORS_ORIGINS="http://localhost:13000" \
  python:3.12-slim sh -c "pip install --no-cache-dir -q -e '.[dev]' && alembic upgrade head && pytest tests/unit tests/integration"

# Nettoyage de la base de test uniquement (jamais les volumes de l'application)
docker stop docsecure-v1-test-db
docker network rm docsecure-v1-test-net
```

Résultats attendus en V1 : **51 tests backend** (dont les tests `v1_lab` de
`backend/tests/integration/test_v1_lab.py`, marqueur `pytest.mark.v1_lab`) et **19 tests
frontend** passent ; Ruff, mypy, ESLint, TypeScript et le build Vite passent. Pour ne lancer que
les tests V1 backend : ajouter `-m v1_lab` à la commande `pytest`.

## 9. Réinitialisation et précautions

- **Ne jamais exécuter `docker compose down -v`**.
- `docker compose down` (sans `-v`) arrête et supprime les conteneurs en **conservant** les
  volumes `docsecure-lab_pgdata` et `docsecure-lab_uploads`.
- Le seed (`bash scripts/seed-lab.sh`) est idempotent et non destructif ; il restaure rôles,
  activation et documents manquants sans toucher aux mots de passe ni aux volumes.
- `scripts/reset-lab.sh` est destructif, exige la confirmation `RESET` et ne doit être utilisé
  que volontairement si la perte des données de laboratoire locales est acceptée.
- Supprimer les documents créés pendant les tests (LAB-02/LAB-05) via l'API ou l'interface ; pour
  un document seedé modifié, le supprimer puis relancer le seed le recrée à l'identique.
- Les tests d'intégration utilisent leur propre base `docsecure_test` et un répertoire d'upload
  temporaire : ils ne modifient ni `docsecure_lab` ni le volume `uploads` de l'application.

## 10. Dépannage rapide

| Symptôme | Piste |
|---|---|
| `Fichier .env absent` au seed | Copier `.env.example` vers `.env` et renseigner les valeurs locales |
| Seed refusé (mot de passe court / placeholder) | Utiliser des mots de passe locaux d'au moins 12 caractères différents de `CHANGE_ME...` |
| Port déjà utilisé | Libérer `127.0.0.1:18000` / `127.0.0.1:13000` ou arrêter le service concurrent |
| Backend non `healthy` | `docker compose logs backend` (vérifier `DATABASE_URL` et `POSTGRES_PASSWORD` cohérents) |
| Frontend sans données | Vérifier que le seed a été exécuté et que le backend répond sur `/health` |
| Tests d'intégration refusés | La base cible doit contenir `test` dans son nom et `ENVIRONMENT` ne doit pas être `production` |
