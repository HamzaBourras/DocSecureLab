"""Exceptions métier traduites en réponses HTTP génériques."""

from __future__ import annotations


class ServiceError(Exception):
    """Erreur applicative portant un code HTTP et un message sûr pour le client."""

    def __init__(
        self,
        detail: str,
        status_code: int = 400,
        headers: dict[str, str] | None = None,
    ) -> None:
        super().__init__(detail)
        self.detail = detail
        self.status_code = status_code
        self.headers = headers


class BadRequestError(ServiceError):
    """Requête invalide (400)."""

    def __init__(self, detail: str) -> None:
        super().__init__(detail, status_code=400)


class AuthenticationError(ServiceError):
    """Échec d'authentification (401)."""

    def __init__(self, detail: str) -> None:
        super().__init__(detail, status_code=401, headers={"WWW-Authenticate": "Bearer"})


class ForbiddenError(ServiceError):
    """Accès authentifié mais non autorisé (403)."""

    def __init__(self, detail: str) -> None:
        super().__init__(detail, status_code=403)


class NotFoundError(ServiceError):
    """Ressource introuvable (404)."""

    def __init__(self, detail: str = "Ressource introuvable.") -> None:
        super().__init__(detail, status_code=404)


class ConflictError(ServiceError):
    """Conflit de ressource (409)."""

    def __init__(self, detail: str) -> None:
        super().__init__(detail, status_code=409)


class PayloadTooLargeError(ServiceError):
    """Fichier trop volumineux (413)."""

    def __init__(self, detail: str) -> None:
        super().__init__(detail, status_code=413)


class UnsupportedMediaTypeError(ServiceError):
    """Type de fichier refusé (415)."""

    def __init__(self, detail: str) -> None:
        super().__init__(detail, status_code=415)


class RateLimitError(ServiceError):
    """Trop de tentatives (429)."""

    def __init__(self, detail: str, retry_after_seconds: int) -> None:
        super().__init__(
            detail,
            status_code=429,
            headers={"Retry-After": str(retry_after_seconds)},
        )
