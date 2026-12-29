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
| `api/` | Vérifications API directes locales, avec réponses expurgées et sans prétention d'utilisation d'un outil proxy. |

## Règles de conservation

- associer chaque élément à `LAB-01` à `LAB-08`, à l'outil et au commit audité ;
- supprimer ou tronquer les mots de passe, jetons JWT, cookies, secrets, chemins personnels et
  contenus de fichiers réels ;
- conserver les requêtes/réponses minimales et les captures nécessaires à la reproduction ;
- ne jamais déposer une sortie brute contenant une donnée sensible ;
- ne pas qualifier une vulnérabilité sur la seule base d'une alerte automatique ;
- utiliser une convention telle que `LAB-XX_<outil>_<description>_<date>.<ext>`.

**État Phase 4 :** les preuves API assainies et les notes de disponibilité des outils sont déposées.
Les rapports Burp/ZAP/Semgrep/Schemathesis complets ne sont pas déclarés lorsque l'outil n'a pas
produit de résultat. Le rapport de validation V1 reste une référence documentaire distincte.
