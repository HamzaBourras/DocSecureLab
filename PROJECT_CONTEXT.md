# Contexte du projet — DocSecure Lab

## 1. Cadrage académique

- **Module** : Sécurité des applications.
- **Formation** : Master Systèmes Distribués et Intelligence Artificielle (SDIA) / cycle ingénieur
  Informatique et Confiance Numérique, ENSET Mohammedia, Université Hassan II de Casablanca.
- **Sujet** : `Projet1_CCN_SDIA.pdf` — « Audit offensif et sécurisation d'une application Web et
  de ses API REST ».
- **Modalité** : travail en groupe, évaluation individuelle ; chaque membre doit pouvoir expliquer
  les mécanismes de sécurité et démontrer les scénarios.
- **Domaine** : Application Security et Secure Software Development.

Le sujet impose notamment : une application Web fonctionnelle et documentée, une authentification
JWT, deux rôles (`USER`, `ADMIN`), une modélisation des menaces, au moins cinq scénarios de tests
offensifs, un audit Burp Suite, un DAST ZAP, un SAST Semgrep, des tests d'API Schemathesis, une
vérification OWASP ASVS, au moins trois mécanismes de protection vérifiés et une comparaison
avant/après sécurisation.

## 2. Application choisie

**DocSecure Lab** : gestion de **documents confidentiels**. Chaque utilisateur authentifié crée,
consulte, modifie et supprime ses propres documents. Un administrateur peut lire tous les documents
(sans pouvoir les modifier ni les supprimer), gérer les comptes (rôles, activation/désactivation) et
consulter des statistiques globales.

Le domaine reste volontairement simple : il sert de support à l'expérimentation des vulnérabilités
et des protections, pas à produire une interface complexe.

## 3. Périmètre de la phase actuelle (initialisation I.1–I.6)

**Inclus :**

- I.1 : initialisation Git, `.gitignore`, `.env.example` (placeholders uniquement).
- I.2 : squelette backend FastAPI, configuration, session SQLAlchemy, modèles ORM, migration
  Alembic initiale, endpoint `/health`, test unitaire des modèles.
- I.3 : squelette frontend React + TypeScript + Vite, Nginx, test Vitest, configuration ESLint.
- I.4 : `docker-compose.yml` (PostgreSQL, backend, frontend), healthchecks, réseaux séparés,
  volume persistant `pgdata`, ports liés à `127.0.0.1`.
- I.5 : workflows GitHub Actions, règles Semgrep, script Schemathesis, procédure ZAP, scripts
  `reset-lab.sh` et `security-checks.sh`, dossiers de preuves.
- I.6 : documentation initiale (README, architecture, API, menaces STRIDE, 8 scénarios, matrice
  ASVS, modèle de rapport d'audit).

**Explicitement exclu de cette phase :**

- fonctionnalités métier (auth, CRUD documents, admin, seed) ;
- vulnérabilités intentionnelles (elles sont seulement **documentées** comme planifiées) ;
- corrections de sécurité ;
- exécution des audits offensifs (Burp, ZAP) et production de résultats d'audit.

Toute affirmation de test dans la documentation correspond à un test réellement exécuté. Les
résultats non encore obtenus sont marqués « à compléter ».

## 4. Décisions techniques et de sécurité

| Sujet | Décision |
|---|---|
| Stack backend | Python 3.12, FastAPI, SQLAlchemy 2.x synchrone, psycopg 3, Pydantic v2, Alembic |
| Stack frontend | React 19, TypeScript, Vite, Vitest + React Testing Library, Nginx en production |
| Base de données | PostgreSQL 16, volume nommé `pgdata` (jamais supprimé automatiquement) |
| Écart avec le sujet | Le PDF cite Spring Boot/Java ; le groupe utilise Python/FastAPI. Écart assumé et à valider avec l'enseignant. |
| Hachage des mots de passe | Argon2id (`argon2-cffi`), actif dès la version vulnérable V1 |
| JWT | HS256, access token de 15 minutes, claims `sub`, `role`, `jti`, `iat`, `exp`, `iss`, `aud` ; `jti` = UUID ; pas de refresh token |
| Déconnexion | `POST /api/auth/logout` insère le `jti` dans `revoked_tokens` ; la révocation est vérifiée à chaque requête authentifiée ; pas de `token_version` |
| Rôles | `USER` et `ADMIN` |
| Permissions `ADMIN` | Lire tous les documents (lecture seule), lister/consulter les utilisateurs, changer les rôles, activer/désactiver les comptes, consulter les statistiques globales ; ne peut pas modifier/supprimer les documents d'autrui ; contrôles appliqués côté backend |
| Comptes de test | `user.a@lab.test`, `user.b@lab.test`, `admin@lab.test` ; mots de passe fournis par les variables `SEED_USER_A_PASSWORD`, `SEED_USER_B_PASSWORD`, `SEED_ADMIN_PASSWORD` ; seed explicite via `python -m app.db.seed` (pas de seed automatique au démarrage) |
| Secrets locaux | `.env` ignoré par Git, généré localement à partir de `.env.example` |
| Jeton côté frontend | Stocké dans `localStorage` et envoyé via `Authorization: Bearer` pour le laboratoire ; documenté comme non protégé contre le XSS ; alternative cookies `HttpOnly`/`Secure`/`SameSite` + CSRF à évaluer en phase de sécurisation |
| Ports hôtes | `127.0.0.1:18000` (API) et `127.0.0.1:13000` (frontend) ; ports internes 8000 et 80 |
| Données | Strictement fictives ; aucun secret réel dans le dépôt, les rapports ou les preuves |
| CI | Workflows préparés localement ; aucun dépôt GitHub distant configuré à ce jour ; ne jamais prétendre que la CI GitHub a tourné |

## 5. Stratégie de laboratoire : V1 vulnérable puis V2 sécurisée

Le projet suit deux versions du même code :

- **V1 — version vulnérable de laboratoire** (étiquette prévue `v1.0.0-audit-vulnerable`) :
  elle contient exactement **8 scénarios vulnérables** documentés dans
  `docs/SECURITY_SCENARIOS.md` (`LAB-01` à `LAB-08`).
- **V2 — version sécurisée** (étiquette prévue `v2.0.0-secure`) : les 8 vulnérabilités sont
  corrigées et les protections sont vérifiées (avant/après).

### Les 8 scénarios vulnérables (V1)

| ID | Scénario | Catégorie principale |
|---|---|---|
| LAB-01 | IDOR / BOLA en lecture | Contrôle d'accès |
| LAB-02 | Escalade horizontale (modification/suppression du document d'autrui) | Contrôle d'accès |
| LAB-03 | Escalade verticale / accès aux endpoints d'administration | Contrôle d'accès |
| LAB-04 | Injection SQL (recherche de documents) | Injection |
| LAB-05 | XSS stocké (contenu de document) | Injection / Frontend |
| LAB-06 | Mauvaise configuration CORS | Configuration |
| LAB-07 | Faiblesses de validation JWT | Authentification / jetons |
| LAB-08 | Divulgation d'informations techniques (`/actuator/*`, erreurs détaillées) | Configuration |

### Contrôles de base actifs dès V1 (hors des 8 scénarios)

Pour éviter des vulnérabilités non documentées, les contrôles suivants sont prévus dès la version
vulnérable V1 (à implémenter en phase 2) :

- hachage Argon2id des mots de passe ;
- limitation des tentatives de connexion (`login_attempts`, seuil et fenêtre configurables) ;
- révocation des jetons à la déconnexion (`revoked_tokens`) ;
- schémas Pydantic stricts (`extra="forbid"`, listes blanches de champs) ;
- `owner_id` imposé côté serveur (pas de mass assignment) ;
- liste des documents filtrée par propriétaire pour un `USER` ;
- en-têtes HTTP de sécurité (la CSP utilise `unsafe-inline`, choix documenté et lié à `LAB-05`) ;
- pas de HSTS sur HTTP local (limitation documentée, production en HTTPS à prévoir).

Les détail des exigences sont dans `docs/SECURITY_SCENARIOS.md` et `docs/ASVS_MATRIX.md`.

## 6. Outillage et politique d'audit

- **Burp Suite Community** : tests manuels locaux (proxy, interception, modification de requêtes,
  contrôle d'accès). Preuves assainies dans `docs/evidence/burp/`.
- **OWASP ZAP** : analyses passive et active locale (`security/zap/README.md`). Preuves dans
  `docs/evidence/zap/`.
- **Semgrep** : SAST Python via `security/semgrep/semgrep.yml` + `p/python`. En phase audit, job
  **non bloquant** avec artefact SARIF ; en phase sécurisée, **bloquant** (`SEMGREP_ENFORCE=true`),
  sans contournement global, seules des exceptions justifiées et documentées sont tolérées.
- **Schemathesis** : job dédié optionnel (`workflow_dispatch`) et exécution locale via
  `security/schemathesis/run-schemathesis.sh`.
- **OWASP ASVS 5.0** : au moins 8 exigences sélectionnées, rattachées à un mécanisme et à une
  procédure de vérification (`docs/ASVS_MATRIX.md`).
- **Règle d'or** : un résultat d'outil n'est **pas** automatiquement une vulnérabilité confirmée ;
  chaque alerte est vérifiée manuellement et classée (confirmée / faux positif).

## 7. Gouvernance Git

- `main` : version stable.
- `develop` : intégration.
- Branches : `feat/*`, `test/*`, `fix/*`.
- Commits de la phase d'initialisation sur `develop` (le commit initial I.1 est sur `main`).
- Aucun secret, `.env`, base locale, clé ou jeton dans l'historique.
- Remote GitHub et protections de branches : à configurer (procédure dans le README).

## 8. Risques et limites connues à ce stade

1. Validation de l'écart de stack (FastAPI vs Spring Boot) par l'enseignant.
2. Les 8 vulnérabilités ne sont pas encore implémentées : la documentation décrit le comportement
   attendu, pas un résultat observé.
3. Les tests offensifs et la matrice ASVS ne contiennent aucun résultat réel à ce jour.
4. La CI n'a pas été exécutée sur GitHub ; seules des validations locales ont été faites.
5. HSTS, CSP `unsafe-inline`, JWT en `localStorage` : limites documentées à traiter ou justifier en
   phase de sécurisation.
6. Aucun mécanisme de rotation des secrets n'est en place pour le laboratoire local.
