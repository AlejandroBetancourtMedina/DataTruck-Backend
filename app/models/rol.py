from sqlalchemy import String, Boolean, true
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.db.mixins import FechasMixin


class Rol(FechasMixin, Base):

    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    codigo: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )

    nombre: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    activo: Mapped[bool] = mapped_column(
        Boolean,
        server_default=true(),
        nullable=False
    )