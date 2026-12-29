"""Seed idempotent de comptes et documents fictifs pour le laboratoire."""

from __future__ import annotations

import base64
import os
import uuid
from dataclasses import dataclass
from pathlib import Path

from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.document import Document
from app.models.user import Role, User
from app.schemas.user import RegisterRequest
from app.services.storage import resolve_stored_path

SEED_NAMESPACE = uuid.UUID("5e1e4670-6b9d-4c0f-9f49-4f4f5a5b6c7d")
MIN_SEED_PASSWORD_LENGTH = 12


@dataclass(frozen=True)
class SeedAccount:
    label: str
    email: str
    username: str
    password: str
    role: Role


@dataclass(frozen=True)
class SeedDocument:
    account_label: str
    key: str
    title: str
    description: str
    filename: str
    content: bytes
    content_type: str


@dataclass
class SeedSummary:
    users_created: int = 0
    users_existing: int = 0
    documents_created: int = 0
    documents_existing: int = 0


def _accounts(settings: Settings) -> list[SeedAccount]:
    raw_accounts = [
        (
            "admin",
            settings.seed_admin_email,
            settings.seed_admin_username,
            settings.seed_admin_password,
            Role.ADMIN,
        ),
        (
            "user_a",
            settings.seed_user_a_email,
            settings.seed_user_a_username,
            settings.seed_user_a_password,
            Role.USER,
        ),
        (
            "user_b",
            settings.seed_user_b_email,
            settings.seed_user_b_username,
            settings.seed_user_b_password,
            Role.USER,
        ),
    ]
    accounts: list[SeedAccount] = []
    for label, email, username, password, role in raw_accounts:
        if (
            not password
            or password.startswith("CHANGE_ME")
            or len(password) < MIN_SEED_PASSWORD_LENGTH
        ):
            raise RuntimeError(
                f"Mot de passe de seed absent, trop court ou placeholder pour {label}."
            )
        try:
            RegisterRequest(email=email, username=username, password=password)
        except ValidationError:
            raise RuntimeError(f"Configuration de seed invalide pour {label}.") from None
        accounts.append(
            SeedAccount(
                label=label,
                email=str(email).strip().lower(),
                username=str(username).strip(),
                password=password,
                role=role,
            )
        )
    return accounts


def _documents() -> list[SeedDocument]:
    pdf_bytes = (
        b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\ntrailer\n<< /Root 1 0 R >>\n%%EOF\n"
    )
    # Images minimales fictives (1x1) pour couvrir les types autorisés PNG et JPEG.
    png_bytes = base64.b64decode(
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUB"
        "AScY42YAAAAASUVORK5CYII="
    )
    jpeg_bytes = base64.b64decode(
        "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAP//////////////////////////////////////////"
        "////////////////////////////////////////////2wBDAf//////////////////////////"
        "////////////////////////////////////////////////////////////wAARCAABAAEDASIAAhEB"
        "AxEB/8QAFQABAQAAAAAAAAAAAAAAAAAAAAf/xAAUEAEAAAAAAAAAAAAAAAAAAAAA/9oADAMBAAIQ"
        "AxAAAAEf/8QAFBABAAAAAAAAAAAAAAAAAAAAAP/aAAgBAQABBQJ//8QAFBEBAAAAAAAAAAAAAAAA"
        "AAAAAP/aAAgBAwEBPwF//8QAFBEBAAAAAAAAAAAAAAAAAAAAAP/aAAgBAgEBPwF//8QAFBAB"
        "AAAAAAAAAAAAAAAAAAAAAP/aAAgBAQAGPwJ//8QAFBABAAAAAAAAAAAAAAAAAAAAAP/aAAgBAQAB"
        "PyF//9oADAMBAAIAAwAAABD/xAAUEQEAAAAAAAAAAAAAAAAAAAAA/9oACAEDAQE/EH//xAAUEQEA"
        "AAAAAAAAAAAAAAAAAAAA/9oACAECAQE/EH//xAAUEAEAAAAAAAAAAAAAAAAAAAAA/9oACAEBAAE/"
        "EH//2Q=="
    )
    return [
        SeedDocument(
            account_label="user_a",
            key="contrat",
            title="Contrat de prestation — client fictif",
            description="Document fictif de démonstration appartenant à user.a@lab.test.",
            filename="contrat-fictif.txt",
            content=(
                "CONTRAT FICTIF DE LABORATOIRE\n"
                "Client : Société Exemple SAS\n"
                "Objet : prestation de démonstration DocSecure Lab\n"
            ).encode(),
            content_type="text/plain",
        ),
        SeedDocument(
            account_label="user_a",
            key="notes-reunion",
            title="Notes de réunion confidentielles",
            description="Compte rendu fictif de réunion interne.",
            filename="notes-reunion.txt",
            content=(
                "NOTES DE RÉUNION — DONNÉES FICTIVES\n"
                "Point 1 : validation du planning de démonstration.\n"
                "Point 2 : rappel des règles de sécurité du laboratoire.\n"
            ).encode(),
            content_type="text/plain",
        ),
        SeedDocument(
            account_label="user_b",
            key="rapport-financier",
            title="Rapport financier fictif",
            description="Synthèse budgétaire fictive propre à user.b@lab.test.",
            filename="rapport-financier.txt",
            content=(
                "RAPPORT FINANCIER FICTIF\n"
                "Budget de démonstration : 0 EUR\n"
                "Aucune donnée réelle n'est contenue dans ce document.\n"
            ).encode(),
            content_type="text/plain",
        ),
        SeedDocument(
            account_label="user_b",
            key="plan-pdf",
            title="Plan archivé — synthèse PDF",
            description="Exemple de document PDF minimal fictif.",
            filename="plan-fictif.pdf",
            content=pdf_bytes,
            content_type="application/pdf",
        ),
        SeedDocument(
            account_label="user_a",
            key="logo-png",
            title="Logo fictif — image PNG",
            description="Image PNG fictive de démonstration (1x1) pour les tests de laboratoire.",
            filename="logo-fictif.png",
            content=png_bytes,
            content_type="image/png",
        ),
        SeedDocument(
            account_label="user_b",
            key="photo-jpeg",
            title="Photo fictive — image JPEG",
            description="Image JPEG fictive de démonstration (1x1) pour les tests de laboratoire.",
            filename="photo-fictive.jpg",
            content=jpeg_bytes,
            content_type="image/jpeg",
        ),
        SeedDocument(
            account_label="admin",
            key="procedure-admin",
            title="Procédure interne de laboratoire",
            description="Document fictif de référence pour le compte administrateur.",
            filename="procedure-laboratoire.txt",
            content=(
                "PROCÉDURE INTERNE — LABORATOIRE FICTIF\n"
                "Les comptes et documents sont réservés aux tests locaux autorisés.\n"
            ).encode(),
            content_type="text/plain",
        ),
    ]


def _ensure_account(db: Session, account: SeedAccount, summary: SeedSummary) -> User:
    existing = db.scalar(select(User).where(User.email == account.email))
    if existing is not None:
        changed = False
        if existing.role != account.role:
            existing.role = account.role
            changed = True
        if not existing.is_active:
            existing.is_active = True
            changed = True
        if changed:
            db.commit()
            db.refresh(existing)
        summary.users_existing += 1
        return existing

    username_owner = db.scalar(select(User).where(User.username == account.username))
    if username_owner is not None:
        raise RuntimeError(
            f"Nom d'utilisateur de seed déjà utilisé par un autre compte ({account.label})."
        )

    user = User(
        email=account.email,
        username=account.username,
        hashed_password=hash_password(account.password),
        role=account.role,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    summary.users_created += 1
    return user


def _write_seed_file(internal_name: str, content: bytes, settings: Settings) -> None:
    path = resolve_stored_path(internal_name, settings)
    if path.exists():
        return
    base = Path(settings.upload_dir).resolve()
    base.mkdir(parents=True, exist_ok=True)
    temp_path = base / f".{uuid.uuid4().hex}.tmp"
    try:
        with temp_path.open("xb") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_path, path)
    except Exception:
        temp_path.unlink(missing_ok=True)
        raise


def _ensure_document(
    db: Session,
    owner: User,
    document: SeedDocument,
    settings: Settings,
    summary: SeedSummary,
) -> None:
    internal_name = f"{uuid.uuid5(SEED_NAMESPACE, f'{owner.email}:{document.key}')}.txt"
    suffix = Path(document.filename).suffix.lower()
    if suffix in {".pdf", ".png", ".jpg", ".jpeg"}:
        internal_name = f"{uuid.uuid5(SEED_NAMESPACE, f'{owner.email}:{document.key}')}{suffix}"

    existing = db.scalar(select(Document).where(Document.file_path == internal_name))
    if existing is not None:
        _write_seed_file(internal_name, document.content, settings)
        summary.documents_existing += 1
        return

    _write_seed_file(internal_name, document.content, settings)
    record = Document(
        title=document.title,
        description=document.description,
        filename=document.filename,
        content_type=document.content_type,
        file_size=len(document.content),
        file_path=internal_name,
        owner_id=owner.id,
    )
    db.add(record)
    db.commit()
    summary.documents_created += 1


def seed_database(db: Session, settings: Settings) -> SeedSummary:
    """Crée ou complète les données fictives sans doublon ni écrasement de mot de passe."""
    summary = SeedSummary()
    accounts = _accounts(settings)
    users_by_label: dict[str, User] = {}
    for account in accounts:
        users_by_label[account.label] = _ensure_account(db, account, summary)

    for document in _documents():
        owner = users_by_label[document.account_label]
        _ensure_document(db, owner, document, settings, summary)
    return summary


def main() -> None:
    """Point d'entrée CLI : python -m app.db.seed."""
    settings = get_settings()
    db = SessionLocal()
    try:
        summary = seed_database(db, settings)
    finally:
        db.close()
    print(
        "Seed terminé : "
        f"utilisateurs créés={summary.users_created}, "
        f"utilisateurs existants={summary.users_existing}, "
        f"documents créés={summary.documents_created}, "
        f"documents existants={summary.documents_existing}."
    )


if __name__ == "__main__":
    main()
