"""Route de santé minimale utilisée par Docker et la supervision."""

from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(tags=["system"])


class HealthResponse(BaseModel):
    """Réponse minimale de liveness : aucune information sensible."""

    status: Literal["ok"] = "ok"


@router.get("/health", response_model=HealthResponse, summary="Vérification de santé")
def health_check() -> HealthResponse:
    """Retourne l'état minimal de l'API."""
    return HealthResponse()
