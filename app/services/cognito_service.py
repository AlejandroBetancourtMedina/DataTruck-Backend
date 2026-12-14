
from uuid import UUID

from app.core.config import get_settings
from app.core.cognito import get_cognito_client


class CognitoService:

    def __init__(self):
        self.settings = get_settings()
        self.client = get_cognito_client()

    def crear_usuario(
        self,
        nombre_usuario: str,
        contrasena_temporal: str,
    ) -> UUID:

        respuesta = self.client.admin_create_user(
            UserPoolId=self.settings.COGNITO_USER_POOL_ID,
            Username=nombre_usuario,
            TemporaryPassword=contrasena_temporal,
            MessageAction="SUPPRESS",
        )

        atributos = respuesta["User"]["Attributes"]

        cognito_sub = next(
            (
                atributo["Value"]
                for atributo in atributos
                if atributo["Name"] == "sub"
            ),
            None,
        )

        if cognito_sub is None:
            raise RuntimeError(
                "Cognito no retorno el identificador del usuario."
            )

        return UUID(cognito_sub)

    def obtener_usuario(
        self,
        nombre_usuario: str,
    ) -> dict:

        return self.client.admin_get_user(
            UserPoolId=self.settings.COGNITO_USER_POOL_ID,
            Username=nombre_usuario,
        )

    def eliminar_usuario(
        self,
        nombre_usuario: str,
        cognito_sub: UUID,
    ) -> None:

        usuario = self.obtener_usuario(nombre_usuario)

        sub_actual = next(
            (
                atributo["Value"]
                for atributo in usuario["UserAttributes"]
                if atributo["Name"] == "sub"
            ),
            None,
        )

        if sub_actual != str(cognito_sub):
            raise RuntimeError(
                "La identidad del usuario no coincide."
            )

        self.client.admin_delete_user(
            UserPoolId=self.settings.COGNITO_USER_POOL_ID,
            Username=str(cognito_sub),
        )
