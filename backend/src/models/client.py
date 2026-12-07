import uuid
from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Date, DateTime, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.db.base import Base

if TYPE_CHECKING:
    from src.models.client_anamnesis import ClientAnamnesis
    from src.models.client_consent import ClientConsent


class Client(Base):
    """Cliente (pessoa atendida ou a ser atendida). Cadastrado pelo unico
    usuario autenticado do sistema (FR-001, FR-015). Ver data-model.md secao
    clients. Nenhuma constraint UNIQUE sobre full_name/phone/whatsapp/email
    (FR-024) - possiveis duplicidades sao apenas alertadas (FR-023).
    """

    __tablename__ = "clients"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid()
    )
    full_name: Mapped[str] = mapped_column(String, nullable=False, index=True)
    social_name: Mapped[str | None] = mapped_column(String, nullable=True)
    birth_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    phone: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    whatsapp: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    email: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    address: Mapped[str | None] = mapped_column(String, nullable=True)
    city: Mapped[str | None] = mapped_column(String, nullable=True)
    state: Mapped[str | None] = mapped_column(String(2), nullable=True)
    general_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="true", index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    # Sem cascade de exclusao no ORM: a feature nunca apaga clientes (apenas
    # is_active) e a FK usa ON DELETE RESTRICT no banco (ver models de
    # ClientAnamnesis/ClientConsent) - dados de saude/consentimento nunca sao
    # removidos silenciosamente junto com o cliente.
    # lazy="selectin": carrega anamnesis/consent automaticamente em toda
    # consulta (via query separada), evitando lazy-load sob demanda - que
    # falharia em contexto assincrono se acessado fora de uma sessao ativa
    # (ex.: apos db.refresh() ou na serializacao da resposta).
    anamnesis: Mapped["ClientAnamnesis | None"] = relationship(
        back_populates="client", uselist=False, lazy="selectin"
    )
    consent: Mapped["ClientConsent | None"] = relationship(
        back_populates="client", uselist=False, lazy="selectin"
    )
