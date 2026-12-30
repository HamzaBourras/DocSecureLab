# Matrice avant / après correction

| Scénario | V1 — avant correction | Correction V2 | Résultat V2 mesuré | Preuve V2 |
|---|---|---|---|---|
| LAB-01 | Lecture des métadonnées d'un document tiers | Contrôle de propriété dans le service de lecture | `403` | `v2_validation_summary.md`, `captures/V2-LAB-01_idor_denied.png` |
| LAB-02 | Modification/suppression d'un document tiers | `ensure_document_ownership` pour PUT/DELETE | `403` / `403` | `v2_validation_summary.md`, tests d'intégration |
| LAB-03 | USER accède aux routes ADMIN | `require_admin` et protections d'auto-modification | `403`, auto-actions `400` | `v2_validation_summary.md`, `captures/V2-LAB-03_user_admin_denied.png` |
| LAB-04 | Injection SQL dans la recherche | Requête SQLAlchemy paramétrée, échappement `%` et `_` | Recherche bornée au propriétaire | `semgrep_v2_summary.md`, Schemathesis, `captures/V2-LAB-04_sqli_scoped.png` |
| LAB-05 | XSS stocké exécuté dans le navigateur | Rendu React en texte et CSP sans `unsafe-inline` | Aucun élément HTML injecté | Tests frontend/build, `captures/V2-LAB-05_xss_escaped_no_alert.png` |
| LAB-06 | CORS wildcard | Liste blanche issue de `CORS_ORIGINS` | Origine hostile refusée `400` | `v2_validation_summary.md`, tests de sécurité |
| LAB-07 | JWT altéré ou `alg:none` accepté | Vérification signature, algorithme, exp, issuer et audience | `401` | Tests backend, `v2_validation_summary.md` |
| LAB-08 | Actuator public et traceback exposé | Routes supprimées, erreurs génériques et validation typée | `404` / `422` sans traceback | `v2_validation_summary.md`, `captures/V2-LAB-08_actuator_removed_404.png` |

Le balayage ZAP post-correction est documenté dans `zap_post_fix_summary.md` et illustré par
`captures/V2-LAB-11_zap_post_fix_no_alerts.png`.
