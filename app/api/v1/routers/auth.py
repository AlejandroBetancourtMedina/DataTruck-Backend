
from fastapi import APIRouter, Depends

from app.core.authorization import (
    obtener_usuario_actual,
    requerir_roles
)

from app.models import Usuario


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.get("/me")
def me(
    usuario: Usuario = Depends(obtener_usuario_actual)
):

    return {
        "authenticated": True,
        "user": {
            "id": str(usuario.cognito_sub),
            "username": usuario.nombre_usuario,
            "usuario_id": usuario.id,
            "nombres": usuario.nombres,
            "apellidos": usuario.apellidos,
            "rol": usuario.rol.codigo,
            "activo": usuario.activo
        }
    }


@router.get("/admin/check")
def verificar_administrador(
    usuario: Usuario = Depends(
        requerir_roles("SUPERADMINISTRADOR")
    )
):

    return {
        "authorized": True,
        "message": "Acceso administrativo autorizado."
    }
