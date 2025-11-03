from datetime import timedelta

from fastapi import APIRouter, Depends

from app.core.config import settings
from app.core.exceptions import raise_validation_error
from app.core.security import bearer_scheme, create_access_token, verify_password
from app.schemas.token import Token
from app.schemas.user import LoginRequest, UserResponse
from app.services.auth import get_current_active_user
from app.services.user import UserService, get_user_service

router = APIRouter()


@router.post("/login", response_model=Token)
def login_access_token(
    login_data: LoginRequest,
    user_service: UserService = Depends(get_user_service),
):
    user = user_service.get_user_by_username(login_data.username)
    if not user or not verify_password(login_data.password, user.hashed_password):
        raise_validation_error({"username": "Неверный логин или пароль"})
    access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = create_access_token(str(user.id), expires_delta=access_token_expires)
    return Token(access_token=access_token)


@router.get("/me", response_model=UserResponse, dependencies=[Depends(bearer_scheme)])
def read_current_user(current_user=Depends(get_current_active_user)):
    return current_user

