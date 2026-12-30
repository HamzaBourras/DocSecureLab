# Semgrep - Phase 4

- Version: Semgrep 1.190.0
- Command: `semgrep scan --config security/semgrep/semgrep.yml --config p/python --metrics off --sarif --output docs/evidence/semgrep/semgrep_phase4.sarif backend`
- Scope: backend Python
- Files scanned: 40
- Rules executed: 156
- Findings: 4 blocking findings
- SARIF report: `semgrep_phase4.sarif`

## Findings

| Rule | Location | Interpretation | Manual correlation |
|---|---|---|---|
| `security.semgrep.python-cors-wildcard` | `backend/app/main.py:56` | Wildcard CORS configuration | Confirmed by LAB-06 |
| `python.fastapi.security.wildcard-cors.wildcard-cors` | `backend/app/main.py:58` | Wildcard CORS configuration | Duplicate tool detection; same LAB-06 issue |
| `python.sqlalchemy.security.audit.avoid-sqlalchemy-text.avoid-sqlalchemy-text` | `backend/app/services/document_service.py:75` | Dynamic SQL text construction | Confirmed by LAB-04 |
| `python.jwt.security.unverified-jwt-decode.unverified-jwt-decode` | `backend/app/services/token_service.py:61` | JWT decoded without signature verification | Confirmed by LAB-07 |

All findings were reviewed against the manual Burp/API results before being classified as confirmed vulnerabilities.
