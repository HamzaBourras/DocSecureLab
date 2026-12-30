# Scénarios de sécurité — DocSecure Lab

Ce document décrit les **8 scénarios vulnérables intentionnels** du laboratoire (`LAB-01` à
`LAB-08`), ainsi que les **contrôles de base actifs dès V1**.

> **Statut : contrat des scénarios V1 — implémentation présente, preuves de Phase 4 à collecter.**
> Les 8 faiblesses intentionnelles sont présentes dans le code de la branche V1 et leurs résultats
> sont décrits séparément dans `docs/lab/V1_VALIDATION_REPORT.md`. Ce document conserve les
> préconditions, procédures, critères de confirmation et corrections attendues ; il ne constitue
> pas à lui seul une preuve d'audit. Les contrôles non ciblés par LAB-01 à LAB-08 restent décrits
> comme contrôles de base.

## Cadre commun

- **Cible locale uniquement** : `http://127.0.0.1:13000` (frontend) et `http://127.0.0.1:18000`
  (API), via Docker Compose.
- **Comptes fictifs** (créés par `python -m app.db.seed`) :
  `user.a@lab.test` (USER, propriétaire du document A), `user.b@lab.test` (USER, propriétaire du
  document B), `admin@lab.test` (ADMIN). Mots de passe locaux définis dans `.env` via
  `SEED_*_PASSWORD` — jamais versionnés.
- **Références** : OWASP Top 10:2025, OWASP API Security Top 10:2023, OWASP WSTG, CWE, ASVS 5.0.
- **Preuves** : à collecter dans `docs/evidence/` après assainissement (aucun jeton, cookie ou
  secret réel dans les captures ; utiliser des valeurs tronquées ou fictives).
- **Distinction V1 / V2** :
  - **V1** (branche `audit/v1-vulnerable`, tag `v1.0-vulnerable`) : comportement volontairement vulnérable ;
  - **V2** (étiquette prévue `v2.0.0-secure`) : comportement attendu après correction.

---

## LAB-01 — IDOR / BOLA en lecture de document

| Champ | Valeur |
|---|---|
| **ID** | `LAB-01` |
| **Titre** | Accès en lecture au document d'un autre utilisateur (IDOR / BOLA) |
| **Catégorie OWASP** | Top 10:2025 A01 – Broken Access Control ; API Top 10:2023 API1 – Broken Object Level Authorization |
| **CWE** | CWE-639 (Authorization Bypass Through User-Controlled Key) |
| **Composant / endpoint** | `GET /api/documents/{id}` (backend, accès aux données) |
| **Menace STRIDE** | Information Disclosure (T8) |
| **Exigences ASVS** | 8.2.2, 8.3.1 |
| **Statut** | Implémenté dans la V1 — preuve de Phase 4 à collecter |

**Description.** Un utilisateur authentifié fournit l'identifiant d'un document qui ne lui appartient
pas ; en V1, le backend vérifie seulement que la requête est authentifiée et retourne le document
sans contrôle de propriétaire (ni restriction au rôle `ADMIN` en lecture seule).

**Préconditions.**
- Application V1 démarrée, comptes et documents fictifs seedés.
- Jeton valide de `user.a` (`$TOKEN_A`) et document `$DOC_B` appartenant à `user.b` (`id` connu ou
  énumérable).
- Le compte `user.a` n'est pas propriétaire de `$DOC_B` et n'est pas `ADMIN`.

**Reproduction (cible V1).**

```bash
# 1. Connexion de user.a
TOKEN_A=$(curl -s -X POST http://127.0.0.1:18000/api/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"user.a@lab.test","password":"<MDP_A>"}' | python -c "import json,sys; print(json.load(sys.stdin)['access_token'])")

# 2. Lecture du document de user.b avec le jeton de user.a (remplacer <DOC_B>)
curl -i -s http://127.0.0.1:18000/api/documents/<DOC_B> \
  -H "Authorization: Bearer $TOKEN_A"
```

**Résultat attendu vulnérable (V1).** `HTTP 200` avec le titre et le contenu du document de
`user.b` (fuite de données confidentielles).

**Résultat attendu sécurisé (V2).** Refus `403` (ou `404` selon la politique choisie) si le
demandeur n'est ni propriétaire ni `ADMIN` ; un `ADMIN` obtient le document en lecture seule. Test
automatisé d'intégration couvrant `propriétaire`, `autre USER`, `ADMIN`, `anonyme`.

**Correction envisagée (V2).** Filtrer la requête par `owner_id = utilisateur_courant` ou vérifier
explicitement le rôle `ADMIN` (lecture seule) dans la couche service, avant toute sérialisation.

**Preuves à produire.** Requête/réponse Burp ou `curl` avant/après, test d'intégration, résultat
attendu consigné dans `docs/AUDIT_REPORT.md`.

---

## LAB-02 — Escalade horizontale (modification / suppression du document d'autrui)

| Champ | Valeur |
|---|---|
| **ID** | `LAB-02` |
| **Titre** | Modification et suppression du document d'un autre utilisateur |
| **Catégorie OWASP** | Top 10:2025 A01 – Broken Access Control ; API Top 10:2023 API1 & API5 (BFLA) |
| **CWE** | CWE-639 / CWE-862 (Missing Authorization) |
| **Composant / endpoint** | `PUT /api/documents/{id}`, `DELETE /api/documents/{id}` |
| **Menace STRIDE** | Tampering (T3) |
| **Exigences ASVS** | 8.2.2, 8.3.1 |
| **Statut** | Implémenté dans la V1 — preuve de Phase 4 à collecter |

**Description.** En V1, les opérations d'écriture et de suppression vérifient l'authentification mais
pas la propriété du document : `user.a` peut modifier le titre/contenu du document de `user.b` ou le
supprimer. L'`ADMIN` ne doit pas non plus pouvoir modifier/supprimer le document d'autrui en V2.

**Préconditions.**
- Application V1, `$TOKEN_A` valide, `$DOC_B` appartenant à `user.b`.
- La liste `GET /api/documents` de `user.a` ne contient pas `$DOC_B` (filtrage de liste actif).

**Reproduction (cible V1).**

```bash
# Modification du document de user.b
curl -i -s -X PUT http://127.0.0.1:18000/api/documents/<DOC_B> \
  -H "Authorization: Bearer $TOKEN_A" -H 'Content-Type: application/json' \
  -d '{"title":"Document altéré par user.a","content":"Contenu modifié"}'

# Suppression du document de user.b
curl -i -s -X DELETE http://127.0.0.1:18000/api/documents/<DOC_B> \
  -H "Authorization: Bearer $TOKEN_A"
```

> Note : n'utiliser qu'un seul des deux tests par document de test, ou recréer le document entre les
> deux, pour conserver une preuve exploitable.

**Résultat attendu vulnérable (V1).** `PUT` → `200` avec le document modifié ; `DELETE` → `204` (ou
`200`) ; le document de `user.b` est effectivement altéré/supprimé.

**Résultat attendu sécurisé (V2).** `403` (ou `404`) pour un non-propriétaire, y compris pour un
`ADMIN` en écriture/suppression ; le document reste inchangé. Le propriétaire conserve ses droits
`200`/`204`.

**Correction envisagée (V2).** Charger le document et vérifier `document.owner_id == current_user.id`
dans la couche service avant modification/suppression ; ne jamais se fier à un `owner_id` fourni par
le client ; journaliser les refus.

**Preuves à produire.** Captures Burp (requête + réponse), vérification de l'état en base avant/après,
tests d'intégration.

---

## LAB-03 — Escalade verticale et accès aux endpoints d'administration

| Champ | Valeur |
|---|---|
| **ID** | `LAB-03` |
| **Titre** | Accès d'un `USER` aux fonctions d'administration (escalade verticale) |
| **Catégorie OWASP** | Top 10:2025 A01 – Broken Access Control ; API Top 10:2023 API5 – Broken Function Level Authorization |
| **CWE** | CWE-285 (Improper Authorization), CWE-269 (Improper Privilege Management) |
| **Composant / endpoint** | `GET /api/admin/users`, `PATCH /api/admin/users/{id}/role`, `PATCH /api/admin/users/{id}/activation`, `GET /api/admin/stats` |
| **Menace STRIDE** | Elevation of Privilege (T14) |
| **Exigences ASVS** | 8.2.1, 8.3.1 |
| **Statut** | Implémenté dans la V1 — preuve de Phase 4 à collecter |

**Description.** En V1, les routes `/api/admin/*` exigent un jeton valide mais ne contrôlent pas le
rôle `ADMIN` : un `USER` peut lister les comptes, changer son propre rôle en `ADMIN` ou désactiver
d'autres comptes.

**Préconditions.**
- Application V1, `$TOKEN_A` d'un compte `USER` authentifié, `$ADMIN_ID`/`$USER_B_ID` connus ou
  énumérables.

**Reproduction (cible V1).**

```bash
# Accès à la liste des utilisateurs avec un jeton USER
curl -i -s http://127.0.0.1:18000/api/admin/users -H "Authorization: Bearer $TOKEN_A"

# Auto-promotion en ADMIN (remplacer <ID_A> par l'identifiant de user.a)
curl -i -s -X PATCH http://127.0.0.1:18000/api/admin/users/<ID_A>/role \
  -H "Authorization: Bearer $TOKEN_A" -H 'Content-Type: application/json' \
  -d '{"role":"ADMIN"}'

# Désactivation du compte user.b
curl -i -s -X PATCH http://127.0.0.1:18000/api/admin/users/<ID_B>/activation \
  -H "Authorization: Bearer $TOKEN_A" -H 'Content-Type: application/json' \
  -d '{"is_active":false}'
```

**Résultat attendu vulnérable (V1).** `200` : liste des utilisateurs exposée, rôle de `user.a`
passé à `ADMIN`, compte de `user.b` désactivé.

**Résultat attendu sécurisé (V2).** `403` pour toute requête `USER` (ou jeton anonyme → `401`) sur
`/api/admin/*` ; aucun changement de rôle ou d'activation n'est appliqué. Un `ADMIN` légitime
conserve ses permissions ; un `ADMIN` ne peut pas modifier/supprimer les documents d'autrui
(`LAB-02`).

**Correction envisagée (V2).** Dépendance d'autorisation backend vérifiant le rôle relu depuis la
base (`current_user.role == ADMIN` et `is_active`), appliquée à chaque route admin via un routeur
dédié ; interdiction de modifier son propre rôle ou de désactiver son propre compte (implémenté
et testé dans le socle sécurisé de la phase 2, ce qui empêche aussi de supprimer le dernier
administrateur actif par auto-modification).

**Preuves à produire.** Captures Burp, tests d'intégration par rôle (`anonyme`, `USER`, `ADMIN`),
journal des refus.

---

## LAB-04 — Injection SQL dans la recherche de documents

| Champ | Valeur |
|---|---|
| **ID** | `LAB-04` |
| **Titre** | Injection SQL via le paramètre de recherche `q` |
| **Catégorie OWASP** | Top 10:2025 A05 – Injection |
| **CWE** | CWE-89 (SQL Injection) |
| **Composant / endpoint** | `GET /api/documents/search?q=...` |
| **Menace STRIDE** | Tampering (T5), Information Disclosure |
| **Exigences ASVS** | 2.2.1, 2.2.2 |
| **Statut** | Implémenté dans la V1 — preuve de Phase 4 à collecter |

**Description.** En V1, la recherche construit la clause SQL par concaténation de chaîne (par
exemple `text(f"... LIKE '%{q}%'")`), ce qui permet de manipuler la requête. En V2, la requête est
paramétrée et `q` est validé (longueur, liste blanche de caractères ou échappement des jokers SQL
`%`/`_`).

**Préconditions.**
- Application V1, `$TOKEN_A` valide (`user.a`), au moins un document appartenant à `user.b` en base
  (`$DOC_B`), et un document à `user.a`.

**Reproduction (cible V1).**

```bash
# Recherche légitime (ne doit retourner que les documents de user.a)
curl -i -s -G http://127.0.0.1:18000/api/documents/search \
  --data-urlencode 'q=contrat' -H "Authorization: Bearer $TOKEN_A"

# Tentative d'injection SQL (retourne les documents de tous les utilisateurs)
curl -i -s -G http://127.0.0.1:18000/api/documents/search \
  --data-urlencode "q=' OR '1'='1" -H "Authorization: Bearer $TOKEN_A"

# Variante de test (dans le laboratoire local uniquement)
curl -i -s -G http://127.0.0.1:18000/api/documents/search \
  --data-urlencode "q=' UNION SELECT ... --" -H "Authorization: Bearer $TOKEN_A"
```

**Résultat attendu vulnérable (V1).** La charge `' OR '1'='1` retourne des documents n'appartenant
pas à `user.a` (dont `$DOC_B`), ou une erreur SQL détaillée (voir aussi `LAB-08`).

**Résultat attendu sécurisé (V2).** La charge est traitée comme une chaîne littérale : `200` avec
une liste vide (ou uniquement des correspondances légitimes de `user.a`), aucune erreur SQL, aucun
document d'autrui. Les requêtes paramétrées empêchent toute modification de la structure SQL.

**Correction envisagée (V2).** Requête SQLAlchemy avec `Document.title.ilike(bindparam)` / clauses
`and_`/`or_` paramétrées, jamais de f-string dans `text()`/`execute()` ; filtre `owner_id` appliqué ;
test unitaire du service avec charges d'injection ; règle Semgrep `python-sql-fstring` bloquante en
phase sécurisée.

**Preuves à produire.** Requêtes/réponses, extrait de log SQL (sans secret), test d'intégration,
rapport Semgrep avant/après.

---

## LAB-05 — XSS stocké dans le contenu d'un document

| Champ | Valeur |
|---|---|
| **ID** | `LAB-05` |
| **Titre** | XSS stocké via le contenu d'un document |
| **Catégorie OWASP** | Top 10:2025 A05 – Injection ; API Top 10:2023 API3 (mass assignment/propriétés) et API8 |
| **CWE** | CWE-79 (Cross-site Scripting) |
| **Composant / endpoint** | `POST /api/documents`, `PUT /api/documents/{id}`, affichage frontend du document |
| **Menace STRIDE** | Tampering (T6), Information Disclosure (T11) |
| **Exigences ASVS** | 1.2.1, 1.3.1, 3.2.2 |
| **Statut** | Implémenté dans la V1 — preuve de Phase 4 à collecter |

**Description.** En V1, le backend stocke le contenu sans neutralisation HTML et le frontend rend le
contenu avec `dangerouslySetInnerHTML` (ou équivalent). La CSP inclut volontairement `unsafe-inline`
(documenté ici) et le JWT est stocké dans `localStorage`. Une victime qui affiche le document
exécute le script de l'attaquant (par exemple pour lire le jeton de la victime).

**Préconditions.**
- Application V1, `$TOKEN_A` (attaquant), `$TOKEN_B` (victime), `$TOKEN_ADMIN` (admin pouvant lire
  tous les documents) ; interface frontend accessible sur `http://127.0.0.1:13000`.
- Navigateur ou Burp pour vérifier l'exécution (par exemple via un appel vers un point de collecte
  local autorisé, sans cible externe).

**Reproduction (cible V1).**

```bash
# 1. user.a crée un document contenant une charge XSS stockée
curl -i -s -X POST http://127.0.0.1:18000/api/documents \
  -H "Authorization: Bearer $TOKEN_A" -H 'Content-Type: application/json' \
  -d '{"title":"Compte rendu","content":"<img src=x onerror=alert(document.domain)>"}'

# 2. La victime (user.b ou admin) ouvre le document dans l'interface
#    -> http://127.0.0.1:13000/documents/<ID>  (route cible)
```

**Résultat attendu vulnérable (V1).** Le script s'exécute dans le navigateur de la victime lors de
l'affichage (boîte `alert` ou requête de collecte locale), confirmant l'exécution de code côté
client ; le jeton en `localStorage` est lisible par le script.

**Résultat attendu sécurisé (V2).** Le contenu est affiché comme texte inerte (échappement HTML /
`textContent`, ou sanitisation avec une bibliothèque reconnue si le HTML riche est requis) ; aucun
script exécuté ; la CSP n'autorise plus `unsafe-inline` (nonces/hashes ou `script-src 'self'`).
Réponse API inchangée pour les utilisateurs légitimes.

**Correction envisagée (V2).** Rendu React en texte (`{document.content}`) sans
`dangerouslySetInnerHTML`, ou `DOMPurify` avec liste blanche stricte si nécessaire ; en-tête CSP
strict (`default-src 'self'`, `script-src 'self'`, `object-src 'none'`, `frame-ancestors 'none'`) ;
évaluer le passage des jetons en cookies `HttpOnly`/`Secure`/`SameSite` + CSRF.

**Preuves à produire.** Capture Burp de la création, capture navigateur/ZAP de l'exécution (avant),
capture après correction montrant le texte échappé, en-têtes CSP avant/après.

---

## LAB-06 — Mauvaise configuration CORS

| Champ | Valeur |
|---|---|
| **ID** | `LAB-06` |
| **Titre** | Politique CORS trop permissive |
| **Catégorie OWASP** | Top 10:2025 A02 – Security Misconfiguration ; API Top 10:2023 API8 – Security Misconfiguration |
| **CWE** | CWE-942 (Permissive Cross-domain Policy) |
| **Composant / endpoint** | Middleware CORS FastAPI (toutes routes `/api/*`) |
| **Menace STRIDE** | Information Disclosure (T10) |
| **Exigences ASVS** | 3.4.2 |
| **Statut** | Implémenté dans la V1 — preuve de Phase 4 à collecter |

**Description.** En V1, le middleware CORS autorise des origines non fiables (wildcard `*` ou
réflexion arbitraire de l'en-tête `Origin`) avec les méthodes et en-têtes sensibles, permettant à un
site tiers de lire les réponses authentifiées d'un utilisateur. En V2, seules les origines de
`CORS_ORIGINS` (`http://localhost:13000`, `http://127.0.0.1:13000`) sont autorisées, avec méthodes
et en-têtes limités.

**Préconditions.**
- Application V1, `$TOKEN_A` valide ; requête avec en-tête `Origin` forgé (Burp/curl).

**Reproduction (cible V1).**

```bash
# Requête simple avec origine non autorisée
curl -i -s http://127.0.0.1:18000/api/documents \
  -H "Authorization: Bearer $TOKEN_A" -H 'Origin: http://attaquant.local'

# Pré-vérification (preflight) pour une méthode d'écriture
curl -i -s -X OPTIONS http://127.0.0.1:18000/api/documents \
  -H 'Origin: http://attaquant.local' \
  -H 'Access-Control-Request-Method: DELETE' \
  -H 'Access-Control-Request-Headers: authorization,content-type'
```

**Résultat attendu vulnérable (V1).** La réponse contient
`Access-Control-Allow-Origin: *` ou reflète `http://attaquant.local`, avec des méthodes sensibles
autorisées (`GET, POST, PUT, DELETE`) : un site tiers pourrait lire les réponses.

**Résultat attendu sécurisé (V2).** Aucun en-tête `Access-Control-Allow-Origin` n'est renvoyé pour
`http://attaquant.local` ; pour `http://localhost:13000` / `http://127.0.0.1:13000`, l'en-tête
renvoie exactement l'origine autorisée, avec méthodes et en-têtes strictement nécessaires ; jamais
de wildcard avec `allow_credentials=True`.

**Correction envisagée (V2).** `CORSMiddleware(allow_origins=settings.cors_origins_list,
allow_credentials=False, allow_methods=["GET","POST","PUT","PATCH","DELETE"],
allow_headers=["Authorization","Content-Type"])` ; origines issues de `.env` ; test automatisé
vérifiant l'absence d'en-tête CORS pour une origine inconnue.

**Preuves à produire.** En-têtes avant/après (Burp/curl), configuration CORS dans le code, test
d'intégration.

---

## LAB-07 — Faiblesses de validation JWT

| Champ | Valeur |
|---|---|
| **ID** | `LAB-07` |
| **Titre** | Validation JWT affaiblie (algorithme, signature, claims) |
| **Catégorie OWASP** | Top 10:2025 A07 – Authentication Failures ; API Top 10:2023 API2 – Broken Authentication |
| **CWE** | CWE-347 (Improper Verification of Cryptographic Signature), CWE-345 (Insufficient Verification of Data Authenticity) |
| **Composant / endpoint** | Dépendance d'authentification (`Authorization: Bearer`) sur toutes les routes protégées |
| **Menace STRIDE** | Spoofing (T1), Elevation of Privilege (T15) |
| **Exigences ASVS** | 7.2.1, 9.1.1, 9.1.2, 9.2.1, 9.2.3 |
| **Statut** | Implémenté dans la V1 — preuve de Phase 4 à collecter |

**Description.** En V1, le décodage du jeton est volontairement faible : par exemple
`jwt.decode(..., options={"verify_signature": False})` (ou acceptation de l'algorithme `none`, ou
absence de contrôle de `exp`/`iss`/`aud`). Un attaquant peut forger un jeton avec `sub`/`role`
arbitraires (par exemple `role: ADMIN`) pour usurper un compte. Les contrôles de base
(`revoked_tokens`, vérification de l'utilisateur actif) restent décrits séparément ; en V1, la
faiblesse se situe dans la validation cryptographique et des claims.

**Préconditions.**
- Application V1, un compte `USER` existant (`user.a@lab.test`) et un compte `ADMIN`
  (`admin@lab.test`), ou un jeton valide de `user.a` récupéré par `/api/auth/login`.
- Outil local pour fabriquer/modifier un JWT (script Python local avec `PyJWT`, Burp JWT Editor ou
  équivalent), strictement sur l'application du groupe.

**Reproduction (cible V1).**

```bash
# 1. Récupérer un jeton légitime de user.a (puis en inspecter les claims)
#    Exemple de charge utile visée : sub = id de admin, role = ADMIN

# 2. Variante "alg: none" : en-tête {"alg":"none","typ":"JWT"} et signature vide
#    (jwt.encode(payload, key=None, algorithm="none"))

# 3. Variante "signature non vérifiée" : modifier le payload d'un jeton existant
#    (role ADMIN, sub admin) sans recalculer la signature

# 4. Appeler une route protégée avec le jeton forgé
curl -i -s http://127.0.0.1:18000/api/admin/users \
  -H "Authorization: Bearer <JETON_FORGE>"
```

**Résultat attendu vulnérable (V1).** Le jeton forgé est accepté (`200` sur une route admin ou accès
aux données d'un autre utilisateur), alors que sa signature/claims ne sont pas valides.

**Résultat attendu sécurisé (V2).** `401` pour tout jeton forgé, `alg: none`, signature altérée,
algorithme non attendu, `exp` dépassé, `iss`/`aud` incorrects ; seule la configuration HS256 avec un
secret robuste est acceptée ; le `jti` révoqué est refusé ; le rôle et l'état actif sont vérifiés.
Tests unitaires couvrant chaque variante d'attaque.

**Correction envisagée (V2).** `jwt.decode(token, settings.jwt_secret,
algorithms=[settings.jwt_algorithm], audience=settings.jwt_audience, issuer=settings.jwt_issuer,
options={"require": ["exp","iat","sub","jti","iss","aud"]})` avec `JWT_ALGORITHM=HS256` uniquement,
rejet des jetons non conformes, relu de l'utilisateur en base, règle Semgrep
`python-jwt-verify-signature-disabled` bloquante.

**Preuves à produire.** Jetons de test triviaux (jamais de vrai secret), requêtes/réponses avant et
après, tests unitaires.

---

## LAB-08 — Divulgation d'informations techniques

| Champ | Valeur |
|---|---|
| **ID** | `LAB-08` |
| **Titre** | Exposition d'endpoints techniques et messages d'erreur détaillés |
| **Catégorie OWASP** | Top 10:2025 A02 – Security Misconfiguration ; API Top 10:2023 API8 |
| **CWE** | CWE-200 (Exposure of Sensitive Information), CWE-209 (Error Message Information Leak), CWE-497 |
| **Composant / endpoint** | `/actuator/health`, `/actuator/metrics`, `/actuator/env`, réponses d'erreur non maîtrisées |
| **Menace STRIDE** | Information Disclosure (T9) |
| **Exigences ASVS** | 16.5.1, 13.3.1 (non-divulgation des secrets) |
| **Statut** | Implémenté dans la V1 — preuve de Phase 4 à collecter |

**Description.** En V1, des équivalents de laboratoire des endpoints Actuator sont exposés sans
authentification et les erreurs non gérées renvoient des traces détaillées (chemins, requêtes SQL,
versions). `/actuator/env` ne contient **que des valeurs fictives** (`CHANGE_ME`, `lab-demo-*`) :
aucun secret réel n'est jamais placé dans cet endpoint ni dans le code.

**Préconditions.**
- Application V1 démarrée ; endpoints `/actuator/*` activés uniquement en V1
  (`ENVIRONMENT=lab`).

**Reproduction (cible V1).**

```bash
# Accès anonyme aux endpoints techniques
curl -i -s http://127.0.0.1:18000/actuator/health
curl -i -s http://127.0.0.1:18000/actuator/metrics
curl -i -s http://127.0.0.1:18000/actuator/env

# Provoquer une erreur (ex. identifiant non numérique ou paramètre invalide)
curl -i -s http://127.0.0.1:18000/api/documents/abc \
  -H "Authorization: Bearer $TOKEN_A"
```

**Résultat attendu vulnérable (V1).** `/actuator/env` retourne des propriétés internes (fictives),
`/actuator/metrics` des métriques internes, et les erreurs exposent une trace de pile ou des
détails SQL/chemins.

**Résultat attendu sécurisé (V2).** `/actuator/env` et `/actuator/metrics` sont supprimés ou
inaccessibles (fictifs ou protégés par rôle `ADMIN` avec données minimales) ; `/actuator/health`
n'expose qu'un état minimal ; les erreurs renvoient un message générique et un identifiant de
corrélation, sans trace, chemin, requête SQL, secret ni jeton. Les détails restent dans les logs
internes.

**Correction envisagée (V2).** Supprimer les routes `/actuator/*` de la version sécurisée (ou les
restreindre), gestionnaire d'exceptions global FastAPI renvoyant un format générique, désactivation
de `debug`, validation des paramètres de chemin (types), règle Semgrep et tests d'intégration.

**Preuves à produire.** Requêtes/réponses `curl` avant/après, comparaison des réponses d'erreur,
capture ZAP, vérification qu'aucun secret réel n'apparaît.

---

## Contrôles de base actifs dans le socle sécurisé actuel (phase 2) et à conserver en V1 (hors des 8 scénarios)

Ces contrôles sont déjà implémentés et testés dans le socle sécurisé de la phase 2 ; ils seront
conservés en V1 afin qu'aucune vulnérabilité non documentée n'existe :

| Contrôle | Mécanisme | Vérification prévue |
|---|---|---|
| Hachage des mots de passe | Argon2id (`argon2-cffi`) | Test unitaire : le hachage n'est jamais réversible ; format Argon2id |
| Limitation des tentatives | Table `login_attempts` (email, IP, fenêtre `LOGIN_WINDOW_MINUTES`, seuil `LOGIN_MAX_ATTEMPTS`) | Test d'intégration : `429` au-delà du seuil |
| Révocation à la déconnexion | `POST /api/auth/logout` → `revoked_tokens` ; contrôle du `jti` à chaque requête | Test : jeton révoqué → `401` |
| Validation des entrées | Schémas Pydantic `extra="forbid"`, listes blanches | Test : champ inconnu → `422` |
| Propriétaire imposé serveur | `owner_id` ignoré s'il est fourni par le client | Test : création avec `owner_id` d'autrui → propriétaire = demandeur |
| Liste filtrée | `GET /api/documents` limité au propriétaire (hors lecture admin) | Test : `user.a` ne voit pas les documents de `user.b` |
| En-têtes de sécurité | Middleware d'en-têtes (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, CSP avec `unsafe-inline` en V1) | Vérification `curl -I` |
| Pas de HSTS en local | Limitation documentée (HTTP local) | — |

> **Rappel** : la CSP `unsafe-inline` et le stockage du JWT en `localStorage` sont des choix
> assumés de la version V1, liés à `LAB-05`, et doivent être corrigés en V2.
