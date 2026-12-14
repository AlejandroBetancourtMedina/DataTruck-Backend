
from uuid import UUID

from fastapi import Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.core.security import get_current_user
from app.db.session import get_db
from app.models import Usuario


def obtener_usuario_actual(
    token: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Usuario:

    # Validar identificador de Cognito
    try:
        cognito_sub = UUID(token["sub"])

    except (ValueError, KeyError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Identidad invalida.",
            headers={"WWW-Authenticate": "Bearer"}
        ) from None

    # Buscar usuario y cargar su rol
    usuario = db.scalar(
        select(Usuario)
        .options(joinedload(Usuario.rol))
        .where(Usuario.cognito_sub == cognito_sub)
    )

    # Validar acceso a la aplicacion
    if (
        usuario is None
        or not usuario.activo
        or not usuario.rol.activo
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acceso no autorizado."
        )

    return usuario


def requerir_roles(*roles_permitidos: str):

    def verificar_rol(
        usuario: Usuario = Depends(obtener_usuario_actual)
    ) -> Usuario:

        if usuario.rol.codigo not in roles_permitidos:

            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permisos insuficientes."
            )

        return usuario

    return verificar_rol
