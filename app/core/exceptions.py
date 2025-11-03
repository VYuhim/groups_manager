
from fastapi import HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.schemas.error import ValidationErrorResponse


class ValidationError(HTTPException):
    def __init__(self, errors: dict[str, str]):
        response = ValidationErrorResponse(
            type="validation_error",
            payload=errors
        )
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=response.model_dump()
        )


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    errors_dict = {}

    for error in exc.errors():
        loc = error.get("loc", [])

        field_name = None
        for part in reversed(loc):
            part_str = str(part)
            if part_str not in ("body", "form", "query", "path", "header", "cookie") and not part_str.isdigit():
                field_name = part_str
                break

        if not field_name and loc:
            field_name = str(loc[-1])

        if not field_name:
            field_name = "unknown"

        msg = error.get("msg", "Validation error")

        if field_name in errors_dict:
            errors_dict[field_name] += f". {msg}"
        else:
            errors_dict[field_name] = msg

    response = ValidationErrorResponse(
        type="validation_error",
        payload=errors_dict
    )

    return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content=response.model_dump())


async def custom_validation_exception_handler(request: Request, exc: ValidationError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content=exc.detail
    )


def raise_validation_error(errors: dict[str, str]) -> None:
    raise ValidationError(errors)

