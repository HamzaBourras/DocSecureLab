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

## 3. Périmètre de la phase actuelle (Phase 3 : préparation du rapport et de l'audit)

**Initialisation I.1–I.6 terminée** : dépôt Git, squelette FastAPI/React/PostgreSQL, Docker Compose,
CI, outillage sécurité et documentation de cadrage.

**Phase 2 — socle sécurisé fonctionnel V0 (branche `main`, commit `e58b2a5`) — validation locale
complète, CI Frontend GitHub en attente de réexécution après push de la correction :**

- **P2.1** : modèles `User` (`username` unique remplace `full_name`) et `Document` (`description`
  + métadonnées `filename`, `content_type`, `file_size`, `file_path`), migration Alembic `0002`
  réversible vérifiée sur données `0001`.
- **P2.2** : sécurité Argon2id, JWT HS256 strict (`exp`, `iat`, `iss`, `aud`, `jti`, `sub`),
  inscription, connexion avec limitation `login_attempts`, déconnexion avec `revoked_tokens`,
  profil (`GET`/`PATCH /api/auth/me`).
- **P2.3** : permissions propriétaire/rôle, routes `/api/admin/*` réservées `ADMIN`, gestion des
  rôles/activation avec protections contre l'auto-rétrogradation et l'auto-désactivation,
  statistiques, gestion d'erreurs génériques.
- **P2.4** : CRUD documentaire avec fichier obligatoire à la création et optionnel au `PUT`
  (PDF/TXT/PNG/JPEG, 10 Mo max, validation signature/type/extension, stockage UUID hors public via
  volume `uploads`), recherche paramétrée, téléchargement authentifié, `ADMIN` lecture seule sur les
  documents d'autrui.
- **P2.5** : interface React complète (accueil, connexion, inscription, documents avec recherche,
  création, détail, édition, remplacement de fichier, téléchargement, suppression, profil,
  administration, 404, états chargement/erreurs/confirmations, responsive) et 16 tests Vitest/RTL.
- **P2.6** : seed idempotent automatique au démarrage Docker et relançable via `python -m app.db.seed` (3 comptes, 5 documents fictifs, UUID5 stable,
  refus des mots de passe absents/placeholders/trop courts).
- **P2.7** : tests unitaires et d'intégration (44 tests backend au total), validation migration et
  seed sur base isolée, validation Docker Compose locale, smoke test API/frontend, mise à jour de
  la documentation et workflows `Backend CI` / `Integration CI` exécutés avec succès sur GitHub
  Actions ; le `Frontend CI` a échoué sur le mock de téléchargement sous Node 22, corrigé
  localement en attente de push et de réexécution.

**Phase 2 — V1 intentionnellement vulnérable (branche `audit/v1-vulnerable`, tag
`v1.0-vulnerable`) — terminée et validée localement :**

- Les **8 vulnérabilités `LAB-01` à `LAB-08`** sont implémentées dans des commits dédiés
  (`feat(v1): introduce LAB-0X vulnerability`) poussés sur `origin/audit/v1-vulnerable`.
- Seed V1 enrichi : 3 comptes et **7 documents fictifs** (TXT, PDF, PNG, JPEG) ; script
  `scripts/seed-lab.sh` ; données décrites dans `docs/lab/V1_TEST_DATA.md`.
- Tests V1 dédiés : `backend/tests/integration/test_v1_lab.py` (marqueur `pytest.mark.v1_lab`) et
  `frontend/src/__tests__/v1_lab05.test.tsx` ; tests de conformité V0 adaptés explicitement
  avec commentaire `V1 LAB-XX` (aucune suppression silencieuse).
- Validation réelle locale (stack Docker Compose reconstruite sans suppression de volumes, seed
  idempotent, campagne live sur `127.0.0.1:18000`/`13000`, PostgreSQL isolé) : **8/8 vulnérabilités
  CONFIRMED**, **51 tests backend** et **19 tests frontend** passent, Ruff/mypy/ESLint/TypeScript/
  build Vite OK — résultats détaillés dans `docs/lab/V1_VALIDATION_REPORT.md`.
- Documentation V1 : `docs/lab/V1_VULNERABILITY_PLAN.md`, `docs/lab/V1_TEST_DATA.md`,
  `docs/lab/V1_VALIDATION_REPORT.md`, `docs/lab/V1_SETUP.md`.

**Explicitement exclu de cette phase (à venir) :**

- audits offensifs Burp/ZAP/Semgrep/Schemathesis sur l'application V1 complète et production des
  preuves d'audit (Phase 4) ;
- corrections V2 et comparaison avant/après des Phases 5 et 6 (branche/tag `v2.0.0-secure`).

Toute affirmation de test dans la documentation correspond à un test réellement exécuté. Les
résultats non encore obtenus sont marqués « à compléter ».

## 4. Décisions techniques et de sécurité

| Sujet | Décision |
|---|---|
| Stack backend | Python 3.12, FastAPI, SQLAlchemy 2.x synchrone, psycopg 3, Pydantic v2, Alembic |
| Stack frontend | React 19, TypeScript, Vite, Vitest + React Testing Library, Nginx en production |
| Base de données | PostgreSQL 16, volume nommé `pgdata` (jamais supprimé automatiquement) |
| Écart avec le sujet | Le PDF cite Spring Boot/Java ; le groupe utilise Python/FastAPI. Écart assumé et à valider avec l'enseignant. |
| Hachage des mots de passe | Argon2id (`argon2-cffi`), actif dès le socle sécurisé actuel et conservé en V1 |
| JWT | **V0/V2** : HS256 uniquement, access token de 15 minutes, claims `sub`, `role`, `jti`, `iat`, `exp`, `iss`, `aud` ; `jti` = UUID ; pas de refresh token ; algorithme imposé par configuration (`Literal["HS256"]`). **V1 (LAB-07)** : signature, algorithme, `exp`/`iat`, `iss` et `aud` ne sont volontairement plus vérifiés ; les contrôles structurels des claims, la révocation et la cohérence de rôle en base restent actifs |
| Déconnexion | `POST /api/auth/logout` insère le `jti` dans `revoked_tokens` ; la révocation est vérifiée à chaque requête authentifiée ; pas de `token_version` |
| Rôles | `USER` et `ADMIN` |
| Identité utilisateur | `User.username` unique remplace `full_name` ; email unique normalisé en minuscules (type `EmailAddress` acceptant les domaines réservés `.test` avec `test_environment=True`) |
| Documents | `title`, `description`, `filename`, `content_type`, `file_size`, `file_path` interne UUID (jamais exposé), `owner_id` imposé serveur ; fichier obligatoire à la création, optionnel au `PUT` ; formats PDF/TXT/PNG/JPEG ; 10 Mo max |
| Stockage fichiers | Volume Docker nommé `uploads` monté sur `/data/uploads` (non public), écriture atomique, nom UUID, résolution anti-traversée |
| Validation | Schémas Pydantic stricts `extra="forbid"` ; erreurs de validation renvoyées sans réexposer les valeurs saisies |
| Permissions `ADMIN` | Lire et télécharger tous les documents (lecture seule), lister/consulter les utilisateurs, changer les rôles, activer/désactiver les comptes, consulter les statistiques globales ; ne peut pas modifier/supprimer les documents d'autrui ; ne peut pas modifier son propre rôle ni désactiver son propre compte ; contrôles appliqués côté backend |
| Comptes de test | `user.a@lab.test` (`user_a`), `user.b@lab.test` (`user_b`), `admin@lab.test` (`admin`) ; mots de passe fournis par les variables `SEED_USER_A_PASSWORD`, `SEED_USER_B_PASSWORD`, `SEED_ADMIN_PASSWORD` ; seed automatique au démarrage Docker, relançable via `python -m app.db.seed` ou `bash scripts/seed-lab.sh`, idempotent, **7 documents fictifs en V1** (TXT/PDF/PNG/JPEG) |
| Secrets locaux | `.env` ignoré par Git, généré localement à partir de `.env.example` |
| Jeton côté frontend | Stocké dans `localStorage` et envoyé via `Authorization: Bearer` pour le laboratoire ; documenté comme non protégé contre le XSS ; alternative cookies `HttpOnly`/`Secure`/`SameSite` + CSRF à évaluer en phase de sécurisation |
| Ports hôtes | `127.0.0.1:18000` (API) et `127.0.0.1:13000` (frontend) ; ports internes 8000 et 80 |
| Données | Strictement fictives ; aucun secret réel dans le dépôt, les rapports ou les preuves |
| CI | Dépôt GitHub distant configuré (`origin`) ; workflows GitHub Actions déclenchés sur `main`, `develop`, `feat/**`, `test/**`, `fix/**` et `workflow_dispatch`. Dernière exécution sur `develop` : `Backend CI` et `Integration CI` réussis, `Frontend CI` en échec (mock de téléchargement incompatible Node 22/jsdom), corrigé localement en attente de push et de réexécution. Ne jamais prétendre qu'un workflow a réussi sans vérifier son exécution réelle |

## 5. Stratégie de laboratoire : V1 vulnérable puis V2 sécurisée

Le projet suit deux versions du même code :

- **V1 — version vulnérable de laboratoire** (branche `audit/v1-vulnerable`, tag
  **`v1.0-vulnerable`**) : elle contient exactement **8 scénarios vulnérables** documentés dans
  `docs/SECURITY_SCENARIOS.md` (`LAB-01` à `LAB-08`) et implémentés dans
  `docs/lab/V1_VULNERABILITY_PLAN.md`. Les documents antérieurs mentionnaient le nom de tag
  `v1.0.0-audit-vulnerable` ; le tag effectivement créé est `v1.0-vulnerable`.
- **V2 — version sécurisée** (étiquette prévue `v2.0.0-secure`, à venir en phase 4) : les
  8 vulnérabilités sont corrigées et les protections sont vérifiées (avant/après).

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

### Contrôles actifs dans le socle sécurisé V0 et conservés en V1 (hors faiblesses ciblées)

Pour éviter des vulnérabilités non documentées, les contrôles suivants sont implémentés et testés
dès la V0 et conservés dans la version vulnérable V1, sauf exceptions explicitement ciblées par
`LAB-01` à `LAB-08` :

- hachage Argon2id des mots de passe ;
- JWT strict en V0/V2 (signature, HS256 uniquement, `exp`, `iat`, `iss`, `aud`, `jti`, rôle relu en
  base) — **exception V1 LAB-07** : signature/algorithme/claims temporels/`iss`/`aud` non vérifiés ;
- limitation des tentatives de connexion (`login_attempts`, seuil et fenêtre configurables) ;
- révocation des jetons à la déconnexion (`revoked_tokens`) ;
- schémas Pydantic stricts (`extra="forbid"`, listes blanches de champs) et erreurs sans valeurs —
  **exception V1 LAB-08** : erreurs non gérées détaillées (message, trace, chemin) ;
- `owner_id` et `file_path` imposés côté serveur (pas de mass assignment) ;
- contrôles de propriété et de rôle dans les services ; liste des documents filtrée par propriétaire
  pour un `USER`, `ADMIN` lecture seule sur les documents d'autrui — **exceptions V1** : LAB-01
  (lecture d'objet sans contrôle), LAB-02 (écriture/suppression sans contrôle de propriété), LAB-03
  (routes admin sans exigence de rôle `ADMIN`, garde-fous d'auto-modification retirés) ;
- recherche paramétrée — **exception V1 LAB-04** : requête SQL brute concaténée ;
- validation des fichiers (format, taille, signature d'octets, type déclaré) et stockage hors
  public ;
- CORS restreint sur liste blanche sans credentials — **exception V1 LAB-06** : `allow_origins=["*"]`,
  méthodes et en-têtes élargis ;
- en-têtes HTTP de sécurité (CSP API stricte ; CSP Nginx sans script inline, `style-src
  'unsafe-inline'` seulement) — **exceptions V1** : LAB-05 (`dangerouslySetInnerHTML` + CSP Nginx
  `script-src 'self' 'unsafe-inline'`), LAB-08 (`/actuator/health`, `/actuator/metrics`,
  `/actuator/env` anonymes avec données fictives) ;
- pas de HSTS sur HTTP local (limitation documentée, production en HTTPS à prévoir).

Le détail des 8 faiblesses intentionnelles V1, de leurs critères de confirmation et des corrections
V2 attendues est dans `docs/lab/V1_VULNERABILITY_PLAN.md` ; les résultats observés sont dans
`docs/lab/V1_VALIDATION_REPORT.md` (8/8 CONFIRMED) et les exigences d'origine dans
`docs/SECURITY_SCENARIOS.md` et `docs/ASVS_MATRIX.md`.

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

- `main` : version stable (socle sécurisé V0, commit `e58b2a5`, non modifié par la phase V1).
- `develop` : intégration.
- `audit/v1-vulnerable` : version V1 intentionnellement vulnérable, isolée et poussée sur
  `origin/audit/v1-vulnerable` ; tag **`v1.0-vulnerable`** sur le commit final validé.
- Branches : `feat/*`, `test/*`, `fix/*`.
- Commits de la phase d'initialisation sur `develop` (le commit initial I.1 est sur `main`).
- Phase V1 : un commit dédié par étape et par vulnérabilité (`feat(v1): introduce LAB-0X
  vulnerability`), poussé immédiatement sur `audit/v1-vulnerable` ; aucun commit V1 sur `main` ni
  sur `develop`, aucune réécriture d'historique, aucune suppression de branche.
- Aucun secret, `.env`, base locale, clé ou jeton dans l'historique.
- Remote GitHub configuré (`origin` = `HamzaBourras/DocSecureLab`) ; branches `main`, `develop` et
  `audit/v1-vulnerable` poussées. Les protections de branches restent à vérifier/configurer selon
  la procédure du README ; les workflows CI existants ne se déclenchent pas sur `audit/**`.

## 8. Risques et limites connues à ce stade

1. Validation de l'écart de stack (FastAPI vs Spring Boot) par l'enseignant.
2. Les 8 vulnérabilités `LAB-01` à `LAB-08` sont implémentées et validées localement sur
   `audit/v1-vulnerable` (8/8 CONFIRMED, 51 tests backend, 19 tests frontend, campagne live
   `127.0.0.1:18000`/`13000`, seed idempotent). La V1 reste volontairement dangereuse et ne doit
   jamais être exposée hors du laboratoire local.
3. Les tests offensifs complets (Burp, ZAP, Semgrep sur code V1, Schemathesis) ne sont pas encore
   exécutés ; la matrice ASVS ne documente que les contrôles vérifiés par les tests de la phase 2
   et les tests V1 associés. Aucun workflow CI distant n'a été déclenché sur `audit/**`.
4. La CI GitHub s'exécute sur le dépôt distant : dernier passage sur `develop` avec `Backend CI`
   et `Integration CI` réussis et `Frontend CI` en échec. La correction locale du test frontend
   (compatibilité du mock `Response`/`Blob` entre jsdom et Undici sous Node 22) n'a pas encore été
   poussée ni revérifiée sur GitHub ; toutes les validations locales (V0 et V1) sont en revanche
   passées (base PostgreSQL isolée, tests, migration, seed, Docker Compose).
5. Limites documentées à traiter ou justifier en phase de sécurisation : HSTS absent en HTTP local,
   JWT en `localStorage`, `style-src 'unsafe-inline'` côté Nginx ; en V1 s'y ajoutent
   volontairement `script-src 'unsafe-inline'` (LAB-05), les endpoints `/actuator/*` fictifs
   (LAB-08), le CORS permissif (LAB-06), l'affaiblissement JWT (LAB-07), les contrôles d'accès
   retirés (LAB-01/02/03), l'injection SQL (LAB-04) et les erreurs détaillées (LAB-08).
6. Aucun mécanisme de rotation des secrets n'est en place pour le laboratoire local.
7. Les documents legacy migrés depuis `0001` n'ont pas de fichier physique associé (contenu conservé
   dans `description`) ; le téléchargement renvoie `404` jusqu'à remplacement du fichier.
8. La validation LAB-05 repose sur la preuve DOM Vitest et l'en-tête CSP Nginx live ; l'exécution
   `onerror` dans un navigateur graphique réel n'a pas été automatisée (procédure manuelle dans
   `docs/lab/V1_SETUP.md`).
9. `/actuator/env` n'expose que des valeurs fictives codées en dur ; aucune variable réelle de
   `.env` n'est lue ni publiée (vérifié pendant la campagne de validation).
