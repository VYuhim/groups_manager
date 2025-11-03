
from pydantic import BaseModel

from app.core.enums import RoleName


class RoleResponse(BaseModel):
    name: RoleName

    class Config:
        from_attributes = True


class RoleAssignmentRequest(BaseModel):
    roles: list[RoleName]


class RoleManageRequest(BaseModel):
    username: str
    roles: list[RoleName]


