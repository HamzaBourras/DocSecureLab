"""Types Pydantic réutilisables et validation d'adresses email.

Les domaines réservés de laboratoire (``.test``, ``.example``, ``localhost``)
sont acceptés via ``test_environment=True`` après normalisation minuscule.
Aucune vérification DNS n'est effectuée (``check_deliverability=False``).
"""

from __future__ import annotations

from typing import Annotated, Any

from email_validator import EmailNotValidError, validate_email
from pydantic import AfterValidator, BeforeValidator


def _normalize_email(value: Any) -> Any:
    if isinstance(value, str):
        return value.strip().lower()
    return value


def _validate_email(value: str) -> str:
    try:
        validated = validate_email(
            value,
            allow_display_name=False,
            check_deliverability=False,
            test_environment=True,
        )
    except EmailNotValidError as exc:
        raise ValueError("Adresse email invalide.") from exc
    return validated.normalized.lower()


EmailAddress = Annotated[
    str,
    BeforeValidator(_normalize_email),
    AfterValidator(_validate_email),
]
