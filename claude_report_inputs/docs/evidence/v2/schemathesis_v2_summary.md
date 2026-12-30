# Schemathesis — validation V2

La spécification OpenAPI de l'API locale a été testée avec Schemathesis 4.36.5, sur les opérations
`GET`, avec les contrôles intégrés et `--max-examples 10`. Les jetons d'authentification ne sont
pas enregistrés en clair dans les rapports.

| Profil | Cas générés | Résultat | Rapport JUnit | Rapport JSON |
|---|---:|---|---|---|
| Sans authentification | 350 | **350 réussis, 0 échec** | `schemathesis/junit-20261230T011938Z.xml` | `schemathesis/json-20261230T011938Z.json` |
| USER authentifié | 326 | **326 réussis, 0 échec** | `schemathesis/junit-20261230T011953Z.xml` | `schemathesis/json-20261230T011953Z.json` |
| ADMIN authentifié | 327 | **327 réussis, 0 échec** | `schemathesis/junit-20261230T012246Z.xml` | `schemathesis/json-20261230T012246Z.json` |

Les rapports `011552` et `011613` correspondent aux exécutions exploratoires avant la correction
des réponses OpenAPI et des bornes de validation. Ils sont conservés pour la traçabilité, mais les
rapports ci-dessus constituent la validation V2 finale.
