from functools import lru_cache
from pydantic import Field, SecretStr

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    # Aplicacion
    APP_NAME: str
    APP_VERSION: str
    APP_ENV: str
    APP_DEBUG: bool
    API_V1_PREFIX: str

    #USUARIO IAM AWS - CREDENCIALES DEL BACKEND
    AWS_ACCESS_KEY_ID: str
    AWS_SECRET_ACCESS_KEY: SecretStr

    # Orígenes exactos del frontend web, como arreglo JSON en el entorno.
    CORS_ORIGINS: list[str] = Field(default_factory=list)

    # AWS Cognito
    AWS_REGION: str
    COGNITO_USER_POOL_ID: str
    COGNITO_CLIENT_ID: str

    # PostgreSQL
    POSTGRES_DB: str | None = None
    POSTGRES_USER: str | None = None
    POSTGRES_PASSWORD: str | None = None
    DATABASE_URL: str

    # Seeder del superadministrador
    ADMIN_COGNITO_SUB: str | None = None
    ADMIN_NOMBRE_USUARIO: str | None = None
    ADMIN_NOMBRES: str | None = None
    ADMIN_APELLIDOS: str | None = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )

    @property
    def cognito_issuer(self) -> str:
        return (
            f"https://cognito-idp.{self.AWS_REGION}"
            f".amazonaws.com/{self.COGNITO_USER_POOL_ID}"
        )

    @property
    def cognito_jwks_url(self) -> str:
        return f"{self.cognito_issuer}/.well-known/jwks.json"


@lru_cache
def get_settings() -> Settings:
    return Settings()