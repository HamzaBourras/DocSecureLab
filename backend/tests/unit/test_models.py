"""Test unitaire de vérification de l'enregistrement des modèles."""

from app import models  # noqa: F401
from app.db.base import Base


def test_initial_tables_are_registered() -> None:
    """Les quatre tables de la migration initiale sont déclarées."""
    expected = {"users", "documents", "revoked_tokens", "login_attempts"}
    assert expected.issubset(set(Base.metadata.tables))
