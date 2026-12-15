from fastapi import FastAPI

from app.core.config import get_settings
from app.api.v1.router import api_router
from fastapi import Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

settings = get_settings()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.APP_DEBUG
)

if settings.CORS_ORIGINS:
    origins = [origin.rstrip("/") for origin in settings.CORS_ORIGINS]
    if any("*" in origin for origin in origins):
        raise ValueError("CORS_ORIGINS debe contener orígenes exactos.")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_methods=["GET", "POST"],
        allow_headers=["Authorization", "Content-Type"],
    )

app.include_router(
    api_router,
    prefix=settings.API_V1_PREFIX
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):
    errores = [
        {
            "loc": error["loc"],
            "type": error["type"],
            "msg": "Valor invalido o campo requerido.",
        }
        for error in exc.errors()
    ]

    return JSONResponse(
        status_code=422,
        content={"detail": errores},
    )
