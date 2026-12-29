"""Configuration de l'application chargée depuis les variables d'environnement."""

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Paramètres applicatifs.

    Les valeurs sensibles (mot de passe de base, secret JWT, mots de passe de
    seed) n'ont pas de valeur par défaut : elles doivent être fournies par
    l'environnement local ou Docker.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "DocSecure Lab API"
    environment: str = "lab"
    api_prefix: str = "/api"

    database_url: str
    jwt_secret: str = Field(min_length=32)
    jwt_algorithm: Literal["HS256"] = "HS256"
    access_token_expire_minutes: int = Field(default=15, gt=0, le=60)
    jwt_issuer: str = "docsecure-api"
    jwt_audience: str = "docsecure-web"

    cors_origins: str = "http://localhost:3000"

    login_max_attempts: int = Field(default=5, gt=0)
    login_window_minutes: int = Field(default=15, gt=0)

    upload_dir: str = "/data/uploads"
    max_upload_size_bytes: int = Field(default=10 * 1024 * 1024, gt=0)

    seed_user_a_email: str = "user.a@lab.test"
    seed_user_a_username: str = "user_a"
    seed_user_b_email: str = "user.b@lab.test"
    seed_user_b_username: str = "user_b"
    seed_admin_email: str = "admin@lab.test"
    seed_admin_username: str = "admin"
    seed_user_a_password: str | None = None
    seed_user_b_password: str | None = None
    seed_admin_password: str | None = None

    @property
    def cors_origins_list(self) -> list[str]:
        """Retourne la liste des origines CORS autorisées."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    """Retourne l'instance de configuration mise en cache."""
    return Settings()
