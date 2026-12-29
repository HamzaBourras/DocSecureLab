# Architecture applicative — DocSecure Lab

> Phase 3 : l'architecture décrite ici est celle de la V1 intentionnellement vulnérable — API métier
> FastAPI, authentification JWT, documents avec stockage de fichiers, administration, seed,
> interface React et migration Alembic `0002`. Les écarts V1 ciblés sont détaillés dans
> `docs/lab/V1_VULNERABILITY_PLAN.md`.

## 1. Vue d'ensemble

DocSecure Lab est une application Web à trois composants conteneurisés :

```mermaid
flowchart LR
    U["Navigateur (utilisateur / attaquant local)"] -->|"HTTP 127.0.0.1:13000"| F["frontend<br/>Nginx + React (SPA)"]
    F -->|"proxy /api/ (app-net)"| B["backend<br/>FastAPI + Uvicorn :8000"]
    B -->|"SQL TCP 5432 (db-net interne)"| D[("db<br/>PostgreSQL 16")]
    subgraph Docker["Docker Compose — projet docsecure-lab"]
        F
        B
        D
        subgraph app-net["app-net (bridge)"]
            F
            B
        end
        subgraph db-net["db-net (bridge, internal: true)"]
            B
            D
        end
    end
```

| Composant | Conteneur | Technologie | Port hôte | Réseau(x) |
|---|---|---|---|---|
| Frontend | `docsecure-lab-frontend-1` | Nginx 1.27 + build statique React/Vite | `127.0.0.1:13000` → `80` | `app-net` |
| Backend | `docsecure-lab-backend-1` | Python 3.12, FastAPI, Uvicorn | `127.0.0.1:18000` → `8000` | `app-net`, `db-net` |
| Base de données | `docsecure-lab-db-1` | PostgreSQL 16 | **aucun port publié** | `db-net` uniquement |
| Stockage fichiers | volume Docker `uploads` monté sur `/data/uploads` | fichiers sous nom UUID, hors racine web | — | non exposé |

Points clés :

- Tous les ports hôtes sont liés à **`127.0.0.1`** : aucun service n'est exposé sur le réseau local.
- `db-net` est déclaré `internal: true` et PostgreSQL n'a pas de `ports:` : la base n'est joignable
  que par le backend.
- Le frontend joint l'API via le proxy Nginx `/api/` → `http://backend:8000` sur `app-net`.
- Les ports hôtes 18000/13000 évitent les conflits avec d'autres projets Docker locaux (8000/3000).
- `restart: unless-stopped`, healthchecks sur les trois services, `depends_on` avec
  `condition: service_healthy` (backend attend `db`, frontend attend `backend`).
- Le backend s'exécute avec l'utilisateur non-root `app`, applique `alembic upgrade head`, exécute
  le seed idempotent puis lance Uvicorn.

## 2. Flux de données

### 2.1 Flux de référence V0 et écarts V1

1. Le navigateur charge la SPA React servie par Nginx (pages accueil, connexion, inscription,
   documents, détail/édition, profil, administration, 404).
2. **Inscription / connexion** : la SPA envoie les identifiants à `/api/auth/*` via le proxy Nginx ;
   le backend hache les mots de passe (Argon2id), applique la limitation de tentatives
   (`login_attempts`) et retourne un JWT d'accès (15 min).
3. **Requête authentifiée** : le client API ajoute `Authorization: Bearer <jeton>` (jeton stocké en
   `localStorage` pour le laboratoire). Le backend vérifie signature, algorithme `HS256`, `exp`,
   `iat`, `iss`, `aud`, l'utilisateur actif, la cohérence du rôle et l'absence du `jti` dans
   `revoked_tokens`.
4. **Documents** : CRUD `/api/documents` en `multipart/form-data` ; validation du fichier (PDF,
   TXT, PNG, JPEG, 10 Mo max, signature d'octets, stockage UUID hors public) ; contrôle de
   propriété côté backend ; `owner_id` imposé par le serveur. L'administrateur peut lire et
   télécharger tous les documents mais pas les modifier ni les supprimer.
5. **Administration** : `/api/admin/*` réservé au rôle `ADMIN` (liste des utilisateurs, rôles,
   activation, statistiques), avec interdiction d'auto-rétrogradation et d'auto-désactivation.
6. **Déconnexion** : `POST /api/auth/logout` enregistre le `jti` dans `revoked_tokens`.
7. **Seed** : le démarrage Docker exécute `python -m app.db.seed` ; la commande crée de manière
   idempotente 3 comptes fictifs et 7 documents V1 avec fichiers stockés de façon déterministe.
8. **Version vulnérable V1** : 8 faiblesses intentionnelles ciblées (`LAB-01` à `LAB-08`),
   documentées dans `docs/SECURITY_SCENARIOS.md`, sont présentes dans la branche V1.

## 3. Structure du backend

```text
backend/
├── app/
│   ├── main.py                 # FastAPI, middlewares sécurité/CORS, gestionnaires d'erreurs
│   ├── core/
│   │   ├── config.py           # Settings Pydantic (env), CORS, JWT, uploads, seed
│   │   └── security.py         # Argon2id (hash/verify)
│   ├── db/
│   │   ├── base.py             # Declarative Base + conventions de nommage
│   │   ├── session.py          # engine, SessionLocal, get_db
│   │   └── seed.py             # seed idempotent (python -m app.db.seed)
│   ├── models/
│   │   ├── user.py             # User (username unique), Role(USER, ADMIN)
│   │   ├── document.py         # Document + métadonnées fichier
│   │   ├── revoked_token.py    # RevokedToken (jti)
│   │   └── login_attempt.py    # LoginAttempt (anti-bruteforce)
│   ├── api/
│   │   ├── router.py           # APIRouter /api (auth, documents, admin)
│   │   ├── deps.py             # session/auth courante, require_admin
│   │   └── routes/             # health.py, auth.py, documents.py, admin.py
│   ├── schemas/                # auth, user, document, admin, validators (EmailAddress)
│   └── services/               # auth, token, permissions, admin, document, storage, errors
├── alembic/                    # configuration + migrations 0001 et 0002
└── tests/
    ├── unit/                   # modèles, sécurité, stockage
    └── integration/            # auth, documents, admin, seed, en-têtes/CORS (PostgreSQL isolé)
```

Couches : `api/routes` (transport HTTP et dépendances) → `services` (règles métier,
autorisations, JWT, stockage) → `models`/`db` (persistance). Les contrôles d'accès sont toujours
appliqués côté backend.

## 4. Modèle de données (migrations `0001_initial` → `0002_document_files_and_username`)

```mermaid
erDiagram
    USERS ||--o{ DOCUMENTS : "possède (owner_id)"
    USERS ||--o{ REVOKED_TOKENS : "révoque (user_id)"
    USERS {
        int id PK
        varchar email UK "254, index unique"
        varchar username UK "50, index unique"
        varchar hashed_password "255"
        user_role role "USER | ADMIN, défaut USER"
        boolean is_active "défaut true"
        timestamptz created_at
        timestamptz updated_at
    }
    DOCUMENTS {
        int id PK
        varchar title "200"
        text description "non null, défaut ''"
        varchar filename "255, nom d'affichage assaini"
        varchar content_type "100"
        int file_size ">= 0, check constraint"
        varchar file_path UK "255, nom interne UUID unique"
        int owner_id FK "ON DELETE CASCADE, index composite (owner_id, created_at)"
        timestamptz created_at
        timestamptz updated_at
    }
    REVOKED_TOKENS {
        varchar jti PK "36 (UUID)"
        int user_id FK "ON DELETE CASCADE, index"
        timestamptz expires_at "index"
        timestamptz revoked_at
    }
    LOGIN_ATTEMPTS {
        int id PK
        varchar email "254"
        varchar ip "45"
        timestamptz attempted_at
        boolean success "défaut false"
    }
```

Index composites de `login_attempts` : `(email, attempted_at)` et `(ip, attempted_at)`.
`login_attempts` n'a pas de clé étrangère vers `users` afin d'enregistrer aussi les tentatives sur
des emails inexistants.

Types PostgreSQL : `user_role` est un type ENUM natif (`USER`, `ADMIN`), supprimé au downgrade.

La migration `0002_document_files_and_username` est réversible : elle ajoute `username` (backfill
déterministe à partir de l'email et de l'id, puis suppression de `full_name`), ajoute les
métadonnées de fichiers (`description` rempli depuis `content`, `filename`, `content_type`,
`file_size`, `file_path` de forme `legacy-<id>.txt`) puis supprime `content`. Elle a été vérifiée
sur une base PostgreSQL isolée contenant des données `0001` (upgrade, downgrade, ré-upgrade) :
comptes, rôles, états d'activation et contenus sont conservés. Limite connue : les documents
legacy migrés n'ont pas de fichier physique dans le volume `uploads` (le contenu texte reste
disponible dans `description`, mais le téléchargement renvoie `404` tant qu'aucun fichier n'est
ajouté).

## 5. Configuration et secrets

- `backend/app/core/config.py` charge l'environnement via `pydantic-settings` (`extra="ignore"`).
- `DATABASE_URL` et `JWT_SECRET` (longueur minimale 32) sont **obligatoires** et sans valeur par
  défaut ; `JWT_ALGORITHM` n'accepte que `HS256`.
- `UPLOAD_DIR` (défaut `/data/uploads`), `MAX_UPLOAD_SIZE_BYTES` (défaut 10 Mo), limites de
  connexion et variables `SEED_*` (email, username, mot de passe des comptes fictifs).
- En local, les variables sont fournies par `.env` (ignoré par Git) via `env_file`/`environment`
  dans `docker-compose.yml`.
- `.env.example` ne contient que des placeholders `CHANGE_ME...`.
- Les images Docker n'embarquent pas `.env` (`.dockerignore`).

## 6. Frontend

- SPA React 19 + TypeScript construite par Vite, servie par Nginx (`server_tokens off`,
  `client_max_body_size 11m`, en-têtes de sécurité, CSP sans script inline, fallback SPA
  `try_files ... /index.html`, proxy `/api/`).
- Arborescence : `src/api/client.ts` (client API centralisé et gestion des erreurs), `src/auth/`
  (`AuthContext`, gardes de routes), `src/pages/` (accueil, connexion, inscription, documents,
  détail/édition, profil, administration, 404), `src/components/Layout.tsx`, `src/utils/`,
  `src/types/`, `src/styles/index.css`.
- Tests Vitest + React Testing Library : `App.test.tsx`, `auth.test.tsx`, `documents.test.tsx`,
  `admin.test.tsx` (16 tests).
- Le jeton JWT est stocké dans `localStorage` pour le laboratoire (choix assumé, non sûr face au
  XSS ; voir `LAB-05`). En phase de sécurisation, l'option cookies `HttpOnly`/`Secure`/`SameSite`
  + protection CSRF sera évaluée.

## 7. Contrôles de sécurité

### 7.1 Contrôles actifs dans le socle sécurisé actuel (phase 2)

- hachage Argon2id des mots de passe ;
- JWT HS256 strict (`exp`, `iat`, `iss`, `aud`, `jti`, `sub`, rôle relu en base) ;
- limitation des tentatives de connexion (`login_attempts`, `429` avec `Retry-After`) et journalisation
  des succès/échecs ;
- révocation à la déconnexion (`revoked_tokens`) vérifiée à chaque requête ;
- validation Pydantic stricte (`extra="forbid"`, listes blanches) et erreurs `422` sans réexposition
  des valeurs saisies ;
- `owner_id` et `file_path` imposés côté serveur, pas de mass assignment ;
- contrôle d'accès propriétaire/rôle dans les services, `ADMIN` lecture seule sur les documents
  d'autrui, protection contre l'auto-rétrogradation et l'auto-désactivation ;
- recherche SQL paramétrée avec échappement des jokers `%`/`_` ;
- validation des fichiers (extension, taille, signature d'octets, type déclaré), stockage UUID
  hors public, résolution anti-traversée, téléchargement authentifié avec `nosniff`/`no-store` ;
- CORS restrictif par liste blanche, sans credentials ;
- en-têtes de sécurité HTTP, CSP stricte côté API, CSP sans script inline côté Nginx ;
- gestion générique des erreurs avec `X-Request-ID`/`request_id` ;
- pas de HSTS sur HTTP local (limitation documentée).

### 7.2 Version vulnérable V1 (implémentée)

Huit faiblesses **intentionnelles et documentées** sont présentes dans la branche V1 :

| ID | Zone | Faiblesse intentionnelle (V1) |
|---|---|---|
| LAB-01 | `GET /api/documents/{id}` | Lecture d'un document d'autrui sans contrôle de propriétaire |
| LAB-02 | `PUT`/`DELETE /api/documents/{id}` | Modification/suppression du document d'autrui |
| LAB-03 | `/api/admin/*` | Contrôle de rôle manquant (utilisateur standard → admin) |
| LAB-04 | `GET /api/documents/search` | Concaténation SQL non paramétrée |
| LAB-05 | Contenu de document + rendu frontend | XSS stocké, CSP avec `unsafe-inline` |
| LAB-06 | Middleware CORS | Origines trop permissives |
| LAB-07 | Validation des JWT | Validation affaiblie (signature/`alg`/claims) |
| LAB-08 | `/actuator/*` + erreurs | Endpoints techniques exposés et erreurs détaillées |

### 7.3 Version sécurisée V2

Correction des 8 scénarios : contrôles d'accès propriétaire et rôle systématiques côté backend,
requêtes SQL paramétrées, encodage/sanitisation des sorties, CSP sans `unsafe-inline`, CORS
restrictif par liste blanche, validation stricte des JWT (algorithme autorisé, signature, `exp`,
`iss`, `aud`, révocation), suppression/protection des endpoints `/actuator/*`, gestion générique
des erreurs, journalisation des événements de sécurité.

## 8. Réseaux et persistance

- `app-net` : bridge ; frontend et backend.
- `db-net` : bridge `internal: true` ; backend et base uniquement.
- Volume nommé `docsecure-lab_pgdata` monté sur `/var/lib/postgresql/data`.
- Volume nommé `docsecure-lab_uploads` monté sur `/data/uploads` (propriétaire `app`, hors racine
  Nginx).
- `docker compose down` conserve les volumes ; `scripts/reset-lab.sh` (confirmation `RESET`) est le
  seul chemin prévu pour supprimer volontairement `pgdata`. Ne jamais utiliser `docker compose
  down -v`.

## 9. Limites d'architecture connues

- HTTP local uniquement : pas de TLS ni de HSTS (production : terminaison TLS + HSTS).
- Pas de service de secrets dédié (fichier `.env` local pour le laboratoire).
- Pas de file d'attente, de stockage objet ni de microservices : architecture volontairement simple.
- Les endpoints `/actuator/*` n'existent qu'en V1 (équivalents de laboratoire) et ne contiendront
  que des données fictives.
