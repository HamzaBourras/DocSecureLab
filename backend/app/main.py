"""Point d'entrée de l'API FastAPI DocSecure Lab."""

from __future__ import annotations

import logging
import traceback
import uuid
from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response

from app.api.router import api_router
from app.api.routes.actuator import router as actuator_router
from app.api.routes.health import router as health_router
from app.core.config import get_settings
from app.services.errors import ServiceError

logger = logging.getLogger(__name__)
settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="0.2.0",
    description=(
        "API REST du projet académique DocSecure Lab — gestion sécurisée de documents "
        "confidentiels (authentification JWT, rôles USER/ADMIN, stockage de fichiers)."
    ),
)


@app.middleware("http")
async def add_security_headers(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    """Ajoute un identifiant de corrélation et des en-têtes de sécurité de base."""
    request_id = uuid.uuid4().hex
    request.state.request_id = request_id
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "no-referrer")
    if request.url.path.startswith(("/api", "/health")):
        response.headers.setdefault(
            "Content-Security-Policy", "default-src 'none'; frame-ancestors 'none'"
        )
        response.headers.setdefault("Cache-Control", "no-store")
    return response


# V1 LAB-06 : politique CORS volontairement permissive (toute origine, méthode, en-tête).
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=600,
)


@app.exception_handler(ServiceError)
async def handle_service_error(request: Request, exc: ServiceError) -> JSONResponse:
    """Traduit les erreurs métier en réponses JSON génériques."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
        headers=exc.headers,
    )


@app.exception_handler(RequestValidationError)
async def handle_validation_error(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    """Retourne les erreurs de validation sans réexposer les valeurs saisies.

    Le format par défaut de FastAPI inclut ``input`` (qui peut contenir un mot
    de passe) et ``ctx`` (détails internes). Seuls le chemin et un message
    générique sont conservés.
    """
    errors = [
        {
            "loc": [str(part) for part in error.get("loc", ())],
            "msg": str(error.get("msg", "Valeur invalide.")),
        }
        for error in exc.errors()
    ]
    return JSONResponse(
        status_code=422,
        content={"detail": errors},
    )


@app.exception_handler(Exception)
async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
    """V1 LAB-08 : renvoie le message, la trace de pile et le chemin au client."""
    request_id = getattr(request.state, "request_id", uuid.uuid4().hex)
    logger.exception("Erreur interne non gérée [request_id=%s]", request_id)
    return JSONResponse(
        status_code=500,
        content={
            "detail": f"Erreur interne : {type(exc).__name__}: {exc}",
            "exception": type(exc).__name__,
            "message": str(exc),
            "traceback": traceback.format_exc(),
            "path": request.url.path,
            "request_id": request_id,
        },
    )


app.include_router(health_router)
app.include_router(actuator_router)
app.include_router(api_router)
