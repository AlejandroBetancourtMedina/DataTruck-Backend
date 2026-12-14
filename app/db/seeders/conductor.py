
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from app.db.session import SessionLocal
from app.models import Rol


def ejecutar() -> None:

    try:

        with SessionLocal.begin() as db:

            # Buscar rol conductor
            rol = db.scalar(
                select(Rol).where(
                    Rol.codigo == "CONDUCTOR"
                )
            )

            if rol is not None:

                if not rol.activo:
                    raise ValueError(
                        "El rol CONDUCTOR esta desactivado."
                    )

                mensaje = "El rol CONDUCTOR ya existe."

            else:

                rol = Rol(
                    codigo="CONDUCTOR",
                    nombre="Conductor",
                    activo=True
                )

                db.add(rol)

                mensaje = "Rol CONDUCTOR creado correctamente."

        print(mensaje)

    except SQLAlchemyError:
        raise RuntimeError(
            "Error de base de datos al crear el rol CONDUCTOR."
        ) from None


if __name__ == "__main__":

    try:
        ejecutar()

    except (ValueError, RuntimeError) as error:
        print(f"ERROR: {error}")
        raise SystemExit(1) from None
