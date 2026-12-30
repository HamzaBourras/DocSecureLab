# Registre des constatations — DocSecure Lab

> Mise à jour Phase 4 : les huit scénarios autorisés ont été vérifiés sur l'instance locale V1.
> Les preuves sont assainies et conservées dans `docs/evidence/`.

## Statuts

| Statut | Signification |
|---|---|
| `NOT TESTED` | La procédure n'a pas encore été exécutée dans la campagne de référence. |
| `POTENTIAL` | Une piste existe mais la reproduction ou l'impact n'est pas encore démontré. |
| `CONFIRMED` | Le comportement est reproductible, l'impact est démontré et une preuve assainie est liée. |
| `FALSE POSITIVE` | L'alerte ou l'hypothèse a été réfutée par vérification. |

## Registre

| ID | Vulnérabilité ou anomalie | Composant / endpoint | Méthode de détection prévue | Statut Phase 4 | Gravité provisoire | Preuve | Responsable |
|---|---|---|---|---|---|---|---|
| LAB-01 | IDOR/BOLA en lecture des métadonnées d'un document d'autrui | Backend — `GET /api/documents/{id}` | Test manuel avec deux comptes + vérification du téléchargement | `CONFIRMED` | Élevée | `docs/evidence/api/LAB-01_metadata_vs_download.txt` | Asaad FETHALLAH & Hamza BOURRAS |
| LAB-02 | Modification ou suppression du document d'un autre utilisateur | Backend — `PUT`/`DELETE /api/documents/{id}` | Documents temporaires, test croisé et nettoyage | `CONFIRMED` | Élevée | `docs/evidence/api/LAB-02_cross_owner_write_delete.txt` | Asaad FETHALLAH & Hamza BOURRAS |
| LAB-03 | Accès USER aux fonctions d'administration | Backend — `/api/admin/*` | Test USER, auto-élévation et restauration du seed | `CONFIRMED` | Critique | `docs/evidence/api/LAB-03_vertical_privilege_escalation.txt` | Asaad FETHALLAH & Hamza BOURRAS |
| LAB-04 | Injection SQL dans la recherche | Backend — `GET /api/documents/search?q=` | Requête légitime puis charge d'injection bornée | `CONFIRMED` | Élevée | `docs/evidence/api/LAB-04_sql_injection.txt` | Asaad FETHALLAH & Hamza BOURRAS |
| LAB-05 | XSS stocké dans la description d'un document | Frontend/backend — description et rendu React | Stockage, restitution API et observation navigateur | `CONFIRMED` | Élevée | `docs/evidence/api/LAB-05_stored_xss_api.txt`, `captures/LAB-05_browser_stored_xss_alert.png` | Asaad FETHALLAH & Hamza BOURRAS |
| LAB-06 | Politique CORS permissive | Backend — middleware CORS | Préflight et requête simple avec origine non autorisée | `CONFIRMED` | Moyenne | `docs/evidence/api/LAB-06_cors_headers.txt` | Asaad FETHALLAH & Hamza BOURRAS |
| LAB-07 | Validation JWT affaiblie | Backend — `decode_access_token` | Signature altérée et `alg:none` en local | `CONFIRMED` | Critique | `docs/evidence/api/LAB-07_jwt_validation.txt` | Asaad FETHALLAH & Hamza BOURRAS |
| LAB-08 | Endpoints techniques et erreurs détaillées exposés | Backend — `/actuator/*`, gestionnaire d'erreurs | Requêtes anonymes et erreur contrôlée | `CONFIRMED` | Moyenne | `docs/evidence/api/LAB-08_information_disclosure.txt` | Asaad FETHALLAH & Hamza BOURRAS |

## Règles de mise à jour

- ne pas ajouter de nouvelle vulnérabilité sans justification et décision de périmètre ;
- renseigner une preuve avant de passer un scénario à `CONFIRMED` ;
- conserver les requêtes/réponses assainies et les références de commit ;
- inscrire les faux positifs et les limites au lieu de supprimer les résultats ;
- ne pas mélanger les résultats V1 avec les corrections V2.

## Retest après correction V2

Les statuts ci-dessous ne remplacent pas les constatations historiques V1 ; ils documentent le
résultat de la non-régression sur `fix/v2-security`.

| ID | Correction principale | Résultat V2 | Preuve |
|---|---|---|---|
| LAB-01 | Contrôle de propriété sur lecture et téléchargement | `PASS` — autre USER `403` | `docs/evidence/v2/v2_validation_summary.md`, `captures/V2-LAB-01_idor_denied.png` |
| LAB-02 | Contrôle de propriété sur PUT/DELETE | `PASS` — autre USER `403` / `403` | `docs/evidence/v2/v2_validation_summary.md`, tests d'intégration |
| LAB-03 | Dépendance `require_admin` et auto-protection | `PASS` — USER `403` | `captures/V2-LAB-03_user_admin_denied.png` |
| LAB-04 | Requête paramétrée et recherche bornée | `PASS` — aucun document tiers retourné | `captures/V2-LAB-04_sqli_scoped.png`, Semgrep V2 |
| LAB-05 | Rendu texte React et CSP renforcée | `PASS` — payload affiché, aucune alerte | `captures/V2-LAB-05_xss_escaped_no_alert.png` |
| LAB-06 | CORS par liste blanche | `PASS` — origine hostile refusée `400` | `docs/evidence/v2/v2_validation_summary.md`, tests de sécurité |
| LAB-07 | Validation stricte JWT | `PASS` — jeton altéré `401` | `docs/evidence/v2/v2_validation_summary.md`, tests backend |
| LAB-08 | Suppression actuator et erreurs génériques | `PASS` — `404` / `422` sans traceback | `captures/V2-LAB-08_actuator_removed_404.png`, tests backend |

Le balayage actif ZAP post-correction a terminé à 100 % avec `New Alerts: 0`; sa preuve est
`docs/evidence/v2/zap_post_fix_summary.md` et `captures/V2-LAB-11_zap_post_fix_no_alerts.png`.

## Limites de la campagne Phase 4

- LAB-01 est confirmé pour l'accès aux métadonnées ; le téléchargement inter-utilisateurs est
  resté protégé (`403`) dans le test réalisé.
- LAB-05 est confirmé par le stockage/restitution API et l'exécution de `onerror` observée dans
  le navigateur local.
- Burp Suite a fourni les requêtes/réponses manuelles et les captures LAB-00 à LAB-08.
- ZAP, Semgrep et Schemathesis ont produit des rapports conservés dans leurs sous-dossiers
  respectifs. Leurs alertes et écarts ont été corrélés aux huit scénarios, sans créer de nouvelle
  vulnérabilité hors périmètre.

## Résultats complémentaires des outils — V1

- **Semgrep 1.190.0** : 4 findings bloquants sur 40 fichiers et 156 règles. Les résultats
  concernent CORS wildcard, SQL dynamique et décodage JWT non vérifié.
- **Schemathesis 4.36.5** : 206 cas non authentifiés et 437 cas authentifiés ; les rapports
  signalent des 500, des statuts non documentés et deux réponses hors schéma.
- **OWASP ZAP 2.17.1** : rapports baseline, full scan et API conservés dans
  `docs/evidence/zap/`, complétés par les captures GUI LAB-11 à LAB-13.

## Résultats des outils — V2

- **Semgrep** : 0 finding bloquant sur 39 fichiers et 156 règles (`docs/evidence/v2/`).
- **Schemathesis** : 350/350 cas non authentifiés, 326/326 USER et 327/327 ADMIN réussis.
- **OWASP ZAP** : balayage actif post-correction terminé à 100 % avec 0 nouvelle alerte.
