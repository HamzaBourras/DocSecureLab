"""Tests unitaires de vérification de l'enregistrement des modèles."""

from app import models  # noqa: F401
from app.db.base import Base


def test_initial_tables_are_registered() -> None:
    """Les quatre tables de la migration initiale sont déclarées."""
    expected = {"users", "documents", "revoked_tokens", "login_attempts"}
    assert expected.issubset(set(Base.metadata.tables))


def test_phase2_columns_are_registered() -> None:
    """Les modèles reflètent le schéma cible de la phase 2."""
    users = Base.metadata.tables["users"]
    documents = Base.metadata.tables["documents"]

    assert "username" in users.c
    assert "full_name" not in users.c
    assert users.c.username.unique is True

    for column in ("description", "filename", "content_type", "file_size", "file_path"):
        assert column in documents.c
    assert "content" not in documents.c
    assert documents.c.file_path.unique is True
    assert documents.c.file_size.nullable is False
    assert "owner_id" in documents.c
