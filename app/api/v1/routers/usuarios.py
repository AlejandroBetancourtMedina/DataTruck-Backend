
from fastapi import APIRouter, Depends, HTTPException, status

from app.core.authorization import requerir_roles
from app.core.exceptions import (
    UsuarioDuplicadoError,
    RolNoDisponibleError,
    RegistroUsuarioError,
)
from app.models import Usuario
from app.schemas.usuario import UsuarioCrear, UsuarioRespuesta
from app.services.usuario_service import UsuarioService


router = APIRouter(
    prefix="/usuarios",
    tags=["Usuarios"],
)


@router.post(
    "",
    response_model=UsuarioRespuesta,
    status_code=status.HTTP_201_CREATED,
)
def crear_usuario(
    datos: UsuarioCrear,
    administrador: Usuario = Depends(
        requerir_roles("SUPERADMINISTRADOR")
    ),
) -> UsuarioRespuesta:

    try:
        servicio = UsuarioService()

        return servicio.crear_usuario(datos)

    except UsuarioDuplicadoError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from None

    except RolNoDisponibleError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="El registro de conductores no esta disponible.",
        ) from None

    except RegistroUsuarioError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="No fue posible completar el registro.",
        ) from None