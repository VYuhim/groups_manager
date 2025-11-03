
from pydantic import BaseModel


class ValidationErrorResponse(BaseModel):
    type: str
    payload: dict[str, str]

