# Modélisation des menaces — DocSecure Lab

Méthodologie **STRIDE**, appliquée à l'architecture de DocSecure Lab. La branche de travail
actuelle est la V1 intentionnellement vulnérable (`audit/v1-vulnerable`, tag `v1.0-vulnerable`) ;
la V2 sécurisée reste à venir. Ce document décrit les menaces et les contrôles attendus. Il ne
remplace pas les preuves de la campagne Phase 4.

## 1. Périmètre et hypothèses

- **Périmètre** : application locale Docker Compose (frontend React/Nginx, backend FastAPI,
  PostgreSQL) et son cycle de développement (dépôt Git, CI, outils d'audit).
- **Acteurs** : utilisateur anonyme, utilisateur authentifié `USER`, administrateur `ADMIN`,
  attaquant local (navigateur/proxy) disposant éventuellement d'un compte `USER` légitime,
  développeur/CI.
- **Hypothèses** :
  - l'attaquant cible uniquement l'application du groupe en local ;
  - toutes les données (comptes, documents) sont fictives ;
  - TLS n'est pas déployé en local (HTTP sur `127.0.0.1`), limite documentée ;
  - le poste de développement et l'hôte Docker ne sont pas dans le périmètre de compromission.
- **Hors périmètre** : infrastructure cloud, réseau physique, sécurité du poste, fournisseur
  d'identité externe, sauvegardes.

## 2. Actifs sensibles

| Actif | Description | Confidentialité | Intégrité | Disponibilité |
|---|---|---|---|---|
| Documents | Titres et contenus des documents confidentiels | Élevée | Élevée | Moyenne |
| Identifiants | Emails, mots de passe (hachés Argon2id) | Élevée | Élevée | Moyenne |
| Jetons JWT | Access tokens et secret de signature `JWT_SECRET` | Élevée | Élevée | Moyenne |
| Comptes et rôles | Statut `is_active`, rôle `USER`/`ADMIN` | Moyenne | Élevée | Moyenne |
| Configuration | `DATABASE_URL`, variables d'environnement, secrets de seed | Élevée | Élevée | Faible |
| Journalisation | Tentatives de connexion (`login_attempts`), événements de sécurité | Moyenne | Élevée | Faible |
| Révocations | Table `revoked_tokens` | Faible | Élevée | Moyenne |
| Code et CI | Code source, workflows, configurations d'outils | Moyenne | Élevée | Moyenne |

## 3. Composants, flux et frontières de confiance

```mermaid
flowchart TB
    subgraph TB1["Frontière 1 — réseau non fiable (navigateur / attaquant local)"]
        BR["Navigateur<br/>(React SPA, localStorage)"]
        AT["Proxy d'audit<br/>Burp / ZAP / curl"]
    end
    subgraph TB2["Frontière 2 — zone applicative (app-net)"]
        NG["Nginx / frontend :80"]
        API["API FastAPI :8000"]
    end
    subgraph TB3["Frontière 3 — zone données (db-net internal)"]
        DB[("PostgreSQL :5432")]
    end
    BR -->|"HTTP :13000"| NG
    AT -->|"HTTP :13000 / :18000"| NG
    AT -->|"HTTP :18000"| API
    NG -->|"proxy /api/ :8000"| API
    API -->|"SQL paramétré / TCP 5432"| DB
    API -.->|"V1 uniquement : /actuator/*"| AT
```

### Flux principaux

| Flux | Source → Destination | Données | Menaces principales |
|---|---|---|---|
| F1 | Navigateur → Nginx | Requêtes HTTP, contenu de documents, identifiants | Injection, XSS, altération de requêtes |
| F2 | Nginx → API | Requêtes `/api/*` proxifiées, en-têtes | Contournement de contrôles, en-têtes forgés |
| F3 | API → PostgreSQL | Requêtes SQL, données utilisateurs/documents | Injection SQL, accès direct impossible (port non publié) |
| F4 | API → Navigateur | JWT, documents (HTML/JSON), erreurs | Divulgation d'informations, XSS stocké, CORS |
| F5 | Attaquant → API (`/actuator/*`) | Requêtes directes | Divulgation d'informations (V1) |
| F6 | CI / outils → Dépôt et API locale | Code, rapports, artefacts | Secrets versionnés, faux positifs, cible hors périmètre |

### Frontières de confiance

1. **Navigateur ↔ zone applicative** : toute entrée cliente est non fiable (y compris le champ
   `role`, `owner_id`, les en-têtes `Origin`, le jeton JWT).
2. **Zone applicative ↔ base de données** : la base n'est accessible que depuis `db-net`
   (`internal: true`), sans port hôte ; le backend est le seul client.
3. **Conteneurs ↔ hôte** : les ports publiés sont limités à `127.0.0.1` (18000, 13000).
4. **Dépôt local ↔ GitHub distant** (à venir) : aucun secret ne doit franchir cette frontière.

## 4. Surfaces d'attaque

| Surface | Points d'entrée | Risques |
|---|---|---|
| Authentification | `POST /api/auth/register`, `/login`, `/logout` | Bourrage d'identifiants, énumération de comptes, vol de jeton |
| Documents | `/api/documents`, `/api/documents/{id}`, `/api/documents/search` | IDOR/BOLA, escalade horizontale, injection SQL, XSS stocké |
| Administration | `/api/admin/users`, `/roles`, `/activation`, `/stats` | Escalade verticale, modification de rôles |
| Endpoints techniques | `/actuator/health`, `/actuator/metrics`, `/actuator/env` (V1) | Divulgation d'informations |
| Rendu frontend | Pages affichant titre/contenu des documents | XSS stocké, vol de jeton `localStorage` |
| Configuration HTTP | CORS, en-têtes de sécurité, messages d'erreur | Contournement navigateur, fuite d'informations |
| Contrat OpenAPI | `/openapi.json`, `/docs` | Cartographie de l'API (utile pour l'audit) |
| Chaîne Dev/CI | `.env`, workflows, dépendances | Fuite de secrets, dépendances vulnérables |

## 5. Matrice STRIDE

Légende : **V1** = comportement attendu dans la version vulnérable de laboratoire ;
**V2** = protection attendue dans la version sécurisée. Chaque scénario est détaillé dans
`docs/SECURITY_SCENARIOS.md`.

| # | Menace STRIDE | Composant / flux | Scénario de menace | Scénario(s) | Traitement V2 prévu |
|---|---|---|---|---|---|
| T1 | **S**poofing | Validation JWT (API) | Forger un jeton en exploitant une validation faible (`alg: none`, signature non vérifiée, claims non contrôlés) pour usurper un utilisateur ou un admin | `LAB-07` | Algorithme imposé HS256, signature vérifiée, `exp`/`iss`/`aud`/`sub` contrôlés, `jti` révoqué refusé, utilisateur actif vérifié |
| T2 | **S**poofing | `/api/auth/login` | Tentatives répétées de mots de passe (bruteforce) | Contrôle de base | Limitation des tentatives par email/IP (`login_attempts`), réponse générique, Argon2id |
| T3 | **T**ampering | `PUT/DELETE /api/documents/{id}` | Modifier ou supprimer le document d'un autre utilisateur | `LAB-02` | Contrôle de propriété côté service avant toute écriture ; admin en lecture seule |
| T4 | **T**ampering | `POST/PUT /api/documents`, `POST /api/auth/register` | Injecter `owner_id`, `role` ou champs non prévus (mass assignment) | Contrôle de base | Schémas Pydantic `extra="forbid"`, listes blanches, `owner_id` et rôle imposés serveur |
| T5 | **T**ampering | `GET /api/documents/search?q=` | Injection SQL pour lire ou altérer des données | `LAB-04` | Requêtes paramétrées (SQLAlchemy), aucune concaténation, validation de `q` |
| T6 | **T**ampering | Frontend rendu des documents | Injection de script persistant (XSS stocké) exécuté chez un autre utilisateur/admin | `LAB-05` | Rendu texte échappé (pas de HTML brut), sanitisation si HTML, CSP sans `unsafe-inline` |
| T7 | **R**epudiation | Journalisation | Absence de trace exploitable des connexions, échecs et actions sensibles | Contrôle de base / V2 | Journalisation UTC des événements d'authentification et des refus d'autorisation |
| T8 | **I**nformation disclosure | `GET /api/documents/{id}` | Lire le document d'un autre utilisateur via son identifiant (IDOR/BOLA) | `LAB-01` | Contrôle d'accès propriétaire (ou admin lecture seule) avant retour ; réponse `403`/`404` |
| T9 | **I**nformation disclosure | `/actuator/env`, `/actuator/metrics`, erreurs | Fuite de configuration, chemins, requêtes SQL, traces de pile | `LAB-08` | Endpoints supprimés/protégés, gestionnaire d'erreurs générique, logs internes uniquement |
| T10 | **I**nformation disclosure | CORS | Site tiers lisant des réponses authentifiées via une politique CORS trop permissive | `LAB-06` | Liste blanche d'origines issue de la configuration, méthodes/en-têtes limités, pas de wildcard avec credentials |
| T11 | **I**nformation disclosure | `localStorage` + XSS | Vol du JWT par script injecté | `LAB-05` (risque associé) | En V1 : choix documenté ; en V2 : évaluer cookies `HttpOnly`/`Secure`/`SameSite` + CSRF |
| T12 | **D**enial of service | `/api/auth/login` | Saturer les comptes ou la base par tentatives massives | Contrôle de base | Limitation par fenêtre (`LOGIN_WINDOW_MINUTES`), index sur `login_attempts` |
| T13 | **D**enial of service | API / base | Requêtes coûteuses ou volumes non bornés (recherche, création) | Phase 2 | Limites de taille Pydantic, pagination/listes bornées, pools de connexions |
| T14 | **E**levation of privilege | `/api/admin/*` | Un `USER` accède aux fonctions d'administration ou modifie son rôle | `LAB-03` | Dépendance de rôle `ADMIN` côté backend sur chaque route admin, testée systématiquement |
| T15 | **E**levation of privilege | JWT / rôles | S'auto-attribuer le rôle `ADMIN` via un jeton ou une requête forgée | `LAB-07`, `LAB-03` | Rôle relu depuis la base ou jeton infalsifiable ; validation complète du JWT ; contrôle serveur |
| T16 | **E**levation of privilege | Dépendances / CI | Introduire du code malveillant ou une dépendance compromise | Chaîne Dev | Versions verrouillées (`package-lock.json`, bornes pip), revue de PR, Semgrep, `pip-audit`/`npm audit` |

## 6. Scénarios prioritaires

| Priorité | Scénario | Justification |
|---|---|---|
| P1 | `LAB-01`, `LAB-02` (IDOR/BOLA, escalade horizontale) | Accès direct aux documents confidentiels d'autrui : impact confidentialité et intégrité maximal |
| P1 | `LAB-03` (escalade verticale) | Prise de contrôle administrative : impact global sur les comptes et les données |
| P1 | `LAB-04` (injection SQL) | Contournement complet des contrôles d'accès, lecture/altération de la base |
| P1 | `LAB-05` (XSS stocké) | Exécution de code dans le navigateur d'autres utilisateurs, vol de JWT en `localStorage` |
| P2 | `LAB-07` (validation JWT) | Usurpation d'identité ou de rôle sans mot de passe |
| P2 | `LAB-06` (CORS) | Lecture cross-origin de réponses authentifiées |
| P2 | `LAB-08` (divulgation technique) | Aide à la reconnaissance et fuite d'informations internes |
| P2 | Contrôles de base (bruteforce, mass assignment, révocation) | Éviter des vulnérabilités non documentées dans la version V1 |

Chaque scénario prioritaire fait l'objet d'une fiche complète dans
[`SECURITY_SCENARIOS.md`](SECURITY_SCENARIOS.md) et sera évalué dans la matrice ASVS
([`ASVS_MATRIX.md`](ASVS_MATRIX.md)).

## 7. Risques résiduels et limites acceptées (à ce stade)

- **HTTP local sans HSTS/TLS** : acceptable pour le laboratoire sur `127.0.0.1` ; production
  imposerait HTTPS + HSTS (`max-age` ≥ 31536000).
- **JWT en `localStorage`** : choix de laboratoire pour illustrer l'impact du XSS stocké ; à
  réévaluer en phase de sécurisation (cookies `HttpOnly` + CSRF).
- **`/docs` et `/openapi.json` exposés** : utiles à l'audit et à Schemathesis ; en production, leur
  exposition serait restreinte.
- **Absence de WAF/rate limiting réseau** : hors périmètre du projet académique.
- **Secrets en fichier `.env` local** : pas de coffre-fort de secrets ; acceptable localement, ne
  jamais commiter.
