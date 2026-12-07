"""create clients, client_anamnesis and client_consents tables

Revision ID: 0002
Revises: 0001
Create Date: 2026-09-25

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

client_consent_status = postgresql.ENUM(
    "pendente",
    "aceito",
    "recusado",
    "revogado",
    name="client_consent_status",
    create_type=False,
)


def upgrade() -> None:
    client_consent_status.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "clients",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("full_name", sa.String(), nullable=False),
        sa.Column("social_name", sa.String(), nullable=True),
        sa.Column("birth_date", sa.Date(), nullable=True),
        sa.Column("phone", sa.String(), nullable=True),
        sa.Column("whatsapp", sa.String(), nullable=True),
        sa.Column("email", sa.String(), nullable=True),
        sa.Column("address", sa.String(), nullable=True),
        sa.Column("city", sa.String(), nullable=True),
        sa.Column("state", sa.String(length=2), nullable=True),
        sa.Column("general_notes", sa.Text(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
    )
    # Nenhuma constraint UNIQUE sobre full_name/phone/whatsapp/email (FR-024) -
    # apenas indices para acelerar filtro por is_active e a busca via ILIKE
    # (research.md item 5), e a verificacao de duplicidade exata (FR-023).
    op.create_index("ix_clients_is_active", "clients", ["is_active"])
    op.create_index("ix_clients_full_name", "clients", ["full_name"])
    op.create_index("ix_clients_phone", "clients", ["phone"])
    op.create_index("ix_clients_whatsapp", "clients", ["whatsapp"])
    op.create_index("ix_clients_email", "clients", ["email"])

    op.create_table(
        "client_anamnesis",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("client_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("allergies", sa.Text(), nullable=True),
        sa.Column("skin_notes", sa.Text(), nullable=True),
        sa.Column("healing_notes", sa.Text(), nullable=True),
        sa.Column("medications", sa.Text(), nullable=True),
        sa.Column("other_notes", sa.Text(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.ForeignKeyConstraint(["client_id"], ["clients.id"], ondelete="RESTRICT"),
    )
    op.create_index(
        "ux_client_anamnesis_client_id", "client_anamnesis", ["client_id"], unique=True
    )

    op.create_table(
        "client_consents",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("client_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "status",
            client_consent_status,
            nullable=False,
            server_default=sa.text("'pendente'::client_consent_status"),
        ),
        sa.Column("consented_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("term_version", sa.String(), nullable=True),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.ForeignKeyConstraint(["client_id"], ["clients.id"], ondelete="RESTRICT"),
    )
    op.create_index(
        "ux_client_consents_client_id", "client_consents", ["client_id"], unique=True
    )


def downgrade() -> None:
    op.drop_index("ux_client_consents_client_id", table_name="client_consents")
    op.drop_table("client_consents")

    op.drop_index("ux_client_anamnesis_client_id", table_name="client_anamnesis")
    op.drop_table("client_anamnesis")

    op.drop_index("ix_clients_email", table_name="clients")
    op.drop_index("ix_clients_whatsapp", table_name="clients")
    op.drop_index("ix_clients_phone", table_name="clients")
    op.drop_index("ix_clients_full_name", table_name="clients")
    op.drop_index("ix_clients_is_active", table_name="clients")
    op.drop_table("clients")

    client_consent_status.drop(op.get_bind(), checkfirst=True)
