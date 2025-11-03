from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.v1.api import api_router
from app.core.config import settings
from app.core.exceptions import (
    ValidationError,
    custom_validation_exception_handler,
    validation_exception_handler,
)
from app.domain.errors import DomainError

app = FastAPI(
    title=settings.app_name,
    swagger_ui_init_oauth=None,
    swagger_ui_parameters={"persistAuthorization": True},
)


@app.exception_handler(RequestValidationError)
async def request_validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    return await validation_exception_handler(request, exc)


@app.exception_handler(ValidationError)
async def custom_validation_exception_handler_decorated(request: Request, exc: ValidationError) -> JSONResponse:
    return await custom_validation_exception_handler(request, exc)


@app.exception_handler(DomainError)
async def domain_error_handler(request: Request, exc: DomainError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"type": "domain_error", "code": exc.code, "message": exc.message})


app.include_router(api_router, prefix="/api/v1")


@app.get("/")
def read_root():
    return {"Hello": "World"}

