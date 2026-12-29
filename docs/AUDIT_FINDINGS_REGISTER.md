# Registre initial des constatations — DocSecure Lab

> Registre préparatoire de Phase 3. Il contient uniquement les huit scénarios LAB-01 à LAB-08
> autorisés par le périmètre. Aucun scénario n'est confirmé par ce tableau ; les statuts passeront à
> `CONFIRMED` uniquement après reproduction et preuve en Phase 4.

## Statuts

| Statut | Signification |
|---|---|
| `NOT TESTED` | La procédure n'a pas encore été exécutée dans la campagne de référence. |
| `POTENTIAL` | Une piste existe mais la reproduction ou l'impact n'est pas encore démontré. |
| `CONFIRMED` | Le comportement est reproductible, l'impact est démontré et une preuve assainie est liée. |
| `FALSE POSITIVE` | L'alerte ou l'hypothèse a été réfutée par vérification. |

## Registre

| ID | Vulnérabilité ou anomalie | Composant / endpoint | Méthode de détection prévue | Statut Phase 3 | Gravité provisoire | Preuve | Responsable |
|---|---|---|---|---|---|---|---|
| LAB-01 | IDOR/BOLA en lecture des métadonnées d'un document d'autrui | Backend — `GET /api/documents/{id}` | Test manuel Burp/curl + test d'accès croisé | `NOT TESTED` | Élevée, à qualifier | À produire dans `docs/evidence/burp/` | À attribuer |
| LAB-02 | Modification ou suppression du document d'un autre utilisateur | Backend — `PUT`/`DELETE /api/documents/{id}` | Test manuel avec document dédié + vérification d'état | `NOT TESTED` | Élevée, à qualifier | À produire dans `docs/evidence/burp/` | À attribuer |
| LAB-03 | Accès USER aux fonctions d'administration | Backend — `/api/admin/*` | Test manuel par rôle + vérification base/API | `NOT TESTED` | Critique, à qualifier | À produire dans `docs/evidence/burp/` | À attribuer |
| LAB-04 | Injection SQL dans la recherche | Backend — `GET /api/documents/search?q=` | Test manuel borné + revue Semgrep + reproduction API | `NOT TESTED` | Élevée, à qualifier | `docs/evidence/burp/` et `semgrep/` | À attribuer |
| LAB-05 | XSS stocké dans la description d'un document | Frontend/backend — description et rendu React | Test DOM, navigateur local et revue de CSP | `NOT TESTED` | Élevée, à qualifier | À produire dans `docs/evidence/burp/`/`zap/` | À attribuer |
| LAB-06 | Politique CORS permissive | Backend — middleware CORS | Préflight et requête simple avec origine non autorisée | `NOT TESTED` | Moyenne, à qualifier | À produire dans `docs/evidence/burp/`/`zap/` | À attribuer |
| LAB-07 | Validation JWT affaiblie | Backend — `decode_access_token` | Tests de jetons altérés, expirés et `alg:none` en local | `NOT TESTED` | Critique, à qualifier | À produire dans `docs/evidence/burp/` | À attribuer |
| LAB-08 | Endpoints techniques et erreurs détaillées exposés | Backend — `/actuator/*`, gestionnaire d'erreurs | Requêtes anonymes et erreur contrôlée | `NOT TESTED` | Moyenne, à qualifier | À produire dans `docs/evidence/zap/`/`burp/` | À attribuer |

## Règles de mise à jour

- ne pas ajouter de nouvelle vulnérabilité sans justification et décision de périmètre ;
- renseigner une preuve avant de passer un scénario à `CONFIRMED` ;
- conserver les requêtes/réponses assainies et les références de commit ;
- inscrire les faux positifs et les limites au lieu de supprimer les résultats ;
- ne pas mélanger les résultats V1 avec les corrections V2.
