# API REST — DocSecure Lab

Base locale : `http://127.0.0.1:18000` (port hôte ; le conteneur écoute sur `8000`). Le frontend
Nginx expose la même API sous `http://127.0.0.1:13000/api/`.

Documentation interactive générée par FastAPI :

- Swagger UI : `GET /docs`
- ReDoc : `GET /redoc`
- Contrat OpenAPI JSON : `GET /openapi.json`

> **Positionnement documentaire :** ce fichier décrit le contrat métier et le socle V0. Sur la
> branche V1 actuelle, les écarts intentionnels de `LAB-01` à `LAB-08` s'appliquent aux routes
> indiquées dans `docs/SECURITY_SCENARIOS.md` et `docs/lab/V1_VULNERABILITY_PLAN.md`. Les résultats
> d'audit doivent être établis à partir du code et de preuves collectées, pas de ce contrat seul.

## 1. Convention et sécurité générales

- Préfixe métier : `/api`.
- Format : JSON UTF-8 (`Content-Type: application/json`), sauf les créations/mises à jour de
  documents qui utilisent `multipart/form-data` et le téléchargement qui renvoie le fichier binaire.
- Authentification : en-tête `Authorization: Bearer <access_token>`.
- Jeton : JWT **HS256**, durée de vie **15 minutes**, claims `sub` (identifiant utilisateur), `role`,
  `jti` (UUID), `iat`, `exp`, `iss` (`docsecure-api`), `aud` (`docsecure-web`). Pas de refresh token.
- Validation JWT stricte : signature, algorithme `HS256` uniquement, `exp`, `iat`, `iss`, `aud`,
  `jti`/`sub`/`role` valides ; l'utilisateur est relu en base (compte actif et rôle cohérent avec le
  jeton) et le `jti` ne doit pas figurer dans `revoked_tokens`.
- Déconnexion : `POST /api/auth/logout` révoque le `jti` courant dans `revoked_tokens`.
- Validation d'entrée : schémas Pydantic stricts (`extra="forbid"`, champs en liste blanche) ; les
  erreurs `422` renvoient uniquement `loc` et un message générique, jamais la valeur saisie.
- Erreurs : réponses JSON `{"detail": "..."}` (ou liste d'objets `{loc, msg}` pour `422`). Les
  erreurs internes renvoient `500` avec un message générique et un `request_id` de corrélation.
- En-têtes de sécurité : `X-Request-ID`, `X-Content-Type-Options: nosniff`,
  `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer` ; sur `/api` et `/health`,
  `Content-Security-Policy: default-src 'none'; frame-ancestors 'none'` et `Cache-Control: no-store`.
- CORS : origines limitées à `CORS_ORIGINS` (par défaut `http://localhost:13000` et
  `http://127.0.0.1:13000` en local), méthodes `GET, POST, PUT, PATCH, DELETE, OPTIONS`, en-têtes
  `Authorization, Content-Type`, `allow_credentials=False`.
- Pas de HSTS en HTTP local (limitation documentée ; production en HTTPS à prévoir).

## 2. Endpoint de santé

### `GET /health`

Vérification de santé minimale (healthcheck Docker), sans donnée sensible.

```json
{"status": "ok"}
```

## 3. Authentification et profil

| Méthode | Chemin | Accès | Description |
|---|---|---|---|
| POST | `/api/auth/register` | Public | Crée un compte `USER` (rôle jamais accepté depuis le client). |
| POST | `/api/auth/login` | Public | Vérifie les identifiants, applique la limitation de tentatives et retourne un jeton. |
| POST | `/api/auth/logout` | Authentifié | Révoque le jeton courant via son `jti` (`204`). |
| GET | `/api/auth/me` | Authentifié | Profil public de l'utilisateur connecté. |
| PATCH | `/api/auth/me` | Authentifié | Modifie `username` et/ou `email`. |

### `POST /api/auth/register`

Requête (`role`, `is_active`, etc. interdits → `422`) :

```json
{"email": "user.c@lab.test", "username": "user_c", "password": "mot-de-passe-de-12-caracteres-min"}
```

Règles : email normalisé en minuscules et validé ; `username` de 3 à 50 caractères
(`A-Za-z0-9_.-`) ; mot de passe de 12 à 128 caractères. Réponse `201` (`UserRead`) :

```json
{
  "id": 4,
  "username": "user_c",
  "email": "user.c@lab.test",
  "role": "USER",
  "is_active": true,
  "created_at": "2026-12-28T10:00:00Z",
  "updated_at": "2026-12-28T10:00:00Z"
}
```

Conflits : email ou `username` déjà utilisé → `409`.

### `POST /api/auth/login`

```json
{"email": "user.a@lab.test", "password": "..."}
```

Réponse `200` :

```json
{"access_token": "<jwt>", "token_type": "bearer", "expires_in": 900}
```

Les tentatives (succès et échecs) sont enregistrées dans `login_attempts`. Au-delà de
`LOGIN_MAX_ATTEMPTS` échecs sur la fenêtre `LOGIN_WINDOW_MINUTES`, la réponse est `429` avec
`Retry-After`. Les échecs renvoient un message générique identique (email inconnu, mauvais mot de
passe ou compte désactivé).

### `POST /api/auth/logout`

Authentifié. Enregistre le `jti` et l'expiration dans `revoked_tokens`. Réponse `204`. Toute
réutilisation ultérieure du jeton renvoie `401`.

### `PATCH /api/auth/me`

Champs optionnels `username` et/ou `email` (aucun autre champ). Un doublon renvoie `409`, un champ
inconnu `422`. Le jeton courant reste valide pour le même compte.

## 4. Documents

| Méthode | Chemin | Accès | Description |
|---|---|---|---|
| GET | `/api/documents?limit=100&offset=0` | Authentifié | Liste les documents de l'utilisateur ; un `ADMIN` voit tous les documents (lecture seule). |
| POST | `/api/documents` | Authentifié | Crée un document avec fichier obligatoire ; `owner_id` imposé par le serveur. |
| GET | `/api/documents/search?q=...&limit=100&offset=0` | Authentifié | Recherche paramétrée dans `title` et `description` (échappe `%`, `_` et `\`). |
| GET | `/api/documents/{id}` | Propriétaire ou `ADMIN` | Métadonnées d'un document. |
| PUT | `/api/documents/{id}` | Propriétaire uniquement | Modifie `title`/`description` et remplace optionnellement le fichier. |
| DELETE | `/api/documents/{id}` | Propriétaire uniquement | Supprime le document et son fichier stocké (`204`). |
| GET | `/api/documents/{id}/download` | Propriétaire ou `ADMIN` | Télécharge le fichier via une route authentifiée. |

Champs d'un document (`DocumentRead`) : `id`, `title` (≤ 200), `description` (≤ 2000),
`filename`, `content_type`, `file_size`, `owner_id`, `created_at`, `updated_at`. Le chemin interne
`file_path` n'est jamais exposé.

### Créer un document (`POST /api/documents`)

`multipart/form-data` :

- `title` (obligatoire, 1 à 200 caractères après suppression des espaces de début/fin) ;
- `description` (optionnelle, ≤ 2000 caractères) ;
- `file` (obligatoire) : PDF, TXT, PNG ou JPEG, **10 Mo maximum** (configurable via
  `MAX_UPLOAD_SIZE_BYTES`).

Contrôles du fichier : nom nettoyé (sans chemin ni caractère de contrôle), extension autorisée,
taille > 0 et ≤ 10 Mo, type MIME réel détecté par signature d'octets cohérent avec l'extension et
avec le type déclaré, stockage hors répertoire public sous un nom UUID atomique. Erreurs : `400`
fichier vide, `413` trop volumineux, `415` format/contenu non autorisé, `422` champ manquant ou
invalide (`owner_id`/`file_path` fournis dans le formulaire sont ignorés).

### Mettre à jour un document (`PUT /api/documents/{id}`)

`multipart/form-data` avec au moins un des champs `title`, `description` ou `file`. Le fichier est
optionnel ; s'il est fourni, il remplace l'ancien (mêmes contrôles) et l'ancien fichier est
supprimé après commit. Un `USER` non propriétaire ou un `ADMIN` sur le document d'autrui reçoit
`403`.

### Téléchargement (`GET /api/documents/{id}/download`)

Réponse binaire (`Content-Disposition: attachment; filename="..."`) avec
`X-Content-Type-Options: nosniff` et `Cache-Control: no-store`. `403` pour un autre utilisateur,
`404` si le document ou le fichier est absent/introuvable.

### Règles d'autorisation

- un `USER` ne lit, modifie, télécharge et supprime que ses propres documents ;
- un `ADMIN` peut lister, lire et télécharger tous les documents mais **ne peut ni les modifier ni
  les supprimer** ;
- un document inexistant renvoie `404` ; un accès à un document existant d'autrui renvoie `403`.

## 5. Administration

Réservé au rôle `ADMIN` (contrôle backend dans le routeur et le service). Un jeton anonyme reçoit
`401`, un `USER` `403`.

| Méthode | Chemin | Description |
|---|---|---|
| GET | `/api/admin/users` | Liste des utilisateurs (`UserRead`, sans hachage ni mot de passe). |
| PATCH | `/api/admin/users/{id}/role` | Change le rôle (`{"role": "USER" \| "ADMIN"}`). |
| PATCH | `/api/admin/users/{id}/activation` | Active ou désactive un compte (`{"is_active": true \| false}`). |
| GET | `/api/admin/stats` | Statistiques globales (`total_users`, `active_users`, `admin_users`, `total_documents`). |

Règles métier :

- un `ADMIN` ne peut pas modifier son propre rôle (`400`) ni désactiver son propre compte (`400`) ;
- un utilisateur désactivé ne peut plus s'authentifier et ses jetons existants sont refusés (`401`) ;
- un changement de rôle invalide les jetons émis avec l'ancien rôle (vérification du rôle en base) ;
- cible inconnue → `404` ; champ inconnu ou rôle invalide → `422`.

## 6. Endpoints non présents dans le socle sécurisé actuel

Les équivalents `/actuator/*` (`LAB-08`) ne sont pas implémentés dans ce socle sécurisé. Ils sont
prévus uniquement pour la version vulnérable de laboratoire (V1), avec des données fictives.

## 7. Codes de statut

| Code | Usage |
|---|---|
| `200` / `201` / `204` | Succès (lecture / création / suppression ou déconnexion) |
| `400` | Requête invalide (fichier vide, auto-modification de rôle/activation, préflight CORS refusé) |
| `401` | Jeton absent, invalide, expiré, révoqué ou compte désactivé |
| `403` | Authentifié mais action non autorisée |
| `404` | Ressource inexistante |
| `409` | Conflit (email/username déjà utilisé) |
| `413` | Fichier trop volumineux |
| `415` | Type de fichier non autorisé ou contenu incohérent |
| `422` | Validation échouée |
| `429` | Trop de tentatives de connexion (`Retry-After`) |
| `500` | Erreur interne — message générique + `request_id` |

## 8. Vérification

```bash
curl -fsS http://127.0.0.1:18000/health
curl -fsS http://127.0.0.1:18000/openapi.json | python -m json.tool
```

Le contrat OpenAPI liste l'ensemble des routes `/api/auth/*`, `/api/documents*`, `/api/admin/*` et
`/health`. Les tests d'intégration associés se trouvent dans `backend/tests/integration/`.
