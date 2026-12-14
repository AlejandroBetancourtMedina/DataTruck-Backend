
from uuid import UUID

from pydantic import (
    BaseModel,
    Field,
    SecretStr,
    ConfigDict,
)


class UsuarioCrear(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    nombre_usuario: str = Field(
        min_length=3,
        max_length=100,
        pattern=r"^[a-z0-9._-]+$",
    )

    nombres: str = Field(
        min_length=2,
        max_length=100,
    )

    apellidos: str = Field(
        min_length=2,
        max_length=100,
    )

    rut: str | None = Field(
        default=None,
        max_length=12,
    )

    telefono: str | None = Field(
        default=None,
        max_length=20,
    )

    contrasena_temporal: SecretStr = Field(
        min_length=8,
        max_length=99,
    )


class UsuarioRespuesta(BaseModel):

    id: int
    cognito_sub: UUID
    nombre_usuario: str
    nombres: str
    apellidos: str
    rut: str | None
    telefono: str | None
    rol: str
    activo: bool
