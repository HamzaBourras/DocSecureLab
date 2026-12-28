"""Routeur agrégateur des endpoints métier sous /api."""

from fastapi import APIRouter

from app.core.config import get_settings

settings = get_settings()

api_router = APIRouter(prefix=settings.api_prefix)

# Les routeurs auth, documents et admin seront ajoutés lors de la phase 2.
