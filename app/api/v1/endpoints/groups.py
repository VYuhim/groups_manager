
from fastapi import APIRouter, Depends, status

from app.core.enums import RoleName
from app.models.user import User
from app.schemas.group import (
    GroupCreate,
    GroupOwnerRequest,
    GroupPrimaryOwnerRequest,
    GroupResponse,
    GroupUpdate,
    GroupWithUsers,
    UserInGroupRequest,
)
from app.services.auth import get_current_active_user, require_roles
from app.services.group import GroupService, get_group_service

router = APIRouter()


@router.post("/", response_model=GroupResponse, status_code=status.HTTP_201_CREATED)
def create_group(
    group_data: GroupCreate,
    current_user: User = Depends(require_roles(RoleName.admin, RoleName.teacher)),
    service: GroupService = Depends(get_group_service),
):
    return service.create_group(current_user, group_data)


@router.get("/", response_model=list[GroupResponse])
def get_groups(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    service: GroupService = Depends(get_group_service),
):
    return service.list_groups_for_user(current_user, skip, limit)


@router.get("/{group_id}", response_model=GroupWithUsers)
def get_group(
    group_id: int,
    current_user: User = Depends(get_current_active_user),
    service: GroupService = Depends(get_group_service),
):
    return service.get_group_for_user(current_user, group_id)


@router.patch("/{group_id}", response_model=GroupResponse)
def update_group(
    group_id: int,
    group_data: GroupUpdate,
    current_user: User = Depends(get_current_active_user),
    service: GroupService = Depends(get_group_service),
):
    return service.update_group_info(current_user, group_id, group_data)


@router.delete("/{group_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_group(
    group_id: int,
    current_user: User = Depends(get_current_active_user),
    service: GroupService = Depends(get_group_service),
):
    service.delete_group(current_user, group_id)
    return None


@router.post("/{group_id}/users", status_code=status.HTTP_200_OK)
def add_user_to_group(
    group_id: int,
    request: UserInGroupRequest,
    current_user: User = Depends(get_current_active_user),
    service: GroupService = Depends(get_group_service),
):
    service.add_user_to_group(current_user, group_id, request.username)
    return {"message": "User added to group successfully"}


@router.delete("/{group_id}/users", status_code=status.HTTP_200_OK)
def remove_user_from_group(
    group_id: int,
    request: UserInGroupRequest,
    current_user: User = Depends(get_current_active_user),
    service: GroupService = Depends(get_group_service),
):
    service.remove_user_from_group(current_user, group_id, request.username)
    return {"message": "User removed from group successfully"}


@router.post("/{group_id}/owners", response_model=GroupResponse)
def add_owner(
    group_id: int,
    request: GroupOwnerRequest,
    current_user: User = Depends(require_roles(RoleName.admin, RoleName.teacher)),
    service: GroupService = Depends(get_group_service),
):
    return service.add_owner_to_group(current_user, group_id, request.username)


@router.patch("/{group_id}/owners/primary", response_model=GroupResponse)
def change_primary_owner(
    group_id: int,
    request: GroupPrimaryOwnerRequest,
    current_user: User = Depends(require_roles(RoleName.admin)),
    service: GroupService = Depends(get_group_service),
):
    return service.change_primary_owner(current_user, group_id, request.username)


@router.delete("/{group_id}/owners/{username}", response_model=GroupResponse)
def delete_owner(
    group_id: int,
    username: str,
    current_user: User = Depends(require_roles(RoleName.admin, RoleName.teacher)),
    service: GroupService = Depends(get_group_service),
):
    return service.remove_owner_from_group(current_user, group_id, username)



