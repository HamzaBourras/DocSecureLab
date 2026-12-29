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
| LAB-05 | XSS stocké dans la description d'un document | Frontend/backend — description et rendu React | Stockage, restitution API et observation navigateur à compléter | `POTENTIAL` | Élevée | `docs/evidence/api/LAB-05_stored_xss_api.txt` | Asaad FETHALLAH & Hamza BOURRAS |
| LAB-06 | Politique CORS permissive | Backend — middleware CORS | Préflight et requête simple avec origine non autorisée | `CONFIRMED` | Moyenne | `docs/evidence/api/LAB-06_cors_headers.txt` | Asaad FETHALLAH & Hamza BOURRAS |
| LAB-07 | Validation JWT affaiblie | Backend — `decode_access_token` | Signature altérée et `alg:none` en local | `CONFIRMED` | Critique | `docs/evidence/api/LAB-07_jwt_validation.txt` | Asaad FETHALLAH & Hamza BOURRAS |
| LAB-08 | Endpoints techniques et erreurs détaillées exposés | Backend — `/actuator/*`, gestionnaire d'erreurs | Requêtes anonymes et erreur contrôlée | `CONFIRMED` | Moyenne | `docs/evidence/api/LAB-08_information_disclosure.txt` | Asaad FETHALLAH & Hamza BOURRAS |

## Règles de mise à jour

- ne pas ajouter de nouvelle vulnérabilité sans justification et décision de périmètre ;
- renseigner une preuve avant de passer un scénario à `CONFIRMED` ;
- conserver les requêtes/réponses assainies et les références de commit ;
- inscrire les faux positifs et les limites au lieu de supprimer les résultats ;
- ne pas mélanger les résultats V1 avec les corrections V2.

## Limites de la campagne Phase 4

- LAB-01 est confirmé pour l'accès aux métadonnées ; le téléchargement inter-utilisateurs est
  resté protégé (`403`) dans le test réalisé.
- LAB-05 est confirmé pour le stockage et la restitution HTML brute par l'API ; le scénario XSS
  complet reste classé `POTENTIAL` car son exécution dans le navigateur n'a pas été démontrée.
- Burp Suite n'a pas fourni de fenêtre exploitable ; ZAP et Semgrep n'ont produit aucun résultat
  car leurs images Docker n'étaient pas disponibles avant interruption du téléchargement.
- Schemathesis n'était pas installé localement. Ces limitations sont documentées dans les dossiers
  `docs/evidence/burp/`, `docs/evidence/zap/`, `docs/evidence/semgrep/` et
  `docs/evidence/schemathesis/`.
