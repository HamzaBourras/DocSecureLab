# API REST — DocSecure Lab

Base locale : `http://127.0.0.1:18000` (port hôte ; le conteneur écoute sur `8000`).

Documentation interactive générée automatiquement par FastAPI :

- Swagger UI : `GET /docs`
- ReDoc : `GET /redoc`
- Contrat OpenAPI JSON : `GET /openapi.json`

> **État à la fin de l'initialisation** : seul `GET /health` est implémenté. Les endpoints métier
> ci-dessous constituent le **contrat cible de la phase 2** ; ils ne sont pas encore disponibles et
> peuvent évoluer avant l'audit.

## 1. Endpoint implémenté

### `GET /health`

Vérification de santé minimale (utilisée par le healthcheck Docker). Aucune donnée sensible.

```http
GET /health HTTP/1.1
Host: 127.0.0.1:18000
```

```json
{"status": "ok"}
```

## 2. Conventions cibles (phase 2)

- Préfixe métier : `/api`.
- Format : JSON UTF-8 (`Content-Type: application/json`).
- Authentification : en-tête `Authorization: Bearer <access_token>`.
- Jeton : JWT HS256, durée de vie **15 minutes**, claims `sub` (identifiant utilisateur), `role`,
  `jti` (UUID), `iat`, `exp`, `iss` (`docsecure-api`), `aud` (`docsecure-web`).
  Pas de refresh token.
- Déconnexion : `POST /api/auth/logout` révoque le `jti` courant (`revoked_tokens`) ; toute requête
  ultérieure avec ce jeton est refusée.
- Validation stricte des entrées Pydantic (`extra="forbid"`, champs en liste blanche).
- Erreurs : réponses JSON génériques (pas de trace technique en version sécurisée). Format cible
  `{"detail": "..."}`.

## 3. Contrat cible — authentification

| Méthode | Chemin | Accès | Description |
|---|---|---|---|
| POST | `/api/auth/register` | Public | Crée un compte `USER` (rôle jamais accepté depuis le client). |
| POST | `/api/auth/login` | Public | Vérifie les identifiants, applique la limitation de tentatives et retourne un jeton d'accès. |
| POST | `/api/auth/logout` | Authentifié | Révoque le jeton courant via son `jti`. |

### `POST /api/auth/register` (cible)

Requête :

```json
{"email": "user.c@lab.test", "full_name": "Utilisateur C", "password": "..."}
```

Réponse `201` : utilisateur créé (sans mot de passe ni hachage). Le rôle est imposé à `USER`.

### `POST /api/auth/login` (cible)

Requête :

```json
{"email": "user.a@lab.test", "password": "..."}
```

Réponse `200` :

```json
{
  "access_token": "<jwt>",
  "token_type": "bearer",
  "expires_in": 900
}
```

Tentatives échouées : enregistrées dans `login_attempts` (email, IP, horodatage, succès). Au-delà de
`LOGIN_MAX_ATTEMPTS` dans la fenêtre `LOGIN_WINDOW_MINUTES`, les tentatives sont temporairement
limitées (`429`).

### `POST /api/auth/logout` (cible)

Authentifié. Enregistre le `jti` et l'expiration dans `revoked_tokens`. Réponse `204`.

## 4. Contrat cible — documents

| Méthode | Chemin | Accès | Description |
|---|---|---|---|
| GET | `/api/documents` | Authentifié | Liste les documents de l'utilisateur courant ; pour un `ADMIN`, lecture de tous les documents (lecture seule). |
| POST | `/api/documents` | Authentifié | Crée un document ; `owner_id` imposé côté serveur. |
| GET | `/api/documents/search?q=...` | Authentifié | Recherche dans les documents (cible du scénario `LAB-04`). |
| GET | `/api/documents/{id}` | Propriétaire ou `ADMIN` (lecture) | Détail d'un document (cible de `LAB-01`). |
| PUT | `/api/documents/{id}` | Propriétaire uniquement | Modifie titre/contenu (cible de `LAB-02`). |
| DELETE | `/api/documents/{id}` | Propriétaire uniquement | Supprime le document (cible de `LAB-02`). |

Champs d'un document : `id`, `title` (≤ 200 caractères), `content` (texte), `owner_id`,
`created_at`, `updated_at`.

Règles d'autorisation cibles :

- un `USER` ne lit, modifie et supprime que ses propres documents ;
- un `ADMIN` peut lire tous les documents mais **ne peut ni les modifier ni les supprimer** ;
- en version vulnérable V1, `LAB-01` (lecture d'autrui) et `LAB-02` (écriture/suppression d'autrui)
  contournent volontairement ces règles ; la version sécurisée V2 les applique intégralement.

## 5. Contrat cible — administration

Réservé au rôle `ADMIN` (contrôle backend) ; en V1, `LAB-03` permet à un `USER` d'y accéder.

| Méthode | Chemin | Description |
|---|---|---|
| GET | `/api/admin/users` | Liste des utilisateurs (sans hachage de mot de passe). |
| PATCH | `/api/admin/users/{id}/role` | Change le rôle (`USER`/`ADMIN`). |
| PATCH | `/api/admin/users/{id}/activation` | Active ou désactive un compte (`is_active`). |
| GET | `/api/admin/stats` | Statistiques globales (nombre d'utilisateurs actifs, nombre de documents). |

Un compte désactivé ne peut plus s'authentifier et ses jetons sont refusés.

## 6. Équivalents Actuator (version vulnérable uniquement)

Prévus uniquement dans la version vulnérable de laboratoire (`LAB-08`), avec des **données
fictives** et jamais de secret réel :

| Méthode | Chemin | Contenu prévu en V1 |
|---|---|---|
| GET | `/actuator/health` | État détaillé (sous-composants, informations internes). |
| GET | `/actuator/metrics` | Métriques applicatives fictives. |
| GET | `/actuator/env` | Propriétés de configuration **fictives** (placeholders). |

En version sécurisée V2 : endpoints supprimés ou protégés, `/health` minimal conservé.

## 7. Codes de statut cibles

| Code | Usage |
|---|---|
| `200` / `201` / `204` | Succès (lecture / création / suppression ou déconnexion) |
| `400` / `422` | Requête invalide / validation échouée |
| `401` | Jeton absent, invalide, expiré ou révoqué |
| `403` | Authentifié mais action non autorisée |
| `404` | Ressource inexistante (ou inaccessible, selon la politique anti-énumération) |
| `409` | Conflit (email déjà utilisé) |
| `429` | Trop de tentatives de connexion |
| `500` | Erreur interne — message générique en V2 |

## 8. Vérification actuelle

```bash
curl -fsS http://127.0.0.1:18000/health
curl -fsS http://127.0.0.1:18000/openapi.json | python -m json.tool
```

À ce stade, OpenAPI ne liste que `/health`. Les tests Schemathesis porteront sur le contrat complet
une fois les endpoints de la phase 2 implémentés.
