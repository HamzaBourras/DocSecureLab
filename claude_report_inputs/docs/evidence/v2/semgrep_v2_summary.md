# Semgrep — validation V2

- Commande : `semgrep scan --config security/semgrep/semgrep.yml --config p/python --metrics off --sarif --output docs/evidence/v2/semgrep_v2.sarif backend`
- Scope : backend Python
- Fichiers/règles : 39 fichiers analysés, 156 règles
- Résultat : **0 finding, 0 finding bloquant**
- SARIF : `semgrep_v2.sarif`
- Exécution : 30 décembre 2026, après les correctifs de contrat OpenAPI et de validation.

Les findings V1 relatifs à CORS wildcard, SQL dynamique et décodage JWT non vérifié ne sont plus
détectés après correction.
