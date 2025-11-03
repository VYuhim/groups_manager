from fastapi import Depends, HTTPException, status
from jose import JWTError
from pydantic import ValidationError

from app.core.enums import RoleName
from app.core.security import bearer_scheme, decode_access_token, get_token
from app.models.user import User
from app.schemas.token import TokenPayload
from app.services.user import UserService
from app.uow import UnitOfWork, get_uow


def get_current_user(
    uow: UnitOfWork = Depends(get_uow),
    credentials = Depends(bearer_scheme),
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        token = get_token(credentials)
        payload = decode_access_token(token)
        token_data = TokenPayload.model_validate(payload)
    except (JWTError, ValidationError):
        raise credentials_exception from None
    if not token_data.sub:
        raise credentials_exception
    try:
        user_id = int(token_data.sub)
    except ValueError:
        raise credentials_exception from None
    user_service = UserService(uow)
    user = user_service.get_user_by_id(user_id)
    if not user:
        raise credentials_exception
    return user


def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    if not current_user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user")
    return current_user


def require_roles(*role_names: RoleName):
    def dependency(current_user: User = Depends(get_current_active_user)) -> User:
        if not role_names:
            return current_user
        if any(UserService.user_has_role(current_user, role) for role in role_names):
            return current_user
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")

    return dependency


