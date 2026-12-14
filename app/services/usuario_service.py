
import logging

from botocore.exceptions import BotoCoreError, ClientError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.core.exceptions import (
    UsuarioDuplicadoError,
    RolNoDisponibleError,
    RegistroUsuarioError,
)
from app.db.session import SessionLocal
from app.models import Usuario, Rol
from app.schemas.usuario import UsuarioCrear, UsuarioRespuesta
from app.services.cognito_service import CognitoService


logger = logging.getLogger(__name__)


class UsuarioService:

    def __init__(self):
        self.cognito_service = CognitoService()

    def crear_usuario(
        self,
        datos: UsuarioCrear,
    ) -> UsuarioRespuesta:

        cognito_sub = None
        commit_iniciado = False

        with SessionLocal() as db:

            try:
                # 1. Validar nombre de usuario
                usuario_existente = db.scalar(
                    select(Usuario).where(
                        Usuario.nombre_usuario == datos.nombre_usuario
                    )
                )

                if usuario_existente is not None:
                    raise UsuarioDuplicadoError(
                        "El nombre de usuario ya existe."
                    )

                # 2. Validar RUT
                if datos.rut:
                    rut_existente = db.scalar(
                        select(Usuario).where(
                            Usuario.rut == datos.rut
                        )
                    )

                    if rut_existente is not None:
                        raise UsuarioDuplicadoError(
                            "El RUT ya se encuentra registrado."
                        )

                # 3. Obtener rol CONDUCTOR
                rol = db.scalar(
                    select(Rol).where(
                        Rol.codigo == "CONDUCTOR",
                        Rol.activo.is_(True),
                    )
                )

                if rol is None:
                    raise RolNoDisponibleError(
                        "El rol CONDUCTOR no esta disponible."
                    )

                # 4. Crear credenciales en Cognito
                cognito_sub = self.cognito_service.crear_usuario(
                    nombre_usuario=datos.nombre_usuario,
                    contrasena_temporal=(
                        datos.contrasena_temporal.get_secret_value()
                    ),
                )

                # 5. Crear usuario en PostgreSQL
                usuario = Usuario(
                    rol_id=rol.id,
                    cognito_sub=cognito_sub,
                    nombre_usuario=datos.nombre_usuario,
                    nombres=datos.nombres,
                    apellidos=datos.apellidos,
                    rut=datos.rut or None,
                    telefono=datos.telefono or None,
                    activo=True,
                )

                db.add(usuario)
                db.flush()

                respuesta = UsuarioRespuesta(
                    id=usuario.id,
                    cognito_sub=usuario.cognito_sub,
                    nombre_usuario=usuario.nombre_usuario,
                    nombres=usuario.nombres,
                    apellidos=usuario.apellidos,
                    rut=usuario.rut,
                    telefono=usuario.telefono,
                    rol=rol.codigo,
                    activo=usuario.activo,
                )

                # 6. Confirmar transaccion
                commit_iniciado = True
                db.commit()

                return respuesta

            except (
                UsuarioDuplicadoError,
                RolNoDisponibleError,
            ):
                db.rollback()
                raise

            except ClientError as error:
                db.rollback()

                codigo = error.response.get(
                    "Error", {}
                ).get("Code")

                if codigo == "UsernameExistsException":
                    raise UsuarioDuplicadoError(
                        "El nombre de usuario ya existe en Cognito."
                    ) from None

                logger.error(
                    "Error de Cognito: %s",
                    codigo,
                )

                raise RegistroUsuarioError(
                    "No fue posible crear las credenciales."
                ) from None

            except (
                SQLAlchemyError,
                BotoCoreError,
                RuntimeError,
                ValueError,
            ) as error:

                db.rollback()

                if cognito_sub is not None:

                    if not commit_iniciado:
                        self._compensar_cognito(
                            datos.nombre_usuario,
                            cognito_sub,
                        )
                    else:
                        logger.error(
                            "Commit incierto. Revisar usuario Cognito: %s",
                            cognito_sub,
                        )

                logger.error(
                    "Error registrando usuario: %s",
                    type(error).__name__,
                )

                if (
                    isinstance(error, IntegrityError)
                    and not commit_iniciado
                ):
                    raise UsuarioDuplicadoError(
                        "Conflicto con un registro existente."
                    ) from None

                raise RegistroUsuarioError(
                    "No fue posible completar el registro."
                ) from None

    def _compensar_cognito(
        self,
        nombre_usuario,
        cognito_sub,
    ) -> None:

        try:
            self.cognito_service.eliminar_usuario(
                nombre_usuario=nombre_usuario,
                cognito_sub=cognito_sub,
            )

        except Exception as error:
            logger.error(
                "Compensacion pendiente. Cognito sub: %s. Error: %s",
                cognito_sub,
                type(error).__name__,
            )
