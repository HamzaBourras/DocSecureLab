"""Hachage Argon2id et vérification des mots de passe."""

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError
from argon2.low_level import Type

_hasher = PasswordHasher(
    time_cost=3,
    memory_cost=65536,
    parallelism=4,
    hash_len=32,
    salt_len=16,
    type=Type.ID,
)

# Hachage factice utilisé pour égaliser le temps de réponse quand l'email est inconnu.
DUMMY_PASSWORD_HASH = _hasher.hash("dummy-password-for-timing-only")


def hash_password(password: str) -> str:
    """Retourne un hachage Argon2id du mot de passe fourni."""
    return _hasher.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """Vérifie un mot de passe face à un hachage Argon2 sans lever d'exception."""
    try:
        return _hasher.verify(hashed_password, password)
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False


def verify_dummy_password(password: str) -> None:
    """Consomme un temps comparable de vérification pour un compte inexistant."""
    verify_password(password, DUMMY_PASSWORD_HASH)
