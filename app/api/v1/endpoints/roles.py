from fastapi import APIRouter, Depends, status

from app.core.enums import RoleName
from app.core.exceptions import raise_validation_error
from app.schemas.role import RoleManageRequest
from app.schemas.user import UserResponse
from app.services.auth import require_roles
from app.services.user import UserService, get_user_service

router = APIRouter()


@router.post("/", response_model=UserResponse, status_code=status.HTTP_200_OK)
def add_user_roles(
    request: RoleManageRequest,
    current_user=Depends(require_roles(RoleName.admin)),
    user_service: UserService = Depends(get_user_service),
):
    user = user_service.get_user_by_username_or_fail(request.username)

    if RoleName.admin in request.roles:
        raise_validation_error({"roles": "Нельзя добавить роль администратора через API"})

    user_service.assign_roles(user, request.roles)
    user = user_service.get_user_by_username_or_fail(request.username)
    return user


@router.delete("/", response_model=UserResponse)
def remove_user_roles(
    request: RoleManageRequest,
    current_user=Depends(require_roles(RoleName.admin)),
    user_service: UserService = Depends(get_user_service),
):
    user = user_service.get_user_by_username_or_fail(request.username)

    if RoleName.admin in request.roles:
        if current_user.username == request.username:
            raise_validation_error({"username": "Нельзя снять свою роль администратора"})
        if not UserService.user_has_role(user, RoleName.admin):
            raise_validation_error({"username": "Пользователь не администратор"})

    user_service.remove_roles(user, request.roles)
    user = user_service.get_user_by_username_or_fail(request.username)
    return user


