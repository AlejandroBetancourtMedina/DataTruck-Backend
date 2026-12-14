from uuid import UUID

from sqlalchemy import (
    String,
    Boolean,
    ForeignKey,
    Uuid,
    true
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship
)

from app.db.base import Base
from app.db.mixins import FechasMixin
from app.models.rol import Rol


class Usuario(FechasMixin, Base):

    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    rol_id: Mapped[int] = mapped_column(
        ForeignKey("roles.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    cognito_sub: Mapped[UUID] = mapped_column(
        Uuid,
        unique=True,
        nullable=False
    )

    nombre_usuario: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False
    )

    nombres: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    apellidos: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    rut: Mapped[str | None] = mapped_column(
        String(12),
        unique=True,
        nullable=True
    )

    correo: Mapped[str | None] = mapped_column(
        String(254),
        nullable=True
    )

    telefono: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True
    )

    activo: Mapped[bool] = mapped_column(
        Boolean,
        server_default=true(),
        nullable=False
    )

    rol: Mapped[Rol] = relationship()