# Preuves d'audit de sécurité

Ce dossier centralise les preuves d'audit **assainies** de la Phase 4 (aucun secret, jeton, cookie,
mot de passe ou donnée réelle). Les `.gitkeep` présents indiquent uniquement la structure prévue ;
ils ne constituent pas des preuves.

| Sous-dossier | Contenu attendu |
|---|---|
| `burp/` | Captures et notes des tests manuels Burp Suite Community, requêtes/réponses reproduites. |
| `zap/` | Rapports ZAP passifs, actifs et DAST (HTML/JSON), après vérification des alertes. |
| `semgrep/` | Rapports Semgrep SARIF/JSON et synthèse des faux positifs. |
| `schemathesis/` | Rapports JUnit/HTML et synthèse des erreurs détectées. |
| `asvs/` | Éléments de preuve associés aux exigences ASVS 5.0. |

## Règles de conservation

- associer chaque élément à `LAB-01` à `LAB-08`, à l'outil et au commit audité ;
- supprimer ou tronquer les mots de passe, jetons JWT, cookies, secrets, chemins personnels et
  contenus de fichiers réels ;
- conserver les requêtes/réponses minimales et les captures nécessaires à la reproduction ;
- ne jamais déposer une sortie brute contenant une donnée sensible ;
- ne pas qualifier une vulnérabilité sur la seule base d'une alerte automatique ;
- utiliser une convention telle que `LAB-XX_<outil>_<description>_<date>.<ext>`.

**État Phase 3 :** aucune preuve formelle de campagne Phase 4 n'est encore déposée. Le rapport de
validation V1 est une référence documentaire distincte et doit être vérifié indépendamment lors de
la prochaine phase.
