from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.schemas.group import GroupResponse
from app.schemas.role import RoleResponse


class UserBase(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=50)


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=1)


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)


class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    groups: list["GroupResponse"] = Field(default_factory=list)
    roles: list["RoleResponse"] = Field(default_factory=list)

    class Config:
        from_attributes = True


UserResponse.model_rebuild()

