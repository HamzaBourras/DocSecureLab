"""V1 LAB-08 : endpoints techniques de type Actuator exposés sans authentification.

Les valeurs renvoyées sont strictement fictives et codées en dur. Aucune variable
d'environnement réelle (secret JWT, mot de passe de base, etc.) n'est lue ici.
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter

router = APIRouter(prefix="/actuator", tags=["actuator"])


@router.get("/health", summary="Santé technique détaillée (V1 LAB-08)")
def actuator_health() -> dict[str, Any]:
    """Expose des détails internes fictifs sur les composants."""
    return {
        "status": "UP",
        "components": {
            "db": {
                "status": "UP",
                "details": {
                    "database": "PostgreSQL",
                    "name": "docsecure_lab",
                    "host": "db:5432",
                },
            },
            "diskSpace": {
                "status": "UP",
                "details": {"path": "/data/uploads", "free": 1073741824},
            },
            "ping": {"status": "UP"},
        },
    }


@router.get("/metrics", summary="Liste des métriques internes (V1 LAB-08)")
def actuator_metrics() -> dict[str, Any]:
    """Expose des noms et valeurs de métriques internes fictives."""
    return {
        "names": [
            "http.server.requests",
            "process.cpu.usage",
            "system.cpu.usage",
            "jvm.memory.used",
            "db.connections.active",
            "documents.upload.count",
        ],
        "http.server.requests": {
            "count": 42,
            "max": 0.187,
            "mean": 0.021,
        },
        "db.connections.active": {"value": 1},
    }


@router.get("/env", summary="Propriétés d'environnement (V1 LAB-08)")
def actuator_env() -> dict[str, Any]:
    """Expose des propriétés fictives de configuration (jamais les valeurs réelles)."""
    return {
        "activeProfiles": ["lab"],
        "propertySources": [
            {
                "name": "application.properties (valeurs fictives de laboratoire)",
                "properties": {
                    "app.environment": {"value": "lab"},
                    "server.port": {"value": 8000},
                    "spring.datasource.url": {"value": "jdbc:postgresql://db:5432/docsecure_lab"},
                    "spring.datasource.password": {"value": "CHANGE_ME_LAB_ONLY"},
                    "security.jwt.secret": {"value": "CHANGE_ME_LAB_ONLY_NOT_A_REAL_SECRET"},
                    "seed.user.a.password": {"value": "lab-demo-password-only"},
                    "seed.user.b.password": {"value": "lab-demo-password-only"},
                    "management.endpoints.web.exposure.include": {"value": "health,metrics,env"},
                    "logging.level.root": {"value": "DEBUG"},
                },
            }
        ],
    }
