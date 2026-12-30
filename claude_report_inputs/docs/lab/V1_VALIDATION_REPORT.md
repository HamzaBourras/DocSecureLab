# Rapport de validation — DocSecure Lab V1 (version intentionnellement vulnérable)

> **Date de campagne** : 2026-12-29 (environnement local Windows + Docker Desktop)
> **Branche** : `audit/v1-vulnerable`
> **Commit de code validé** : `07f65cd` (`feat(v1): introduce LAB-08 vulnerability`, qui inclut
> LAB-01 à LAB-08 et les données de test `013d150`).
> **Périmètre** : uniquement local (`127.0.0.1:18000` API, `127.0.0.1:13000` frontend),
> comptes et documents **strictement fictifs**.
> **Statuts utilisés** : `CONFIRMED`, `FAILED`, `NOT TESTED`.

## 1. Environnement et méthode

### 1.1 Stack déployée

- Reconstruction sans suppression de volumes : `docker compose up --build -d`
  (volumes existants `docsecure-lab_pgdata` et `docsecure-lab_uploads` conservés, aucun
  `docker compose down -v` exécuté).
- Services observés `healthy` : `docsecure-lab-backend-1` (port `127.0.0.1:18000`),
  `docsecure-lab-db-1` (PostgreSQL 16), `docsecure-lab-frontend-1` (Nginx, port
  `127.0.0.1:13000`).
- Variables : `ENVIRONMENT=lab`, `JWT_ALGORITHM=HS256`, `CORS_ORIGINS` local inchangé dans
  `.env` (mais ignoré par le middleware V1 permissif).
- Seed idempotent exécuté via `bash scripts/seed-lab.sh` :
  - 1er passage après ajout des images de test : `utilisateurs créés=0, utilisateurs existants=3,
    documents créés=2, documents existants=5` (PNG et JPEG ajoutés aux 5 documents existants) ;
  - 2e passage : `utilisateurs créés=0, utilisateurs existants=3, documents créés=0,
    documents existants=7` ;
  - après la campagne : seed relancé → restaure `user.a` en `USER` actif et `user.b` actif
    (rôle/état `ADMIN` de `admin` inchangé), 7 documents en base.

### 1.2 Tests automatisés exécutés

| Suite | Commande | Résultat |
|---|---|---|
| Backend — format/lint/types | `ruff format --check . && ruff check . && mypy app` (conteneur Python 3.12) | OK — 53 fichiers formatés, 0 erreur lint, 0 erreur mypy (37 fichiers) |
| Backend — tests | `pytest tests/unit tests/integration` sur PostgreSQL de test isolée (`docsecure_test`) | **51 passed**, 0 échec (3 avertissements non bloquants PyJWT/Starlette) |
| Frontend — tests | `npm test` (Vitest, 5 fichiers) | **19 passed**, 0 échec |
| Frontend — types/lint/build | `npm run typecheck && npm run lint && npm run build` | OK — `tsc` 0 erreur, ESLint 0 erreur, build Vite OK |

Note : les tests d'intégration backend utilisent une base PostgreSQL dédiée dont le nom contient
`test` (conteneur temporaire `docsecure-v1-test-db`) et ne touchent jamais la base applicative.
Les tests V1 dédiés sont dans `backend/tests/integration/test_v1_lab.py` (marqueur
`pytest.mark.v1_lab`) et `frontend/src/__tests__/v1_lab05.test.tsx`. Les tests de conformité V0
impactés ont été adaptés explicitement avec un commentaire `V1 LAB-XX` (aucune suppression ni
affaiblissement silencieux).

### 1.3 Campagne live

Script temporaire hors dépôt (stdlib Python, aucun secret affiché) exécuté contre la stack
locale réelle : **30/30 vérifications PASS** couvrant le baseline (`/health`, frontend,
connexion des 3 comptes seed, 3/3/7 documents visibles) et les 8 scénarios.

## 2. Résultats des 8 vulnérabilités

| ID | Statut | Vérification live (extraits) | Test automatisé V1 |
|---|---|---|---|
| LAB-01 | **CONFIRMED** | `user.a` ne voit pas le document `id=3` de `user.b` dans sa liste, mais `GET /api/documents/3` avec son jeton renvoie `HTTP 200` avec `owner_id=3` et le titre de `user.b`. Le téléchargement `GET /api/documents/3/download` reste `HTTP 403` (contrôle conservé). | `test_v1_lab01_idor_read` |
| LAB-02 | **CONFIRMED** | `user.a` modifie (`PUT`, `HTTP 200`) un document dédié de `user.b` (titre/description modifiés, `owner_id` inchangé), l'altération est visible par `user.b` ; `user.a` supprime (`DELETE`, `HTTP 204`) un second document de `user.b`, qui renvoie ensuite `HTTP 404`. Documents de test nettoyés. | `test_v1_lab02_horizontal_write_and_delete` |
| LAB-03 | **CONFIRMED** | Avec le jeton `USER` de `user.a` : `GET /api/admin/users` → `HTTP 200` (3 comptes listés), `GET /api/admin/stats` → `HTTP 200`, `PATCH /api/admin/users/2/role {"role":"ADMIN"}` → `HTTP 200`. L'ancien jeton est refusé (`401`, cohérence de rôle conservée) ; reconnexion → jeton `ADMIN` ; désactivation de `user.b` → `HTTP 200` puis jeton/`login` de `user.b` refusés (`401`) ; auto-désactivation de `user.a` → `HTTP 200` (garde-fou retiré). État seed restauré ensuite par `scripts/seed-lab.sh`. | `test_v1_lab03_vertical_privilege_escalation` |
| LAB-04 | **CONFIRMED** | Recherche légitime `q=contrat` : `HTTP 200`, 1 résultat, uniquement des documents de `user.a`. Injection `q=' OR '1'='1` : `HTTP 200`, 7 résultats dont 4 appartenant à d'autres comptes (`owner_id != user.a`). | `test_v1_lab04_sql_injection_search` |
| LAB-05 | **CONFIRMED** | Création d'un document `user.a` avec `description="<img src=x onerror=alert(document.domain)>"` (`POST` `HTTP 201`), restitution brute identique par `GET` (`HTTP 200`) ; en-tête CSP Nginx live sur `http://127.0.0.1:13000/` contenant `script-src 'self' 'unsafe-inline'`. Test DOM frontend confirmant l'insertion de `<img src="x" onerror="...">` dans `<dd>` et `.cell-subtitle` (et non du texte échappé). Document XSS nettoyé. | `frontend/src/__tests__/v1_lab05.test.tsx` (3 tests : détail, liste, CSP) |
| LAB-06 | **CONFIRMED** | Préflight `OPTIONS /api/documents` depuis `Origin: http://attaquant.local` avec `Access-Control-Request-Method: DELETE` et `Access-Control-Request-Headers: authorization,content-type` → `HTTP 200`, `Access-Control-Allow-Origin: *`, `DELETE` et `PUT` autorisés, `authorization` autorisé. `GET /api/documents` authentifié avec la même origine → `HTTP 200` et `Access-Control-Allow-Origin: *`. | `test_v1_lab06_cors_misconfiguration` |
| LAB-07 | **CONFIRMED** | Jeton `user.a` à signature altérée → `GET /api/auth/me` `HTTP 200`. Jeton `alg:none` forgé (`sub=1`, `role=ADMIN`, `iss`/`aud` attaquants) → `GET /api/admin/users` `HTTP 200` avec `admin@lab.test` dans la liste. Jeton expiré, signé avec une clé arbitraire et `iss`/`aud` erronés → `/api/auth/me` `HTTP 200`. Les contrôles `sub`/`role`/`jti` structurels et la cohérence de rôle en base restent actifs. | `test_v1_lab07_jwt_validation_bypass`, `test_v1_lab07_forged_admin_alg_none` |
| LAB-08 | **CONFIRMED** | Accès anonyme à `/actuator/health`, `/actuator/metrics`, `/actuator/env` → `HTTP 200` chacun (valeurs fictives `CHANGE_ME_LAB_ONLY`, `lab-demo-password-only` ; vérification programmatique qu'aucune valeur réelle de `.env` — secret JWT, URL DB, mot de passe PostgreSQL, mots de passe seed — n'apparaît). `GET /api/documents/abc` authentifié → `HTTP 500` avec `exception=ValueError`, message détaillé, `traceback` complète et `path=/api/documents/abc`. | `test_v1_lab08_actuator_and_verbose_errors` |

### Synthèse des statuts

- **CONFIRMED** : 8 / 8 (LAB-01 à LAB-08).
- **FAILED** : 0.
- **NOT TESTED** : 0.

### Limites et précisions de validation

- LAB-05 : l'exécution du gestionnaire `onerror` dans un navigateur graphique réel n'a pas été
  automatisée (pas de navigateur headless installé dans l'environnement). La confirmation repose
  sur (1) le stockage/retour brut de la charge par l'API live, (2) le test DOM Vitest qui prouve
  l'insertion de l'élément HTML avec son attribut `onerror` dans le DOM React, (3) l'en-tête CSP
  Nginx live autorisant `'unsafe-inline'`, et (4) le JWT en `localStorage` (déjà présent en V0).
  Une vérification manuelle dans un navigateur local reste possible via `docs/lab/V1_SETUP.md`.
- LAB-07 : la cohérence de rôle en base empêche d'utiliser un jeton `role=ADMIN` avec le `sub`
  d'un compte `USER` ; l'usurpation d'admin se fait donc en ciblant le `sub` du compte admin
  existant (identifiant énumérable ou connu), comme démontré.
- LAB-08 : `/actuator/env` ne lit aucune variable réelle ; les valeurs sont codées en dur dans
  `backend/app/api/routes/actuator.py` pour exclure toute fuite de secret local.
- La CI distante (`backend-ci.yml`, `frontend-ci.yml`, `integration-ci.yml`) ne se déclenche pas
  sur `audit/**` (filtres de branches inchangés) ; tous les contrôles équivalents ont été exécutés
  localement avec succès. Aucun workflow n'a été modifié.

## 3. État Git et reproductibilité

- Un commit par étape et par vulnérabilité sur `audit/v1-vulnerable`, poussés sur
  `origin/audit/v1-vulnerable`.
- `main` n'a pas été modifié (reste sur `e58b2a5`).
- Le présent rapport est ajouté par le commit `test(v1): validate vulnerability reproducibility`.
- Pour rejouer la campagne : suivre `docs/lab/V1_SETUP.md` puis exécuter les tests V1
  (`pytest -m v1_lab` côté backend avec base de test dédiée, `npm test` côté frontend) et les
  commandes `curl` des scénarios (adaptées en `multipart/form-data`, voir
  `docs/lab/V1_VULNERABILITY_PLAN.md`).
