from datetime import datetime

from pydantic import BaseModel, Field


class GroupBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: str | None = Field(None, max_length=500)


class GroupCreate(GroupBase):
    primary_owner: str | None = None
    co_owners: list[str] = Field(default_factory=list)


class GroupUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=100)
    description: str | None = Field(None, max_length=500)


class GroupResponse(GroupBase):
    id: int
    created_at: datetime
    updated_at: datetime | None = None
    primary_owner: str | None = None
    co_owners: list[str] = Field(default_factory=list)

    class Config:
        from_attributes = True


class GroupWithUsers(GroupResponse):
    users: list["UserInGroup"] = Field(default_factory=list)

    class Config:
        from_attributes = True


class UserInGroup(BaseModel):
    id: int
    username: str
    email: str

    class Config:
        from_attributes = True


class UserInGroupRequest(BaseModel):
    username: str


class GroupOwnerRequest(BaseModel):
    username: str


class GroupPrimaryOwnerRequest(BaseModel):
    username: str


GroupWithUsers.model_rebuild()

