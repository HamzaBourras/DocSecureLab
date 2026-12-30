# Validation V2 — DocSecure Lab

Branche d'intégration : `fix/v2-security`

Commits de correction :

- `e99d12f fix(v2): harden application against LAB-01 to LAB-08`
- `7d2cddd fix(v2): align OpenAPI responses and input bounds`

## Vérifications exécutées

- Backend : `44 passed, 8 deselected` avec la base PostgreSQL dédiée `docsecure_test`.
- Les 8 tests `v1_lab` sont exclus par défaut de la suite V2 ; ils restent disponibles dans
  l'historique V1 pour reproduire les comportements vulnérables.
- Frontend : build Docker réussi avec TypeScript et Vite.
- Services Docker : backend, frontend et PostgreSQL opérationnels et sains.
- Semgrep : `0 finding, 0 finding bloquant` sur 39 fichiers et 156 règles.
- Schemathesis non authentifié : `350/350` cas générés réussis.
- Schemathesis authentifié avec un compte USER : `326/326` cas générés réussis.
- Schemathesis authentifié avec un compte ADMIN : `327/327` cas générés réussis.

Les rapports JUnit/JSON correspondants sont conservés dans
`docs/evidence/v2/schemathesis/`. Les rapports échoués générés pendant la mise au point sont
conservés séparément comme traces d'itération et ne sont pas utilisés comme validation finale.

## Smoke test local V2

Les vérifications suivantes ont été effectuées sur `127.0.0.1` sans afficher de secret, cookie ou
jeton :

| Contrôle | Résultat observé |
|---|---:|
| Lecture d'un document par un autre USER | `403` |
| Téléchargement par un autre USER | `403` |
| Modification par un autre USER | `403` |
| Suppression par un autre USER | `403` |
| Accès USER aux routes ADMIN | `403` |
| Recherche wildcard limitée au propriétaire | `200`, sans document tiers |
| Préflight CORS depuis une origine inconnue | `400` |
| JWT à signature altérée | `401` |
| `/actuator/env` | `404` |
| Identifiant de document non numérique authentifié | `422`, sans traceback |

## Preuves GUI V2 collectées

Les captures suivantes ont été vérifiées dans l'interface locale et sont conservées dans
`captures/` ainsi que dans le paquet `claude_report_inputs/captures/` :

| Scénario | Capture | Observation |
|---|---|---|
| LAB-01 | `V2-LAB-01_idor_denied.png` | USER reçoit un écran d'accès refusé pour le document d'un autre propriétaire |
| LAB-03 | `V2-LAB-03_user_admin_denied.png` | USER reçoit `403` sur la section d'administration |
| LAB-04 | `V2-LAB-04_sqli_scoped.png` | Charge SQLi affichée comme recherche sans document tiers |
| LAB-05 | `V2-LAB-05_xss_escaped_no_alert.png` | Charge `<img ... onerror=alert(1)>` affichée comme texte, sans alerte |
| LAB-08 | `V2-LAB-08_actuator_removed_404.png` | `/actuator/env` répond `{"detail":"Not Found"}` |
| ZAP post-correction | `V2-LAB-11_zap_post_fix_no_alerts.png` | Scan actif terminé à 100 %, `New Alerts: 0` |

## Validation ZAP post-correction

OWASP ZAP 2.17.1 a exécuté un balayage actif sur l'arborescence locale de l'API
`http://127.0.0.1:18000`. L'interface a affiché `100 %`, `Scans en cours: 0`,
`Num Requests: 3703` et `New Alerts: 0`. Cette observation est conservée dans
`docs/evidence/v2/zap_post_fix_summary.md` et dans la capture GUI correspondante.

## Limites restantes

- Le balayage ZAP documente l'absence d'alertes nouvelles dans cette session ; il ne constitue
  pas une preuve de conformité globale ASVS.
- HSTS reste limité par le périmètre HTTP local ; la validation HTTPS de production est hors sujet.
- La génération et la compilation du rapport final LaTeX restent à effectuer par Claude à partir
  du paquet de remise.
