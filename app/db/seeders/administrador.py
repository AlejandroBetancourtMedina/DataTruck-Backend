
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import get_settings
from app.db.session import SessionLocal
from app.models import Rol, Usuario


def ejecutar() -> None:

    settings = get_settings()

    # Validar variables de entorno
    if not all([
        settings.ADMIN_COGNITO_SUB,
        settings.ADMIN_NOMBRE_USUARIO,
        settings.ADMIN_NOMBRES,
        settings.ADMIN_APELLIDOS,
    ]):
        raise ValueError(
            "Faltan variables de entorno del administrador."
        )

    # Validar identificador Cognito
    try:
        cognito_sub = UUID(settings.ADMIN_COGNITO_SUB)

    except ValueError:
        raise ValueError(
            "ADMIN_COGNITO_SUB no es un UUID valido."
        ) from None

    nombre_usuario = settings.ADMIN_NOMBRE_USUARIO

    try:

        # Iniciar transaccion
        with SessionLocal.begin() as db:

            # Buscar rol
            rol = db.scalar(
                select(Rol).where(
                    Rol.codigo == "SUPERADMINISTRADOR"
                )
            )

            # Crear rol si no existe
            if rol is None:

                rol = Rol(
                    codigo="SUPERADMINISTRADOR",
                    nombre="Superadministrador",
                    activo=True
                )

                db.add(rol)
                db.flush()

            elif not rol.activo:
                raise ValueError(
                    "El rol SUPERADMINISTRADOR esta desactivado."
                )

            # Buscar usuario mediante Cognito
            usuario = db.scalar(
                select(Usuario).where(
                    Usuario.cognito_sub == cognito_sub
                )
            )

            # Comprobar conflictos de nombre de usuario
            usuario_por_nombre = db.scalar(
                select(Usuario).where(
                    Usuario.nombre_usuario == nombre_usuario
                )
            )

            if (
                usuario_por_nombre is not None
                and usuario_por_nombre.cognito_sub != cognito_sub
            ):
                raise ValueError(
                    "El nombre de usuario pertenece a otra identidad."
                )

            # Verificar si el administrador ya existe
            if usuario is not None:

                if (
                    usuario.rol_id != rol.id
                    or usuario.nombre_usuario != nombre_usuario
                    or not usuario.activo
                ):
                    raise ValueError(
                        "El usuario existente presenta conflictos "
                        "de identidad, permisos o estado."
                    )

                mensaje = "El administrador ya existe."

            else:

                # Crear administrador
                usuario = Usuario(
                    rol_id=rol.id,
                    cognito_sub=cognito_sub,
                    nombre_usuario=nombre_usuario,
                    nombres=settings.ADMIN_NOMBRES,
                    apellidos=settings.ADMIN_APELLIDOS,
                    activo=True
                )

                db.add(usuario)

                mensaje = "Administrador creado correctamente."

        print(mensaje)

    except SQLAlchemyError:
        raise RuntimeError(
            "Error de base de datos al ejecutar el seeder."
        ) from None


if __name__ == "__main__":

    try:
        ejecutar()

    except (ValueError, RuntimeError) as error:
        print(f"ERROR: {error}")
        raise SystemExit(1) from None
