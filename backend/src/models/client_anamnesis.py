import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.db.base import Base

if TYPE_CHECKING:
    from src.models.client import Client


class ClientAnamnesis(Base):
    """Informacoes de saude relatadas pelo cliente/observadas pela tatuadora
    (FR-011). Relacao 1:1 com clients (client_id UNIQUE) - um unico registro
    atual por cliente, criado/atualizado via upsert (FR-014). Armazenado
    exatamente como informado - o sistema NAO interpreta, diagnostica ou
    classifica o conteudo (spec.md secao Regras de Negocio, item 6). Ver
    data-model.md secao client_anamnesis.
    """

    __tablename__ = "client_anamnesis"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid()
    )
    client_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("clients.id", ondelete="RESTRICT"),
        unique=True,
        nullable=False,
    )
    allergies: Mapped[str | None] = mapped_column(Text, nullable=True)
    skin_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    healing_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    medications: Mapped[str | None] = mapped_column(Text, nullable=True)
    other_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    client: Mapped["Client"] = relationship(back_populates="anamnesis")
