# Rapport technique et méthodologie d'audit — DocSecure Lab

> **État : Phase 4 — campagne locale en cours.** Les résultats ci-dessous correspondent à des
> vérifications reproduites sur la V1 locale et à des preuves assainies. La correction V2 et la
> Phase 5 ne sont pas commencées.

## 1. Informations générales

| Champ | Valeur |
|---|---|
| Projet | DocSecure Lab — audit offensif et sécurisation d'une application Web et de ses API REST |
| Module | Sécurité des applications — Master SDIA, ENSET Mohammedia |
| Version préparée | V1 intentionnellement vulnérable, branche `audit/v1-vulnerable` |
| Référence Git | Commit `6aeec0f1397ab270820e717853ddda9ddae90085`, tag `v1.0-vulnerable` |
| Version corrigée | V2 prévue, branche/tag dédiés à créer après l'audit |
| Environnement | Local uniquement — `http://127.0.0.1:13000` (frontend), `http://127.0.0.1:18000` (API) |
| Référentiels | OWASP Top 10:2025, OWASP API Security Top 10:2023, OWASP WSTG, OWASP ASVS 5.0 |
| Données | Comptes et documents fictifs définis localement par `.env` |
| Membres du groupe | Asaad FETHALLAH & Hamza BOURRAS |

## 2. Synthèse de Phase 3

DocSecure Lab est une application académique de gestion de documents confidentiels utilisée pour
illustrer le cycle complet d'un audit de sécurité applicative : conception d'une version
fonctionnelle, préparation d'une V1 vulnérable, audit contrôlé, documentation des risques puis
sécurisation en V2.

La V1 contient huit scénarios intentionnels `LAB-01` à `LAB-08`. Le rapport de validation présent
dans `docs/lab/V1_VALIDATION_REPORT.md` documente une campagne antérieure annoncée comme 8/8
`CONFIRMED`. Cette information est une référence documentaire ; elle ne remplace pas la collecte
des preuves de la Phase 4 prévue par le présent rapport.

## 3. Contexte, objectifs et périmètre

### 3.1 Objectifs pédagogiques

- comprendre les frontières de confiance d'une application Web/API conteneurisée ;
- relier les contrôles de sécurité aux menaces STRIDE et aux exigences ASVS ;
- reproduire uniquement dans le laboratoire local des scénarios d'accès non autorisé,
  d'injection, de XSS, de mauvaise configuration et de validation JWT ;
- distinguer une alerte automatique, une anomalie et une vulnérabilité confirmée ;
- produire des preuves assainies et une comparaison V1/V2 traçable.

### 3.2 Composants inclus

- SPA React servie par Nginx sur `127.0.0.1:13000` ;
- API FastAPI/Uvicorn sur `127.0.0.1:18000` ;
- PostgreSQL 16 accessible uniquement depuis le réseau Docker interne ;
- routes d'authentification, documents, administration et endpoints `/actuator/*` de la V1 ;
- code source et configuration nécessaires aux analyses Semgrep et ASVS.

### 3.3 Exclusions et interdictions

- aucun système externe, domaine Internet, compte réel ou donnée personnelle ;
- aucun test de déni de service, de charge agressive, de saturation ou de bruteforce massif ;
- aucun accès direct destructif à la base applicative ;
- aucune suppression de volume Docker, en particulier `docker compose down -v` ;
- aucun audit de Docker Desktop, de Windows, du navigateur, de GitHub ou des fournisseurs tiers ;
- aucune correction de code ou de configuration pendant les phases de préparation et d'audit.

## 4. Présentation technique

```mermaid
flowchart LR
    U["Navigateur / proxy local"] -->|HTTP 127.0.0.1:13000| F["Nginx + React SPA"]
    F -->|proxy /api/| B["FastAPI + Uvicorn :8000"]
    A["Burp / ZAP / curl / Schemathesis"] -->|HTTP local| F
    A -->|API directe| B
    B -->|SQL sur db-net interne| D[("PostgreSQL 16")]
    B -->|volume uploads| V[("Fichiers UUID")]
```

Le backend assure l'authentification JWT, la validation des entrées, le contrôle des rôles et la
persistance. Les mots de passe sont hachés en Argon2id. Les jetons de la V1 sont volontairement
moins bien validés (`LAB-07`) ; la cohérence de l'utilisateur, du rôle et de la révocation reste
un contrôle de base documenté dans le plan V1.

Les documents sont créés via `multipart/form-data`, avec un fichier PDF/TXT/PNG/JPEG. Le fichier
est stocké dans le volume `uploads` sous un nom interne UUID ; le chemin interne n'est pas exposé
par le schéma de réponse. En V1, les contrôles d'accès sur la lecture des métadonnées et les
opérations d'écriture sont volontairement affaiblis (`LAB-01` et `LAB-02`), tandis que le
téléchargement reste protégé selon le périmètre documenté.

## 5. Méthodologie

La méthodologie détaillée, reproductible et limitée au laboratoire se trouve dans
[`docs/AUDIT_METHODOLOGY.md`](AUDIT_METHODOLOGY.md). Elle couvre la reconnaissance, les contrôles
d'authentification et d'autorisation, les tests manuels et automatisés, l'exploitation contrôlée,
la collecte des preuves et la qualification des résultats.

Les huit identifiants autorisés sont suivis dans
[`docs/AUDIT_FINDINGS_REGISTER.md`](AUDIT_FINDINGS_REGISTER.md). Aucune nouvelle constatation ne
doit être ajoutée sans décision explicite et justification.

## 6. Modélisation STRIDE et ASVS

La modélisation STRIDE détaillée se trouve dans [`docs/THREAT_MODEL.md`](THREAT_MODEL.md). Elle
couvre les actifs, les flux, les frontières de confiance, les menaces et les contrôles existants.

La matrice ASVS 5.0 se trouve dans [`docs/ASVS_MATRIX.md`](ASVS_MATRIX.md). Les statuts de
préparation Phase 3 restent `NOT TESTED` pour les vérifications qui nécessitent une preuve de
Phase 4 ; les tests unitaires ou validations précédemment documentés sont conservés comme
références, sans être transformés en preuve d'audit offensif.

## 7. Incohérences documentaires relevées

1. `README.md`, `docs/API.md`, `docs/SECURITY_SCENARIOS.md` et certaines sections de
   `docs/ASVS_MATRIX.md` décrivent encore le socle V0 comme si les vulnérabilités V1 n'étaient pas
   introduites.
2. `PROJECT_CONTEXT.md`, `docs/lab/V1_VULNERABILITY_PLAN.md` et
   `docs/lab/V1_VALIDATION_REPORT.md` décrivent la V1 comme implémentée et validée.
3. Le rapport de validation cite le commit `07f65cd` comme commit de code validé, alors que la
   branche actuelle est au commit `6aeec0f` de finalisation documentaire.
4. Le rapport de validation annonce 8/8 `CONFIRMED`, mais les dossiers `docs/evidence/*` ne
   contiennent pas encore de preuves formelles, seulement des `.gitkeep`.

Ces écarts sont signalés, pas masqués. Les résultats de Phase 4 devront être établis à partir du
code et de l'environnement réellement utilisés, avec des preuves nouvellement collectées.

## 8. Validation de Phase 3

- branche documentaire créée : `docs/phase3-audit-report` ;
- référence V1 vérifiée : `audit/v1-vulnerable`, commit `6aeec0f`, tag `v1.0-vulnerable` ;
- documentation de référence et code des composants sensibles consultés ;
- contrat OpenAPI local consulté en lecture seule ;
- aucun scan Burp/ZAP/Semgrep/Schemathesis exécuté dans cette phase ;
- aucun fichier de code, configuration Docker ou schéma de base modifié par la Phase 3 ;
- les modifications locales applicatives préexistantes restent séparées et non commitées.

## 9. Résultats de la campagne Phase 4

### 9.1 Référence et état de l'environnement

- branche documentaire auditée : `docs/phase3-audit-report` ;
- référence de code V1 : commit `6aeec0f1397ab270820e717853ddda9ddae90085`, tag
  `v1.0-vulnerable` ;
- services Docker : backend, base PostgreSQL et frontend opérationnels et sains ;
- contrôles de base : `GET /health` et la page frontend renvoient `200` ; les trois comptes fictifs
  peuvent se connecter ;
- données : 7 documents proviennent du seed V1 et un document `TestDoc` préexistant a été conservé.

Le fichier `.env` réel n'a pas été copié dans les preuves et aucune valeur de secret n'a été
enregistrée. Les modifications locales préexistantes de `.env.example` et `backend/Dockerfile`
restent hors du commit de code V1 et n'ont pas été modifiées pendant cette campagne.

### 9.2 Synthèse des scénarios

| Scénario | Résultat Phase 4 | Observation principale | Preuve |
|---|---|---|---|
| LAB-01 | `CONFIRMED` | Lecture des métadonnées d'un document d'autrui ; téléchargement resté `403` | `docs/evidence/api/LAB-01_metadata_vs_download.txt` |
| LAB-02 | `CONFIRMED` | Modification et suppression inter-utilisateurs autorisées | `docs/evidence/api/LAB-02_cross_owner_write_delete.txt` |
| LAB-03 | `CONFIRMED` | USER accède aux routes admin, s'auto-élève et désactive un compte | `docs/evidence/api/LAB-03_vertical_privilege_escalation.txt` |
| LAB-04 | `CONFIRMED` | La recherche injectée retourne les documents d'autres propriétaires | `docs/evidence/api/LAB-04_sql_injection.txt` |
| LAB-05 | `POTENTIAL` | HTML stocké et restitué brut par l'API ; exécution navigateur non démontrée | `docs/evidence/api/LAB-05_stored_xss_api.txt` |
| LAB-06 | `CONFIRMED` | `Access-Control-Allow-Origin: *` et méthodes sensibles autorisées en préflight | `docs/evidence/api/LAB-06_cors_headers.txt` |
| LAB-07 | `CONFIRMED` | Signature altérée et jeton `alg:none` acceptés | `docs/evidence/api/LAB-07_jwt_validation.txt` |
| LAB-08 | `CONFIRMED` | Actuator anonyme et traceback exposé sur erreur contrôlée | `docs/evidence/api/LAB-08_information_disclosure.txt` |

Les détails, les limites et les responsables sont tenus dans
[`docs/AUDIT_FINDINGS_REGISTER.md`](AUDIT_FINDINGS_REGISTER.md).

### 9.3 Outils demandés et disponibilité

| Outil | Résultat | Preuve / limite |
|---|---|---|
| Burp Suite Community | `NOT TESTED` | Installation détectée, mais aucune fenêtre exploitable ; `docs/evidence/burp/burp_phase4_not_tested.txt` |
| OWASP ZAP | `NOT TESTED` | Image Docker indisponible avant interruption du téléchargement ; `docs/evidence/zap/zap_phase4_not_tested.txt` |
| Semgrep | `NOT TESTED` | Commande Docker tentée, image indisponible avant résultat ; `docs/evidence/semgrep/semgrep_phase4_not_tested.txt` |
| Schemathesis | `NOT TESTED` | Binaire absent de l'environnement local ; `docs/evidence/schemathesis/schemathesis_phase4_not_tested.txt` |
| API directe locale | Exécutée | Preuves assainies dans `docs/evidence/api/` |

Aucune conclusion n'est déduite d'un outil marqué `NOT TESTED`. Les confirmations du registre
reposent sur les reproductions API manuelles et la revue du comportement observé.

### 9.4 Mise à jour ASVS

La matrice [`docs/ASVS_MATRIX.md`](ASVS_MATRIX.md) conserve les vérifications non couvertes et
relie les preuves Phase 4 aux exigences démontrées en échec. Les écarts directement établis sont
notamment : CORS (`3.4.2`), contrôle de fonction et d'objet (`8.2.1`, `8.2.2`), signature et
algorithme JWT (`9.1.1`, `9.1.2`), audience (`9.2.3`) et absence de traceback (`16.5.1`). Aucun
statut `PASS` global n'est déclaré pour la V1.

## 10. Éléments à compléter avant la fin de la Phase 4

- lancer les outils disponibles uniquement contre les URL locales ;
- réaliser les étapes GUI de Burp Suite et OWASP ZAP avec l'opérateur humain si nécessaire ;
- exécuter Semgrep et Schemathesis avec des profils non destructifs ;
- reproduire manuellement chaque alerte et classer `CONFIRMED`, `POTENTIAL` ou `FALSE POSITIVE` ;
- déposer des preuves assainies dans `docs/evidence/` ;
- compléter l'observation navigateur de LAB-05 et les éventuelles preuves GUI si les outils sont
  rendus disponibles ;
- compléter les fiches de vulnérabilités et les statuts ASVS restant non testés ;
- ne pas commencer la correction V2 avant la fin de la Phase 4/5.

## 11. Annexes

- `docs/AUDIT_METHODOLOGY.md` — méthodologie détaillée ;
- `docs/AUDIT_FINDINGS_REGISTER.md` — registre initial des huit constatations ;
- `docs/SECURITY_SCENARIOS.md` — scénarios et critères de reproduction ;
- `docs/lab/V1_VULNERABILITY_PLAN.md` — causes techniques et corrections attendues ;
- `docs/lab/V1_VALIDATION_REPORT.md` — résultats documentés d'une campagne antérieure ;
- `docs/evidence/` — preuves à collecter et à assainir.
