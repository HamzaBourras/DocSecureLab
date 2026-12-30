# Méthodologie d'audit — DocSecure Lab

> Document de méthodologie Phase 4. Il définit les actions et les limites de la campagne d'audit
> locale. Les résultats réellement collectés sont synthétisés dans `docs/AUDIT_REPORT.md` et
> `docs/AUDIT_FINDINGS_REGISTER.md`.

## 1. Principes

- Travailler sur la V1 référencée par `audit/v1-vulnerable` et `v1.0-vulnerable`.
- Utiliser uniquement les comptes et documents fictifs du laboratoire.
- Ne jamais publier un mot de passe, jeton, cookie, secret, capture non assainie ou donnée réelle.
- Ne pas confondre un résultat d'outil avec une vulnérabilité confirmée.
- Ne pas modifier le code vulnérable pendant la Phase 4.
- Ne pas lancer de déni de service, de charge agressive, de bruteforce massif ou de suppression de
  volumes Docker.

## 2. Préconditions reproductibles

Avant toute campagne :

1. vérifier la branche, le commit et le tag de la V1 ;
2. vérifier que les trois services Docker sont `healthy` ;
3. vérifier `GET /health`, la page frontend et `/openapi.json` ;
4. vérifier que le seed est idempotent et que les trois comptes fictifs sont disponibles ;
5. conserver les identifiants de version et les commandes dans le journal de campagne ;
6. créer, si nécessaire, des documents temporaires dédiés aux scénarios destructifs.

Les tests d'intégration qui tronquent les tables doivent utiliser une base PostgreSQL isolée dont
le nom contient `test`, conformément à `docs/lab/V1_SETUP.md`. Ils ne doivent jamais viser
`docsecure_lab`.

## 3. Étapes de la campagne

### 3.1 Reconnaissance locale

- relever les routes d'`/openapi.json` ;
- identifier les routes publiques, authentifiées et administratives ;
- relever les méthodes, paramètres, formats multipart et codes de réponse attendus ;
- vérifier les en-têtes de sécurité, CORS, CSP et réponses d'erreur ;
- documenter les comptes de test utilisés sans inscrire leurs mots de passe dans les preuves.

### 3.2 Authentification et autorisation

- obtenir un jeton pour `user.a`, `user.b` et `admin` avec les mots de passe locaux ;
- vérifier les routes publiques, les routes authentifiées et les routes admin ;
- vérifier la révocation après déconnexion ;
- tester séparément les accès d'un propriétaire, d'un autre `USER`, d'un `ADMIN` et d'un anonyme ;
- rétablir l'état seedé après un scénario qui change un rôle ou l'activation d'un compte.

### 3.3 Scénarios LAB-01 à LAB-08

Chaque scénario doit suivre la même séquence : précondition, requête minimale, réponse observée,
impact, preuve assainie, reproduction indépendante, statut et référence de code.

Les critères détaillés sont dans `docs/lab/V1_VULNERABILITY_PLAN.md`. Les opérations destructives
de `LAB-02` doivent utiliser des documents dédiés ou être suivies d'une restauration contrôlée par
le seed ; les documents seedés modifiés ne sont pas automatiquement restaurés dans leur contenu.

## 4. Outils

| Outil | Objectif | Actions prévues | Résultat attendu | Limites et précautions |
|---|---|---|---|---|
| Burp Suite Community | Intercepter et modifier des requêtes HTTP | Proxy local, répétition des requêtes, comparaison des rôles, export de requêtes/réponses assainies | Requêtes reproductibles et preuves des contrôles d'accès, JWT, CORS et documents | Manipulation manuelle ; ne pas sauvegarder de jeton ou mot de passe réel ; rester sur `127.0.0.1` |
| OWASP ZAP | Analyse dynamique Web/API | Spider limité, analyse passive, active ciblée et contrôlée des URL locales | Alertes à qualifier, en-têtes et erreurs à vérifier manuellement | Les alertes sont des pistes ; exclure DoS, charge agressive et cibles externes |
| Semgrep | Analyse statique du code V1 | Exécuter les règles Python/React du dépôt, exporter SARIF/JSON, relire chaque résultat | Localisation des constructions dangereuses et faux positifs classés | SAST incomplet ; ne prouve pas l'exploitabilité à lui seul ; aucun secret dans l'artefact |
| Schemathesis | Tester le contrat OpenAPI | Générer des cas bornés et non destructifs, limiter les opérations et conserver le rapport | Erreurs de contrat, validation et statuts inattendus à reproduire | Ne pas exécuter aveuglément des mutations destructives ; isoler la base de test |
| OWASP ASVS | Vérifier les exigences de sécurité | Reprendre la matrice, relier chaque exigence à une procédure et une preuve | Statut `PASS`, `FAIL`, `NOT TESTED` ou `NOT APPLICABLE` justifié | ASVS est un référentiel ; le statut exige une preuve traçable |

## 5. Qualification des résultats

Un résultat peut devenir `CONFIRMED` uniquement si :

- le comportement est reproductible sur la V1 identifiée ;
- l'impact et la ressource affectée sont démontrés ;
- la cause technique est reliée au code ou à la configuration ;
- une preuve assainie est conservée ;
- une seconde vérification ou un test indépendant confirme l'observation.

Sinon, utiliser :

- `POTENTIAL` pour une piste non encore reproduite ;
- `FALSE POSITIVE` pour une alerte réfutée par vérification ;
- `NOT TESTED` si la procédure n'a pas été exécutée.

La gravité initiale du registre est indicative. La gravité finale doit être justifiée par l'impact,
le périmètre, les préconditions et, si retenu par l'équipe, un vecteur CVSS.

## 6. Preuves

Chaque preuve doit être assainie avant dépôt :

- tronquer ou remplacer les jetons ;
- supprimer les mots de passe, cookies, clés, secrets et chemins personnels ;
- ne pas inclure le contenu d'un fichier réel ;
- conserver la date, la branche, le commit, l'outil, la cible locale et la commande ;
- associer la preuve à `LAB-01` à `LAB-08` et au registre ;
- conserver les sorties brutes hors du dépôt si elles contiennent des données sensibles.

Convention recommandée : `LAB-XX_<outil>_<description>_<date>.<ext>`.

## 7. Intervention manuelle éventuelle

La préparation documentaire ne nécessite aucune action manuelle. Pendant la Phase 4, une
intervention humaine sera nécessaire si :

1. Burp Suite ou OWASP ZAP n'est pas installé ou demande une autorisation d'installation ;
2. le navigateur doit être configuré manuellement comme proxy ;
3. une fenêtre GUI, un certificat ou une confirmation de scan apparaît ;
4. une capture d'écran doit être contrôlée et assainie avant conservation ;
5. Git demande une authentification pour pousser la branche documentaire.

Dans ces cas, l'opérateur doit arrêter l'étape en cours, m'indiquer l'écran affiché et ne jamais
transmettre de secret. Je fournirai ensuite la procédure exacte, étape par étape.
