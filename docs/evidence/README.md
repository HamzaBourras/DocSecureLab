# Preuves d'audit de sécurité

Ce dossier centralise les preuves d'audit **assainies** (aucun secret, jeton, cookie, mot de passe
ou donnée réelle).

| Sous-dossier | Contenu attendu |
|---|---|
| `burp/` | Captures et notes des tests manuels Burp Suite Community, requêtes/réponses reproduites. |
| `zap/` | Rapports ZAP passifs, actifs et DAST (HTML/JSON), après vérification des alertes. |
| `semgrep/` | Rapports Semgrep SARIF/JSON et synthèse des faux positifs. |
| `schemathesis/` | Rapports JUnit/HTML et synthèse des erreurs détectées. |
| `asvs/` | Éléments de preuve associés aux exigences ASVS 5.0. |

**État actuel : phase d'initialisation.** Aucun audit n'a encore été exécuté ; ces dossiers sont
vides en dehors des fichiers `.gitkeep`. Les résultats seront renseignés uniquement après des tests
réellement exécutés.
