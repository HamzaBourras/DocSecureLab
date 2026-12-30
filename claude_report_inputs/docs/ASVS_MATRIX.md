# Matrice de conformité OWASP ASVS 5.0 — DocSecure Lab

Référentiel : **OWASP Application Security Verification Standard (ASVS) 5.0**.
Les identifiants et libellés ci-dessous ont été extraits du dépôt officiel
`OWASP/ASVS` (branche `master`, dossier `5.0/en`) le 28/12/2026.

> **État Phase 6** : la section 3.1 conserve le statut historique de préparation Phase 3, la
> section 3.2 documente les écarts V1 et la section 5 ajoute la validation V2. Les résultats ne
> constituent pas une déclaration de conformité ASVS globale.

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

Légende :

- **Mesuré phase 2** : test automatisé ou commande exécuté sur le socle sécurisé actuel ;
- **Partiel** : vérification partielle, point restant à couvrir en phase d'audit ;
- **Limite documentée** : non applicable localement (HTTP) ou écart assumé ;
- **V1 attendu / V2 cible** : comportements et protections de comparaison ; la V1 est implémentée,
  mais le statut d'audit exige une preuve indépendante.

## 3.1 Statut de préparation de l'audit

Le tableau ci-dessous est le statut de préparation établi en Phase 3. Les résultats de la
campagne Phase 4 sont ajoutés en section 3.2, avec leurs preuves API assainies sous
`docs/evidence/api/`. Il n'y a pas de déclaration de conformité globale.

| Exigences | Composant principal | Méthode prévue | Statut Phase 3 | Preuve |
|---|---|---|---|---|
| 1.2.1, 1.3.1 | Frontend React, CSP Nginx | Revue du rendu, charge HTML locale, en-têtes CSP | `NOT TESTED` | À produire |
| 2.2.1, 2.2.2 | Schémas et services backend | Requêtes invalides et contournement de l'interface | `NOT TESTED` | À produire |
| 3.4.1 | Reverse proxy / déploiement HTTPS | Vérification de l'en-tête HSTS dans le contexte applicable | `NOT TESTED` | À produire ou limite documentée |
| 3.4.2 | Middleware CORS | Préflight et origine autorisée/non autorisée | `NOT TESTED` | À produire |
| 6.3.1, 6.3.2 | Authentification et seed | Limitation, journalisation, comptes par défaut et placeholders | `NOT TESTED` | À produire |
| 7.2.1, 7.4.1 | Dépendances JWT et révocation | Jeton altéré, déconnexion et réutilisation | `NOT TESTED` | À produire |
| 8.1.1, 8.2.1, 8.2.2, 8.3.1 | Services d'autorisation | Tests croisés USER/ADMIN/propriétaire | `NOT TESTED` | À produire |
| 9.1.1, 9.1.2, 9.2.1, 9.2.3 | Validation JWT | Signature, algorithme, expiration, issuer et audience | `NOT TESTED` | À produire |
| 13.3.1 | `.env`, Git, images et CI | Revue des fichiers suivis et scan de secrets autorisé | `NOT TESTED` | À produire |
| 16.3.1 | Authentification et logs | Succès/échecs, métadonnées et journalisation | `NOT TESTED` | À produire |
| 16.5.1 | Gestionnaire d'erreurs | Erreurs contrôlées, absence de traces et de secrets | `NOT TESTED` | À produire |

### 3.2 Résultats mesurés en Phase 4

Les statuts ci-dessous sont séparés de la matrice historique de préparation. `FAIL` signifie
qu'une non-conformité est démontrée par une preuve Phase 4 ; `POTENTIAL` signifie que le signal
est établi mais que la démonstration complète, notamment dans le navigateur, reste à faire.
Les exigences sans preuve directe restent `NOT TESTED`.

| Exigence | Statut Phase 4 | Justification courte | Preuve |
|---|---|---|---|
| 1.2.1 | `FAIL` | HTML non échappé et exécution `onerror` observée dans le navigateur | `docs/evidence/api/LAB-05_stored_xss_api.txt`, `captures/LAB-05_browser_stored_xss_alert.png` |
| 1.3.1 | `FAIL` | Charge HTML acceptée, stockée et restituée sans assainissement | `docs/evidence/api/LAB-05_stored_xss_api.txt`, `captures/LAB-05_browser_stored_xss_alert.png` |
| 2.2.1 | `FAIL` | Les cas générés invalides provoquent notamment des 500 et des réponses hors contrat | `docs/evidence/schemathesis/schemathesis_phase4_capture.txt`, rapports JUnit/JSON |
| 2.2.2 | `FAIL` | La validation de la couche de confiance ne transforme pas toutes les entrées invalides en réponses contrôlées | `docs/evidence/schemathesis/schemathesis_phase4_capture.txt`, rapports JUnit/JSON |
| 3.4.1 | `NOT TESTED` | HSTS non vérifié dans cette campagne | — |
| 3.4.2 | `FAIL` | Origine arbitraire acceptée avec `Access-Control-Allow-Origin: *` | `docs/evidence/api/LAB-06_cors_headers.txt` |
| 6.3.1 | `NOT TESTED` | Aucun test de limitation dédié conservé | — |
| 6.3.2 | `NOT TESTED` | Revue de comptes par défaut non qualifiée comme preuve ASVS | — |
| 7.2.1 | `FAIL` | Jeton à signature altérée accepté par le backend | `docs/evidence/api/LAB-07_jwt_validation.txt` |
| 7.4.1 | `NOT TESTED` | Révocation après logout non rejouée dans cette campagne | — |
| 8.1.1 | `NOT TESTED` | Documentation existante, vérification ASVS dédiée non conservée | — |
| 8.2.1 | `FAIL` | Un USER appelle `/api/admin/users` et modifie un rôle | `docs/evidence/api/LAB-03_vertical_privilege_escalation.txt` |
| 8.2.2 | `FAIL` | Un USER lit, modifie et supprime des documents d'un autre propriétaire | `docs/evidence/api/LAB-01_metadata_vs_download.txt`, `docs/evidence/api/LAB-02_cross_owner_write_delete.txt` |
| 8.3.1 | `FAIL` | Les contrôles d'autorisation sont contournables par appel API direct | `docs/evidence/api/LAB-02_cross_owner_write_delete.txt`, `docs/evidence/api/LAB-03_vertical_privilege_escalation.txt` |
| 9.1.1 | `FAIL` | Signature JWT altérée acceptée | `docs/evidence/api/LAB-07_jwt_validation.txt` |
| 9.1.2 | `FAIL` | Jeton `alg:none` accepté | `docs/evidence/api/LAB-07_jwt_validation.txt` |
| 9.2.1 | `NOT TESTED` | Expiration non rejouée dans cette campagne | — |
| 9.2.3 | `FAIL` | Jeton forgé avec claims non fiables accepté | `docs/evidence/api/LAB-07_jwt_validation.txt` |
| 13.3.1 | `NOT TESTED` | Revue de secrets formelle non produite en Phase 4 | — |
| 16.3.1 | `NOT TESTED` | Journalisation des authentifications non vérifiée par preuve dédiée | — |
| 16.5.1 | `FAIL` | Réponse 500 contenant exception, message et traceback | `docs/evidence/api/LAB-08_information_disclosure.txt` |

| ID | Mécanisme de protection | Procédure de vérification | Résultat mesuré (phase 2) | V1 attendu | V2 cible | Preuve |
|---|---|---|---|---|---|---|
| **1.2.1** | Rendu React en texte (pas de `dangerouslySetInnerHTML`), Nginx CSP `script-src 'self'`, API CSP `default-src 'none'` | Revue du code frontend + `curl -I` sur l'API et le frontend | **Partiel** : CSP API/frontend vérifiée par `curl -I`/smoke ; rendu React en texte relu ; test XSS dédié à exécuter en phase 3 | Échec attendu V1 (`LAB-05`, `dangerouslySetInnerHTML`) | Corrigé attendu V2 | `frontend/src/pages/*.tsx`, `frontend/nginx.conf`, `backend/app/main.py`, smoke local |
| **1.3.1** | Aucun champ HTML riche accepté (titre/description texte plafonné) ; rendu texte React | Revue des schémas/service ; test de charges HTML à exécuter | **Partiel** : aucun HTML riche accepté par conception ; test de charges `<script>`/`<img onerror>` à exécuter en phase 3 | Échec attendu V1 (`LAB-05`) | Corrigé attendu V2 | `backend/app/schemas/document.py`, pages React |
| **2.2.1** | Schémas Pydantic stricts (`extra="forbid"`), longueurs/types/listes blanches | Envoyer champs inconnus, types invalides, valeurs hors bornes → `422` | **Mesuré** : `role`/`owner_id`/`file_path` ajoutés refusés ou ignorés selon endpoint, mot de passe court refusé, rôle invalide `422`, emails/noms normalisés | Contrôle de base (V1) | Maintenu V2 | `tests/unit/test_security.py`, `tests/integration/test_auth.py`, `test_admin.py`, `test_documents.py` |
| **2.2.2** | Validation et autorisations dans la couche service backend | Contourner le frontend (TestClient/API directe) pour requêtes invalides/non autorisées | **Mesuré** : contrôles de propriété/rôle dans `services/permissions.py`, `document_service.py`, `admin_service.py` ; tests directs API | Contrôle de base (V1), hors `LAB-01`/`02`/`03` | Corrigé attendu V2 | `tests/integration/test_documents.py`, `test_admin.py`, smoke E2E local |
| **3.4.1** | HSTS en production sur HTTPS (`max-age` ≥ 31536000) | `curl -I` en local : en-tête absent attendu (HTTP) ; vérifier documentation de déploiement | **Limite documentée** : HTTP local sans HSTS ; en-têtes de sécurité vérifiés par `test_security_headers.py` | Limite documentée | Limite documentée ; à vérifier en HTTPS | `docs/ARCHITECTURE.md`, README |
| **3.4.2** | CORS restreint à `CORS_ORIGINS`, méthodes/en-têtes limités, sans credentials | Envoyer origine autorisée et origine inconnue ; inspecter préflight et `Access-Control-Allow-Origin` | **Mesuré** : origine autorisée acceptée, origine `https://attaquant.example` → préflight `400` sans `Access-Control-Allow-Origin`, requête simple sans en-tête CORS | Échec attendu V1 (`LAB-06`) | Corrigé attendu V2 | `tests/integration/test_security_headers.py`, smoke local |
| **6.3.1** | Limitation des tentatives (`login_attempts`, `LOGIN_MAX_ATTEMPTS`, `LOGIN_WINDOW_MINUTES`) | Enchaîner plus de `LOGIN_MAX_ATTEMPTS` échecs → `429` + `Retry-After` ; vérifier les lignes | **Mesuré** : `401` après N échecs puis `429` avec `Retry-After`, N lignes `success=false` en base ; succès/échecs journalisés | Contrôle de base (V1) | Maintenu V2 | `tests/integration/test_auth.py::test_login_is_rate_limited`, `test_login_errors_are_generic_and_login_attempts_logged` |
| **6.3.2** | Aucun mot de passe par défaut ; comptes de seed fictifs avec mots de passe issus de `.env`, seed explicite | Revue/grep des secrets ; vérifier le refus des placeholders par le seed | **Mesuré** : `.env` non suivi par Git, `.env.example` en placeholders, seed refuse absent/placeholder/trop court et crée les comptes avec mots de passe d'environnement ; scan d'historique formel à faire en phase 3 | À vérifier (comptes fictifs) | Corrigé attendu V2 | `tests/integration/test_seed.py`, `.gitignore`, `.env.example`, `git ls-files` |
| **7.2.1** | Vérification du jeton côté backend (dépendance FastAPI), rôle relu en base | Tenter route protégée sans jeton ou avec jeton modifié/forgé | **Mesuré** : anonyme `401`, signature altérée/`alg:none`/`HS512`/rôle forgé refusés, gardes frontend non utilisées comme contrôle de sécurité | Échec attendu V1 (`LAB-07`) | Corrigé attendu V2 | `tests/unit/test_security.py`, `tests/integration/test_auth.py`, `test_admin.py` |
| **7.4.1** | Révocation serveur : `logout` insère le `jti` dans `revoked_tokens`, contrôlé à chaque requête | Se connecter, se déconnecter, réutiliser le jeton → `401` ; vérifier la ligne | **Mesuré** : `logout` `204`, ligne `revoked_tokens` créée, jeton réutilisé `401`, seconde déconnexion `401` | Contrôle de base (V1) | Maintenu V2 | `tests/integration/test_auth.py::test_register_login_profile_and_logout` |
| **8.1.1** | Règles d'autorisation documentées : propriétaire pour ses documents, `ADMIN` lecture seule + gestion des comptes | Revue documentaire croisée avec les tests d'intégration | **Mesuré** : règles décrites dans `docs/API.md`/`ARCHITECTURE.md` et appliquées par `services/permissions.py` ; tests propriétaire/autre USER/ADMIN | Documenté | Maintenu V2 | `docs/API.md`, `tests/integration/test_documents.py`, `test_admin.py` |
| **8.2.1** | Contrôle de rôle backend sur `/api/admin/*` | Appeler chaque route admin avec anonyme/USER/ADMIN | **Mesuré** : anonyme `401`, USER `403` sur toutes les routes, ADMIN `200` ; auto-modification rôle/activation `400` | Échec attendu V1 (`LAB-03`) | Corrigé attendu V2 | `tests/integration/test_admin.py` |
| **8.2.2** | Contrôle de propriété backend sur `/api/documents/{id}` et liste/recherche filtrées | Tests croisés `user.a` / `user.b` / `admin` sur `GET`, `PUT`, `DELETE`, `download`, `list`, `search` | **Mesuré** : autre USER `403` sur lecture/écriture/suppression/téléchargement, ADMIN `200` lecture/téléchargement mais `403` écriture/suppression, listes/recherches filtrées | Échec attendu V1 (`LAB-01`, `LAB-02`) | Corrigé attendu V2 | `tests/integration/test_documents.py`, smoke E2E local |
| **8.3.1** | Autorisations appliquées dans les services backend, pas dans React | Rejouer les requêtes hors interface avec rôles/identifiants différents | **Mesuré** : tests directs API et smoke E2E (sans frontend) ; gardes React uniquement UX | Échec attendu V1 (`LAB-01`/`02`/`03`) | Corrigé attendu V2 | `tests/integration/*`, smoke local |
| **9.1.1** | Vérification de signature JWT HS256 | Modifier une charge utile sans recalculer la signature → `401` | **Mesuré** : signature altérée rejetée en unitaire et en intégration (`401`) | Échec attendu V1 (`LAB-07`) | Corrigé attendu V2 | `tests/unit/test_security.py::test_decode_rejects_tampered_signature`, `test_auth.py` |
| **9.1.2** | Algorithme imposé `HS256` (`Literal["HS256"]`), `none` et autres refusés | Forger `alg: none` et jeton `HS512` → `401` | **Mesuré** : `alg:none` et `HS512` rejetés en unitaire et en intégration | Échec attendu V1 (`LAB-07`) | Corrigé attendu V2 | `tests/unit/test_security.py::test_decode_rejects_alg_none_and_other_algorithm`, `test_auth.py` |
| **9.2.1** | Vérification de `exp` et `iat` (15 min) | Jeton expiré ou sans `exp`/`jti` → `401` | **Mesuré** : jeton expiré, `exp` manquant ou `jti` manquant rejetés | Échec attendu V1 (`LAB-07`) | Corrigé attendu V2 | `tests/unit/test_security.py`, `tests/integration/test_auth.py` |
| **9.2.3** | Vérification de `aud` (`docsecure-web`) et `iss` (`docsecure-api`) | Jeton avec `aud` ou `iss` erroné → `401` | **Mesuré** : `aud`/`iss` incorrects rejetés en unitaire et en intégration | Échec attendu V1 (`LAB-07`) | Corrigé attendu V2 | `tests/unit/test_security.py`, `tests/integration/test_auth.py` |
| **13.3.1** | Secrets hors du code : `.env` ignoré, `.env.example` en placeholders, variables d'environnement ; pas de coffre-fort dédié (limite locale) | `git ls-files`, revue des fichiers suivis, vérifier `.gitignore`/`.dockerignore` ; scan d'historique à faire | **Partiel** : aucun `.env`/clé suivi, 6 placeholders dans `.env.example`, aucun secret dans le code ; coffre-fort non prévu localement ; gitleaks/historique à exécuter en phase 3 | Partiel (limite documentée) | À améliorer / documenter | `.gitignore`, `.dockerignore`, `.env.example`, `git ls-files` |
| **16.3.1** | Journalisation des connexions réussies/échouées (`login_attempts` + logs applicatifs) | Provoquer succès et échecs, vérifier les entrées et logs | **Mesuré** : tentatives succès/échec en base (`test_login_errors_are_generic_and_login_attempts_logged`), logs `Connexion réussie`/`Échec de connexion`/blocage dans `auth_service.py` | Contrôle partiel | Corrigé attendu V2 | `tests/integration/test_auth.py`, `backend/app/services/auth_service.py` |
| **16.5.1** | Gestionnaire d'erreurs global : message générique + `request_id`, pas de trace SQL/secret ; erreurs `422` sans valeurs saisies | Provoquer erreurs de validation/route inexistante et inspecter les réponses | **Partiel** : `422` sans `input` ni mot de passe vérifié, `401`/`403`/`404` génériques, handler `Exception` renvoie `500` générique + `request_id` ; test d'erreur 500 simulée à ajouter | Échec attendu V1 (`LAB-08`) | Corrigé attendu V2 | `backend/app/main.py`, `tests/integration/test_auth.py`, smoke local |

## 4. Synthèse (phase 2)

| Domaine | Exigences | Résultats mesurés phase 2 |
|---|---|---|
| Authentification | 6.3.1, 6.3.2 | Limitation `429`, journalisation, seed sans mot de passe par défaut : vérifiés par tests |
| Contrôle d'accès | 8.1.1, 8.2.1, 8.2.2, 8.3.1 | Règles documentées et contrôles backend testés (propriétaire, autre USER, ADMIN lecture seule) |
| Validation / encodage | 1.2.1, 1.3.1, 2.2.1, 2.2.2 | Validation stricte et CSP mesurées ; tests XSS dédiés restent à exécuter en phase 3 |
| Sessions / jetons | 7.2.1, 7.4.1, 9.1.1, 9.1.2, 9.2.1, 9.2.3 | JWT strict, révocation et rejets (`alg:none`, HS512, expiré, audience/issuer) testés |
| Configuration / secrets / erreurs | 3.4.1, 3.4.2, 13.3.1, 16.5.1 | CORS testé, HSTS limité à HTTPS, secrets hors code (partiel), erreurs génériques (partiel) |
| Journalisation | 16.3.1 | Tentatives en base et logs applicatifs vérifiés |

**Règle de preuve** : chaque ligne référence une commande, un test automatisé ou un fichier de
configuration relu. Les statuts « Partiel » et les tests d'audit à produire seront complétés lors
des phases suivantes ; aucune conformité V1/V2 n'est déclarée avant les audits réels.

## 5. Validation ASVS après correction V2

Les statuts suivants correspondent à `fix/v2-security` et aux tests de non-régression exécutés.
`PASS` est limité à l'exigence vérifiée ; `PARTIAL` et `LIMITED` signalent les limites locales.

| Exigence | Statut V2 | Justification et preuve |
|---|---|---|
| 1.2.1 | `PASS` | Rendu de la charge XSS en texte, sans élément HTML actif ; `captures/V2-LAB-05_xss_escaped_no_alert.png` |
| 1.3.1 | `NOT APPLICABLE` | Aucun éditeur HTML riche n'est exposé ; description traitée comme texte |
| 2.2.1 | `PASS` | Bornes/types stricts et réponses `422` ; suite backend et Schemathesis V2 |
| 2.2.2 | `PASS` | Validation et autorisation dans les services backend ; `v2_validation_summary.md` |
| 3.4.1 | `LIMITED` | HSTS non applicable à l'instance HTTP locale ; HTTPS de production hors périmètre |
| 3.4.2 | `PASS` | Origine inconnue refusée `400`, CORS issu de la liste blanche |
| 6.3.1 | `PASS` | Limitation des tentatives et journalisation couvertes par les tests d'intégration |
| 6.3.2 | `PARTIAL` | `.env` ignoré et placeholders utilisés ; aucun coffre-fort de secrets dans ce laboratoire local |
| 7.2.1 | `PASS` | Signature JWT vérifiée ; jeton altéré rejeté `401` |
| 7.4.1 | `PASS` | Révocation et réutilisation après logout couvertes par les tests |
| 8.1.1 | `PASS` | Règles propriétaire/ADMIN documentées et vérifiées |
| 8.2.1 | `PASS` | USER refusé sur les routes ADMIN, capture `V2-LAB-03_user_admin_denied.png` |
| 8.2.2 | `PASS` | Lecture, écriture, suppression et téléchargement inter-utilisateurs refusés |
| 8.3.1 | `PASS` | Contrôles appliqués côté service, indépendamment du frontend |
| 9.1.1 | `PASS` | Signature altérée rejetée `401` |
| 9.1.2 | `PASS` | `alg:none`, algorithmes non autorisés et confusion de rôle refusés |
| 9.2.1 | `PASS` | `exp`/`iat` et durée de validité vérifiés dans les tests JWT |
| 9.2.3 | `PASS` | `aud` et `iss` imposés et vérifiés |
| 13.3.1 | `PARTIAL` | Secrets non suivis et `.env.example` assaini ; coffre-fort externe hors périmètre |
| 16.3.1 | `PASS` | Succès/échecs d'authentification journalisés et testés |
| 16.5.1 | `PASS` | Erreurs génériques avec `request_id`, absence de traceback ; `V2-LAB-08_actuator_removed_404.png` |

Cette validation porte sur les exigences sélectionnées pour le laboratoire et ne permet pas de
conclure à la conformité complète ASVS de l'application.
