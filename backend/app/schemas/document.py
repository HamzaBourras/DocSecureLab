"""Schémas Pydantic et validation des documents."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator


class DocumentRead(BaseModel):
    """Métadonnées publiques d'un document."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    filename: str
    content_type: str
    file_size: int
    owner_id: int
    created_at: datetime
    updated_at: datetime


class DocumentCreateData(BaseModel):
    """Champs texte validés à la création d'un document."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=2000)


class DocumentUpdateData(BaseModel):
    """Champs texte optionnels validés lors d'une mise à jour."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2000)

    @model_validator(mode="after")
    def at_least_one_field(self) -> DocumentUpdateData:
        if self.title is None and self.description is None:
            raise ValueError("Au moins un champ texte doit être fourni.")
        return self
