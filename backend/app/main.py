"""Point d'entrée de l'API FastAPI DocSecure Lab."""

from fastapi import FastAPI

from app.api.router import api_router
from app.api.routes.health import router as health_router
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description=(
        "API REST du projet académique DocSecure Lab — gestion de documents confidentiels. "
        "Phase actuelle : squelette d'initialisation (santé et documentation OpenAPI)."
    ),
)

app.include_router(health_router)
app.include_router(api_router)
