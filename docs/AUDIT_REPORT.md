# Rapport d'audit de sécurité — DocSecure Lab

> **Modèle (template) — aucun résultat n'est encore renseigné.**
> Ce fichier reprend les champs exigés par le sujet (`Projet1_CCN_SDIA.pdf`, section 10.3) pour
> chaque vulnérabilité confirmée. Il sera complété **uniquement après des tests réellement
> exécutés** sur la version vulnérable V1, puis mis à jour après sécurisation V2.
>
> **Règle** : un résultat d'outil (Semgrep, ZAP, Schemathesis) n'est jamais considéré comme une
> vulnérabilité confirmée avant vérification manuelle et reproduction. Les faux positifs sont
> consignés séparément.

## 1. Informations générales

| Champ | Valeur |
|---|---|
| Projet | DocSecure Lab — audit offensif et sécurisation d'une application Web et de ses API REST |
| Module | Sécurité des applications — Master SDIA, ENSET Mohammedia |
| Groupe / membres | À compléter |
| Version auditée (V1) | À compléter (étiquette cible `v1.0.0-audit-vulnerable`, commit : …) |
| Version corrigée (V2) | À compléter (étiquette cible `v2.0.0-secure`, commit : …) |
| Date de l'audit | À compléter |
| Environnement | Local uniquement — `http://127.0.0.1:13000` (frontend), `http://127.0.0.1:18000` (API) |
| Référentiels | OWASP Top 10:2025, OWASP API Security Top 10:2023, OWASP WSTG, OWASP ASVS 5.0 |
| Périmètre | Application DocSecure Lab (frontend, API, base PostgreSQL) et dépôt de code |

## 2. Synthèse exécutive

*(À compléter : 1 page maximum — nombre de vulnérabilités confirmées par gravité, principales
conclusions, efficacité des corrections, risques résiduels.)*

## 3. Méthodologie

1. Reconnaissance de l'application locale et de son contrat OpenAPI (`/openapi.json`).
2. Tests manuels avec **Burp Suite Community** (proxy, interception, modification des requêtes).
3. Tests automatisés **Semgrep** (SAST) et revue manuelle des résultats.
4. Tests automatisés **Schemathesis** à partir du contrat OpenAPI.
5. Analyses **OWASP ZAP** passive et active.
6. Vérification par rapport à la matrice **ASVS 5.0** (`docs/ASVS_MATRIX.md`).
7. Reproduction manuelle de chaque alerte, qualification (confirmée / faux positif) et gravité
   (CVSS ou échelle critique/haute/moyenne/faible — préciser l'échelle retenue).

Toutes les attaques ont été exécutées sur l'application du groupe, en local, avec des données
fictives.

## 4. Résultats par outil

### 4.1 Burp Suite Community

*(À compléter : périmètre, manipulations, requêtes/réponses clés, renvoi vers
`docs/evidence/burp/`.)*

### 4.2 OWASP ZAP

*(À compléter : analyse passive, analyse active, alertes examinées, faux positifs écartés, renvoi
vers `docs/evidence/zap/`.)*

### 4.3 Semgrep (SAST)

*(À compléter : nombre de règles, résultats bruts, analyse de chaque résultat, corrections,
renvoi vers `docs/evidence/semgrep/`.)*

### 4.4 Schemathesis

*(À compléter : endpoints couverts, nombre de cas générés, erreurs détectées, faux positifs,
renvoi vers `docs/evidence/schemathesis/`.)*

### 4.5 Matrice ASVS 5.0

*(Synthèse à reporter depuis `docs/ASVS_MATRIX.md` : exigences évaluées, résultats V1 / V2,
écarts justifiés.)*

## 5. Vulnérabilités confirmées

> Aucune vulnérabilité n'est confirmée à ce stade : cette section sera remplie après l'audit de la
> version V1. Utiliser un bloc par vulnérabilité confirmée, en respectant les champs de la
> section 10.3 du sujet.

### Modèle de fiche — `VULN-XX`

| Champ | Contenu |
|---|---|
| **Identifiant** | `VULN-01` (et scénario associé, ex. `LAB-01`) |
| **Catégorie OWASP** | Ex. Top 10:2025 A01 – Broken Access Control ; API Top 10:2023 API1 – BOLA ; CWE-639 |
| **Endpoint ou composant concerné** | Ex. `GET /api/documents/{id}` — couche service backend |
| **Description** | Comportement observé et cause racine |
| **Scénario de reproduction** | Étapes numérotées, comptes fictifs utilisés, requête exacte (jetons tronqués) |
| **Preuve technique** | Requête/réponse, captures assainies, référence dans `docs/evidence/...` |
| **Impact** | Confidentialité / intégrité / disponibilité ; données concernées |
| **Gravité** | Critique / Élevée / Moyenne / Faible (justification, ex. vecteur CVSS) |
| **Correction** | Modification de code / configuration, commit associé |
| **Résultat après correction** | Statut HTTP et comportement observés sur V2, preuve, test de non-régression |

## 6. Corrections implémentées et validation avant / après

### 6.1 Matrice de validation (sujet — section 8.1)

| Test | Avant (V1) | Après (V2) |
|---|---|---|
| IDOR / BOLA (`LAB-01`) | À compléter | À compléter |
| Escalade horizontale (`LAB-02`) | À compléter | À compléter |
| Accès administrateur (`LAB-03`) | À compléter | À compléter |
| Injection SQL (`LAB-04`) | À compléter | À compléter |
| XSS stocké (`LAB-05`) | À compléter | À compléter |
| Configuration CORS (`LAB-06`) | À compléter | À compléter |
| Validation JWT (`LAB-07`) | À compléter | À compléter |
| Divulgation d'informations (`LAB-08`) | À compléter | À compléter |

### 6.2 Journal des corrections

| Vulnérabilité | Correction | Commit / branche | Tests de non-régression | Statut |
|---|---|---|---|---|
| À compléter | | | | |

## 7. Risques résiduels et limites

*(À compléter après sécurisation : limites acceptées — ex. HTTP local sans HSTS, JWT en
`localStorage` ou migration cookies/CSRF, endpoints de documentation exposés, absence de WAF,
dépendances.)*

## 8. Conclusion

*(À compléter : bilan global, enseignements, conformité ASVS résiduelle, recommandations.)*

## 9. Annexes

- `docs/evidence/burp/` — preuves des tests manuels ;
- `docs/evidence/zap/` — rapports ZAP assainis ;
- `docs/evidence/semgrep/` — rapports Semgrep et analyse des faux positifs ;
- `docs/evidence/schemathesis/` — rapports Schemathesis ;
- `docs/evidence/asvs/` — preuves par exigence ASVS ;
- `docs/SECURITY_SCENARIOS.md` — description des 8 scénarios de laboratoire ;
- `docs/ASVS_MATRIX.md` — matrice de conformité détaillée.
