from fastapi import FastAPI

from app.core.config import get_settings
from app.api.v1.router import api_router
from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

settings = get_settings()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.APP_DEBUG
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
