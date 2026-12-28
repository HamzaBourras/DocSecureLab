# Architecture applicative — DocSecure Lab

> Phase d'initialisation : l'architecture cible est décrite ici ; seuls le squelette FastAPI
> (`/health`), le squelette React, la base migrée et la pile Docker sont effectivement en place.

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

Points clés :

- Tous les ports hôtes sont liés à **`127.0.0.1`** : aucun service n'est exposé sur le réseau local.
- `db-net` est déclaré `internal: true` et PostgreSQL n'a pas de `ports:` : la base n'est joignable
  que par le backend.
- Le frontend joint l'API via le proxy Nginx `/api/` → `http://backend:8000` sur `app-net`.
- Les ports hôtes 18000/13000 évitent les conflits avec d'autres projets Docker locaux (8000/3000).
- `restart: unless-stopped`, healthchecks sur les trois services, `depends_on` avec
  `condition: service_healthy` (backend attend `db`, frontend attend `backend`).
- Le backend s'exécute avec l'utilisateur non-root `app` et applique `alembic upgrade head` avant
  de lancer Uvicorn.

## 2. Flux de données

### 2.1 Flux actuel (initialisation)

1. Le navigateur charge la SPA React servie par Nginx.
2. La SPA affiche la page d'accueil (« squelette »).
3. La sonde de santé Docker appelle `GET /health` sur le backend (interne au conteneur).
4. Le backend expose `/health` et `/openapi.json` (contrat généré par FastAPI).

### 2.2 Flux cible (phase 2 — à implémenter)

1. **Inscription / connexion** : le navigateur envoie les identifiants à `/api/auth/*` via Nginx ;
   le backend vérifie le mot de passe (Argon2id), applique la limitation de tentatives
   (`login_attempts`) et retourne un JWT d'accès (15 min).
2. **Requête authentifiée** : le frontend ajoute `Authorization: Bearer <jeton>` (jeton stocké en
   `localStorage` pour le lab). Le backend vérifie signature, algorithme, `exp`, `iss`, `aud`,
   l'utilisateur actif et l'absence du `jti` dans `revoked_tokens`.
3. **Documents** : CRUD `/api/documents` avec contrôle de propriété côté backend ; `owner_id`
   imposé par le serveur. L'administrateur peut lire tous les documents (lecture seule).
4. **Administration** : `/api/admin/*` réservé au rôle `ADMIN` (liste/utilisateurs, rôles,
   activation, statistiques).
5. **Déconnexion** : `POST /api/auth/logout` enregistre le `jti` dans `revoked_tokens`.
6. **Version vulnérable V1** : 8 faiblesses intentionnelles ciblées (`LAB-01` à `LAB-08`),
   documentées dans `docs/SECURITY_SCENARIOS.md`.

## 3. Structure du backend

```text
backend/
├── app/
│   ├── main.py                 # FastAPI app, routers, (middlewares de sécurité en phase 2)
│   ├── core/config.py          # Settings Pydantic (env), CORS, JWT, limites de connexion, seed
│   ├── db/
│   │   ├── base.py             # Declarative Base + conventions de nommage
│   │   └── session.py          # engine, SessionLocal, get_db
│   ├── models/
│   │   ├── user.py             # User, Role(USER, ADMIN)
│   │   ├── document.py         # Document
│   │   ├── revoked_token.py    # RevokedToken (jti)
│   │   └── login_attempt.py    # LoginAttempt (anti-bruteforce)
│   ├── api/
│   │   ├── router.py           # APIRouter /api (routeurs métier à venir)
│   │   └── routes/health.py    # GET /health
│   ├── schemas/                # (vide) schémas Pydantic de requête/réponse
│   └── services/               # (vide) logique métier, sécurité, accès données
├── alembic/                    # configuration + migration 0001_initial
└── tests/
    ├── unit/test_models.py     # vérifie l'enregistrement des 4 tables
    └── integration/            # (à venir)
```

Couches cibles : `api/routes` (transport HTTP et dépendances) → `services` (règles métier,
autorisations, JWT) → `models`/`db` (persistance). Les contrôles d'accès sont toujours appliqués
côté backend.

## 4. Modèle de données (migration `0001_initial`)

```mermaid
erDiagram
    USERS ||--o{ DOCUMENTS : "possède (owner_id)"
    USERS ||--o{ REVOKED_TOKENS : "révoque (user_id)"
    USERS {
        int id PK
        varchar email UK "254, index unique"
        varchar full_name "120"
        varchar hashed_password "255"
        user_role role "USER | ADMIN, défaut USER"
        boolean is_active "défaut true"
        timestamptz created_at
        timestamptz updated_at
    }
    DOCUMENTS {
        int id PK
        varchar title "200"
        text content
        int owner_id FK "ON DELETE CASCADE, index"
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

## 5. Configuration et secrets

- `backend/app/core/config.py` charge l'environnement via `pydantic-settings` (`extra="ignore"`).
- `DATABASE_URL` et `JWT_SECRET` (longueur minimale 32) sont **obligatoires** et sans valeur par
  défaut ; les mots de passe de seed sont optionnels et lus depuis l'environnement.
- En local, les variables sont fournies par `.env` (ignoré par Git) via `env_file`/`environment`
  dans `docker-compose.yml`.
- `.env.example` ne contient que des placeholders `CHANGE_ME...`.
- Les images Docker n'embarquent pas `.env` (`.dockerignore`).

## 6. Frontend

- SPA React 19 + TypeScript construite par Vite, servie par Nginx (`server_tokens off`,
  fallback SPA `try_files ... /index.html`, proxy `/api/`).
- Arborescence : `src/main.tsx`, `src/App.tsx` (routes), `src/components/Layout.tsx`,
  `src/pages/HomePage.tsx`, `src/styles/index.css`, test `src/__tests__/App.test.tsx`.
- En phase 2 : pages connexion/inscription, liste et détail des documents, administration.
- Le jeton JWT sera stocké dans `localStorage` pour le laboratoire (choix assumé, non sûr face au
  XSS ; voir `LAB-05`). En phase de sécurisation, l'option cookies `HttpOnly`/`Secure`/`SameSite`
  + protection CSRF sera évaluée.

## 7. Contrôles de sécurité prévus

### 7.1 Version vulnérable V1 (laboratoire)

Huit faiblesses **intentionnelles et documentées** :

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

### 7.2 Contrôles de base actifs dès V1 (hors scénarios)

- Argon2id pour les mots de passe ;
- limitation des tentatives de connexion (`login_attempts`) ;
- révocation à la déconnexion (`revoked_tokens`) vérifiée à chaque requête ;
- validation Pydantic stricte (`extra="forbid"`, listes blanches) ;
- `owner_id` imposé côté serveur, pas de mass assignment ;
- liste des documents filtrée par propriétaire (hors API admin lecture seule) ;
- en-têtes de sécurité HTTP de base (hors CSP `unsafe-inline`, volontaire pour LAB-05) ;
- pas de HSTS sur HTTP local (limitation documentée).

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
- `docker compose down` conserve le volume ; `scripts/reset-lab.sh` (confirmation `RESET`) est le
  seul chemin prévu pour le supprimer volontairement.

## 9. Limites d'architecture connues

- HTTP local uniquement : pas de TLS ni de HSTS (production : terminaison TLS + HSTS).
- Pas de service de secrets dédié (fichier `.env` local pour le laboratoire).
- Pas de file d'attente, de stockage objet ni de microservices : architecture volontairement simple.
- Les endpoints `/actuator/*` n'existent qu'en V1 (équivalents de laboratoire) et ne contiendront
  que des données fictives.
