"""Username unique, métadonnées de fichiers et description des documents.

Revision ID: 0002_document_files_and_username
Revises: 0001_initial
Create Date: 2026-12-28
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002_document_files_and_username"
down_revision: str | None = "0001_initial"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Migre sans perte les données existantes vers le schéma de la phase 2."""
    op.add_column("users", sa.Column("username", sa.String(length=50), nullable=True))
    op.execute(
        """
        UPDATE users
        SET username = LEFT(
            COALESCE(
                NULLIF(
                    REGEXP_REPLACE(
                        LOWER(SPLIT_PART(email, '@', 1)),
                        '[^a-z0-9_.-]',
                        '',
                        'g'
                    ),
                    ''
                ),
                'user'
            ),
            GREATEST(1, 50 - LENGTH(id::text) - 1)
        ) || '_' || id::text
        """
    )
    op.alter_column("users", "username", existing_type=sa.String(length=50), nullable=False)
    op.create_index(op.f("ix_users_username"), "users", ["username"], unique=True)
    op.drop_column("users", "full_name")

    op.add_column("documents", sa.Column("description", sa.Text(), nullable=True))
    op.add_column("documents", sa.Column("filename", sa.String(length=255), nullable=True))
    op.add_column("documents", sa.Column("content_type", sa.String(length=100), nullable=True))
    op.add_column("documents", sa.Column("file_size", sa.Integer(), nullable=True))
    op.add_column("documents", sa.Column("file_path", sa.String(length=255), nullable=True))
    op.execute(
        """
        UPDATE documents
        SET
            description = COALESCE(content, ''),
            filename = COALESCE(
                NULLIF(LEFT(REPLACE(title, '/', '_'), 200), ''),
                'document'
            ) || '.txt',
            content_type = 'text/plain',
            file_size = OCTET_LENGTH(COALESCE(content, '')),
            file_path = 'legacy-' || id::text || '.txt'
        """
    )
    op.alter_column(
        "documents",
        "description",
        existing_type=sa.Text(),
        nullable=False,
        server_default=sa.text("''"),
    )
    op.alter_column("documents", "filename", existing_type=sa.String(length=255), nullable=False)
    op.alter_column(
        "documents", "content_type", existing_type=sa.String(length=100), nullable=False
    )
    op.alter_column("documents", "file_size", existing_type=sa.Integer(), nullable=False)
    op.alter_column("documents", "file_path", existing_type=sa.String(length=255), nullable=False)
    op.create_check_constraint(
        "ck_documents_file_size_non_negative",
        "documents",
        "file_size >= 0",
    )
    op.create_index(op.f("ix_documents_file_path"), "documents", ["file_path"], unique=True)
    op.create_index(
        "ix_documents_owner_id_created_at",
        "documents",
        ["owner_id", "created_at"],
        unique=False,
    )
    op.drop_column("documents", "content")


def downgrade() -> None:
    """Revient au schéma initial en conservant les données disponibles."""
    op.add_column("documents", sa.Column("content", sa.Text(), nullable=True))
    op.execute("UPDATE documents SET content = COALESCE(description, '')")
    op.alter_column("documents", "content", existing_type=sa.Text(), nullable=False)
    op.drop_index("ix_documents_owner_id_created_at", table_name="documents")
    op.drop_index(op.f("ix_documents_file_path"), table_name="documents")
    op.drop_constraint("ck_documents_file_size_non_negative", "documents", type_="check")
    op.drop_column("documents", "file_path")
    op.drop_column("documents", "file_size")
    op.drop_column("documents", "content_type")
    op.drop_column("documents", "filename")
    op.drop_column("documents", "description")

    op.add_column("users", sa.Column("full_name", sa.String(length=120), nullable=True))
    op.execute("UPDATE users SET full_name = COALESCE(username, SPLIT_PART(email, '@', 1))")
    op.alter_column("users", "full_name", existing_type=sa.String(length=120), nullable=False)
    op.drop_index(op.f("ix_users_username"), table_name="users")
    op.drop_column("users", "username")
