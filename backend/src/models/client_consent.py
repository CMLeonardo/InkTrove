import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import ENUM, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.db.base import Base

if TYPE_CHECKING:
    from src.models.client import Client

CONSENT_STATUS_VALUES = ("pendente", "aceito", "recusado", "revogado")

client_consent_status = ENUM(*CONSENT_STATUS_VALUES, name="client_consent_status")


class ClientConsent(Base):
    """Estado ATUAL do consentimento do cliente (FR-012). Relacao 1:1 com
    clients (client_id UNIQUE) - um unico registro por cliente, via upsert,
    sem historico de versoes anteriores nesta fase (spec.md secao Regras de
    Negocio, item 2). Tabela propria (em vez de colunas em clients) para
    permitir, em fases futuras, associacao a uma entidade de
    atendimento/tatuagem e/ou historico de consentimentos sem redesenhar
    clients (FR-020; research.md item 1). Ver data-model.md secao
    client_consents.
    """

    __tablename__ = "client_consents"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid()
    )
    client_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("clients.id", ondelete="RESTRICT"),
        unique=True,
        nullable=False,
    )
    status: Mapped[str] = mapped_column(
        client_consent_status, nullable=False, default="pendente", server_default="pendente"
    )
    consented_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    term_version: Mapped[str | None] = mapped_column(String, nullable=True)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    client: Mapped["Client"] = relationship(back_populates="consent")
