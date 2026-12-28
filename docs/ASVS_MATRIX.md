# Matrice de conformité OWASP ASVS 5.0 — DocSecure Lab

Référentiel : **OWASP Application Security Verification Standard (ASVS) 5.0**.
Les identifiants et libellés ci-dessous ont été extraits du dépôt officiel
`OWASP/ASVS` (branche `master`, dossier `5.0/en`) le 28/12/2026.

> **État des résultats : à compléter.** Aucune exigence n'a encore été évaluée sur l'application
> finale : la phase 2 (fonctionnalités métier + vulnérabilités V1) et la phase d'audit ne sont pas
> encore réalisées. Les colonnes « Statut V1 » et « Statut V2 » indiquent le comportement
> **attendu** (contrat de test) et non un résultat mesuré. Les preuves seront déposées dans
> `docs/evidence/asvs/`.

## 1. Périmètre de sélection

Les 21 exigences retenues couvrent les cinq domaines demandés par le sujet, complétés par la
journalisation :

- **Authentification** : 6.3.1, 6.3.2 ;
- **Contrôle d'accès** : 8.1.1, 8.2.1, 8.2.2, 8.3.1 ;
- **Validation des entrées et encodage** : 1.2.1, 1.3.1, 2.2.1, 2.2.2 ;
- **Gestion des sessions et jetons** : 7.2.1, 7.4.1, 9.1.1, 9.1.2, 9.2.1, 9.2.3 ;
- **Configuration et gestion des secrets / erreurs** : 3.4.1, 3.4.2, 13.3.1, 16.5.1 ;
- **Journalisation** : 16.3.1.

Niveau visé : **ASVS L1** en priorité, avec quelques exigences **L2** pertinentes pour le projet.
Les niveaux indiqués sont ceux publiés dans le référentiel officiel.

## 2. Libellés officiels des exigences retenues

| ID | Niv. | Libellé officiel (ASVS 5.0, anglais) |
|---|---|---|
| 1.2.1 | 1 | Verify that output encoding for an HTTP response, HTML document, or XML document is relevant for the context required, such as encoding the relevant characters for HTML elements, HTML attributes, HTML comments, CSS, or HTTP header fields, to avoid changing the message or document structure. |
| 1.3.1 | 1 | Verify that all untrusted HTML input from WYSIWYG editors or similar is sanitized using a well-known and secure HTML sanitization library or framework feature. |
| 2.2.1 | 1 | Verify that input is validated to enforce business or functional expectations for that input. This should either use positive validation against an allow list of values, patterns, and ranges, or be based on comparing the input to an expected structure and logical limits according to predefined rules. For L1, this can focus on input which is used to make specific business or security decisions. |
| 2.2.2 | 1 | Verify that the application is designed to enforce input validation at a trusted service layer. While client-side validation improves usability and should be encouraged, it must not be relied upon as a security control. |
| 3.4.1 | 1 | Verify that a Strict-Transport-Security header field is included on all responses to enforce an HTTP Strict Transport Security (HSTS) policy. The 'max-age' directive must be set to at least 31536000 (one year in seconds). For L2 and up, the policy must also apply to all subdomains by setting the 'includeSubDomains' directive. |
| 3.4.2 | 1 | Verify that the Cross-Origin Resource Sharing (CORS) Access-Control-Allow-Origin header field is a fixed value by the application, or if the Origin HTTP request header field value is used, it is validated against an allowlist of trusted origins. When 'Access-Control-Allow-Origin: *' needs to be used, verify that the response does not include any sensitive information. |
| 6.3.1 | 1 | Verify that controls to prevent attacks such as credential stuffing and password brute force are implemented according to the application's security documentation. |
| 6.3.2 | 1 | Verify that default user accounts (e.g., "root", "admin", or "sa") are not present in the application or are disabled. |
| 7.2.1 | 1 | Verify that the application performs all session token verification using a trusted, backend service. |
| 7.4.1 | 1 | Verify that when session termination is triggered (such as logout or expiration), the application disallows any further use of the session. For reference tokens or stateful sessions, this means invalidating the session data at the application backend. Applications using self-contained tokens will need a solution such as maintaining a list of terminated tokens, disallowing tokens produced before a per-user timeout, or rotating the signing key. |
| 8.1.1 | 1 | Verify that authorization documentation defines rules for restricting function-level and data-specific access based on consumer permissions and resource attributes. |
| 8.2.1 | 1 | Verify that the application ensures that function-level access is restricted to consumers with explicit permissions. |
| 8.2.2 | 1 | Verify that the application ensures that data-specific access is restricted to consumers with explicit permissions to specific data items to mitigate insecure direct object reference (IDOR) and broken object level authorization (BOLA). |
| 8.3.1 | 1 | Verify that the application enforces authorization rules at a trusted service layer and doesn't rely on controls that an untrusted consumer could manipulate, such as client-side JavaScript. |
| 9.1.1 | 1 | Verify that self-contained tokens are validated using their digital signature or MAC to protect against tampering before accepting the token's contents. |
| 9.1.2 | 1 | Verify that only algorithms on an allowlist can be used to create and verify self-contained tokens, for a given context. The allowlist must include the permitted algorithms, ideally only either symmetric or asymmetric algorithms, and must not include the 'None' algorithm. If both symmetric and asymmetric must be supported, additional controls will be needed to prevent key confusion. |
| 9.2.1 | 1 | Verify that, if a validity time span is present in the token data, the token and its content are accepted only if the verification time is within this validity time span. For example, for JWTs, the claims 'nbf' and 'exp' must be verified. |
| 9.2.3 | 2 | Verify that the service only accepts tokens which are intended for use with that service (audience). For JWTs, this can be achieved by validating the 'aud' claim against an allowlist defined in the service. |
| 13.3.1 | 2 | Verify that a secrets management solution, such as a key vault, is used to securely create, store, control access to, and destroy backend secrets... Secrets must not be included in application source code or included in build artifacts. For an L3 application, this must involve a hardware-backed solution such as an HSM. |
| 16.3.1 | 2 | Verify that all authentication operations are logged, including successful and unsuccessful attempts. Additional metadata, such as the type of authentication or factors used, should also be collected. |
| 16.5.1 | 2 | Verify that a generic message is returned to the consumer when an unexpected or security-sensitive error occurs, ensuring no exposure of sensitive internal system data such as stack traces, queries, secret keys, and tokens. |

## 3. Matrice de vérification

Légende des statuts :
- **Contrôle de base (V1)** : prévu dès la version vulnérable V1, à vérifier en phase 2 ;
- **Échec attendu V1** : vulnérabilité intentionnelle planifiée (`LAB-xx`) ;
- **Corrigé attendu V2** : comportement cible après sécurisation ;
- **Limite documentée** : non applicable localement ou écart assumé ;
- **À exécuter** : procédure définie, résultat non encore mesuré.

| ID | Mécanisme de protection attendu | Procédure de vérification | Statut V1 (attendu) | Statut V2 (cible) | Preuve / résultat |
|---|---|---|---|---|---|
| **1.2.1** | Rendu React échappé par défaut ; encodage de sortie contextuel ; en-têtes HTTP sûrs | Créer un document contenant du HTML/JS, l'afficher dans l'interface ; inspecter le DOM et les en-têtes (`curl -I`) | Échec attendu V1 (`LAB-05`, `dangerouslySetInnerHTML`) | Corrigé attendu V2 (texte échappé) — **à exécuter** | À compléter (`docs/evidence/asvs/`) |
| **1.3.1** | Aucun HTML riche accepté par défaut ; si HTML riche requis, sanitisation par bibliothèque reconnue (`DOMPurify`) | Tester les charges `<script>`, `<img onerror>`, `<svg onload>` en création et mise à jour ; vérifier stockage et rendu | Échec attendu V1 (`LAB-05`) | Corrigé attendu V2 — **à exécuter** | À compléter |
| **2.2.1** | Schémas Pydantic stricts (`extra="forbid"`), longueurs/types/listes blanches (`title` ≤ 200, `role` ∈ {USER, ADMIN}, etc.) | Envoyer champs inconnus, types invalides, valeurs hors bornes (`curl`) → attendre `422` | Contrôle de base (V1) — **à exécuter** | Maintenu V2 — **à exécuter** | À compléter |
| **2.2.2** | Validation et autorisations dans la couche service backend, jamais uniquement côté client | Contourner l'interface (Burp/curl) pour envoyer des requêtes invalides ou non autorisées directement à l'API | Contrôle de base (V1), hors `LAB-01`/`02`/`03` | Corrigé attendu V2 — **à exécuter** | À compléter |
| **3.4.1** | HSTS en production sur HTTPS (`max-age` ≥ 31536000) | `curl -I` en local : en-tête absent attendu (HTTP) ; vérifier la documentation de déploiement | Limite documentée (HTTP local) | Limite documentée ; à vérifier en déploiement HTTPS | À compléter |
| **3.4.2** | CORS restreint à `CORS_ORIGINS` (`http://localhost:13000`, `http://127.0.0.1:13000`), méthodes/en-têtes limités | Envoyer `Origin: http://attaquant.local` et une origine autorisée ; inspecter `Access-Control-Allow-Origin` et le preflight | Échec attendu V1 (`LAB-06`) | Corrigé attendu V2 — **à exécuter** | À compléter |
| **6.3.1** | Limitation des tentatives de connexion (`login_attempts`, `LOGIN_MAX_ATTEMPTS`, `LOGIN_WINDOW_MINUTES`) documentée | Enchaîner plus de `LOGIN_MAX_ATTEMPTS` échecs sur un compte fictif → attendre `429` ; vérifier les lignes `login_attempts` | Contrôle de base (V1) — **à exécuter** | Maintenu V2 — **à exécuter** | À compléter |
| **6.3.2** | Aucun compte par défaut avec mot de passe par défaut ; comptes de seed fictifs avec mots de passe issus de `.env` (variables `SEED_*_PASSWORD`), seed explicite | Vérifier l'absence de mots de passe codés en dur (revue + `grep`) ; vérifier que `admin@lab.test` utilise un mot de passe local fort | À vérifier (comptes fictifs de laboratoire) | À vérifier — **à exécuter** | À compléter |
| **7.2.1** | Vérification du jeton côté backend (dépendance FastAPI), aucune décision d'autorisation côté frontend | Tenter d'accéder à une route protégée sans jeton ou avec un jeton modifié ; vérifier que le refus vient de l'API | Échec attendu V1 (`LAB-07` : validation affaiblie) | Corrigé attendu V2 — **à exécuter** | À compléter |
| **7.4.1** | Révocation serveur : `POST /api/auth/logout` insère le `jti` dans `revoked_tokens`, contrôlé à chaque requête | Se connecter, appeler `logout`, réutiliser le même jeton → attendre `401` ; vérifier la ligne `revoked_tokens` | Contrôle de base (V1) — **à exécuter** | Maintenu V2 — **à exécuter** | À compléter |
| **8.1.1** | Règles d'autorisation documentées (`docs/API.md`, `docs/THREAT_MODEL.md`) : propriétaire pour ses documents, `ADMIN` lecture seule + gestion des comptes | Revue documentaire croisée avec les tests d'intégration d'autorisation | Documenté (init) — **à vérifier** | Maintenu V2 — **à exécuter** | Ce document + `docs/API.md` |
| **8.2.1** | Contrôle de rôle backend sur `/api/admin/*` (`ADMIN` uniquement, compte actif) | Appeler chaque route admin avec jeton `USER`, `ADMIN`, anonyme → `403`/`401`/`200` attendus | Échec attendu V1 (`LAB-03`) | Corrigé attendu V2 — **à exécuter** | À compléter |
| **8.2.2** | Contrôle de propriété backend sur `/api/documents/{id}` (lecture, écriture, suppression) ; liste filtrée par propriétaire | Tests croisés `user.a` / `user.b` / `admin` sur `GET`, `PUT`, `DELETE`, `GET /api/documents` | Échec attendu V1 (`LAB-01`, `LAB-02`) | Corrigé attendu V2 — **à exécuter** | À compléter |
| **8.3.1** | Autorisations appliquées dans les services backend, pas dans React | Rejouer les requêtes hors interface (Burp/curl) avec des rôles/identifiants différents | Échec attendu V1 (`LAB-01`/`02`/`03`) | Corrigé attendu V2 — **à exécuter** | À compléter |
| **9.1.1** | Vérification de signature JWT HS256 (`jwt.decode` avec le secret serveur) | Modifier une charge utile de jeton sans recalculer la signature → attendre `401` | Échec attendu V1 (`LAB-07`) | Corrigé attendu V2 — **à exécuter** | À compléter |
| **9.1.2** | Algorithme imposé (`HS256` via `JWT_ALGORITHM`), `none` et algorithmes inattendus refusés | Forger un jeton `alg: none` et un jeton d'un autre algorithme → attendre `401` | Échec attendu V1 (`LAB-07`) | Corrigé attendu V2 — **à exécuter** | À compléter |
| **9.2.1** | Vérification de `exp` (15 min) et des claims temporels (`iat`) | Utiliser un jeton expiré ou sans `exp` → attendre `401` | Échec attendu V1 (`LAB-07` : claims non contrôlés) | Corrigé attendu V2 — **à exécuter** | À compléter |
| **9.2.3** | Vérification de `aud` (`docsecure-web`) et `iss` (`docsecure-api`) | Utiliser un jeton avec un `aud` ou `iss` erroné → attendre `401` | Échec attendu V1 (`LAB-07`) | Corrigé attendu V2 — **à exécuter** | À compléter |
| **13.3.1** | Secrets hors du code : `.env` ignoré, `.env.example` en placeholders, secrets injectés par l'environnement ; pas de coffre-fort dédié (limite locale) | `git ls-files` + `gitleaks`/`grep` sur l'historique ; vérifier `.gitignore` et `.dockerignore` ; `docker history` | Partiel (pas de vault — limite documentée) | À améliorer / documenter — **à exécuter** | `docs/evidence/semgrep/` à compléter |
| **16.3.1** | Journalisation des connexions réussies/échouées avec horodatage (table `login_attempts`, logs applicatifs UTC) | Provoquer succès et échecs de connexion, vérifier les entrées et les logs | Contrôle partiel (table prévue dès V1) — **à exécuter** | Corrigé attendu V2 — **à exécuter** | À compléter |
| **16.5.1** | Gestionnaire d'erreurs global : message générique + identifiant de corrélation, pas de trace ni SQL | Provoquer des erreurs (type invalide, route inexistante, erreur interne simulée) et inspecter les réponses | Échec attendu V1 (`LAB-08`) | Corrigé attendu V2 — **à exécuter** | À compléter |

## 4. Synthèse (à compléter après exécution)

| Domaine | Exigences | Résultats V1 (mesurés) | Résultats V2 (mesurés) |
|---|---|---|---|
| Authentification | 6.3.1, 6.3.2 | À compléter | À compléter |
| Contrôle d'accès | 8.1.1, 8.2.1, 8.2.2, 8.3.1 | À compléter | À compléter |
| Validation / encodage | 1.2.1, 1.3.1, 2.2.1, 2.2.2 | À compléter | À compléter |
| Sessions / jetons | 7.2.1, 7.4.1, 9.1.1, 9.1.2, 9.2.1, 9.2.3 | À compléter | À compléter |
| Configuration / secrets / erreurs | 3.4.1, 3.4.2, 13.3.1, 16.5.1 | À compléter | À compléter |
| Journalisation | 16.3.1 | À compléter | À compléter |

**Règle de preuve** : chaque ligne devra référencer une commande, un test automatisé ou une capture
assainie dans `docs/evidence/asvs/`. Aucun résultat ne sera renseigné sans exécution réelle.
