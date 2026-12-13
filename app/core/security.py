import jwt

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from jwt import PyJWKClient
from jwt.exceptions import InvalidTokenError, PyJWKClientError

from app.core.config import get_settings


settings = get_settings()

bearer_scheme = HTTPBearer(auto_error=False)

jwks_client = PyJWKClient(
    settings.cognito_jwks_url,
    cache_jwk_set=True,
    lifespan=300,
    timeout=5
)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)
) -> dict:

    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token inválido o expirado",
        headers={"WWW-Authenticate": "Bearer"}
    )

    if credentials is None:
        raise unauthorized

    token = credentials.credentials

    try:
        signing_key = jwks_client.get_signing_key_from_jwt(token)

        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            issuer=settings.cognito_issuer,
            options={
                "verify_aud": False,
                "require": [
                    "exp",
                    "iat",
                    "iss",
                    "sub",
                    "token_use",
                    "client_id"
                ]
            }
        )

        if payload.get("token_use") != "access":
            raise unauthorized

        if payload.get("client_id") != settings.COGNITO_CLIENT_ID:
            raise unauthorized

        return payload

    except (InvalidTokenError, PyJWKClientError):
        raise unauthorized