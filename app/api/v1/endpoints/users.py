from fastapi import APIRouter, Depends, status

from app.core.security import bearer_scheme
from app.schemas.user import UserCreate, UserResponse
from app.services.auth import get_current_active_user
from app.services.user import UserService, get_user_service

router = APIRouter()


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(
    user_in: UserCreate,
    user_service: UserService = Depends(get_user_service),
):
    user = user_service.create_user(user_in)
    return user


@router.get("/", response_model=list[UserResponse], dependencies=[Depends(bearer_scheme)])
def get_users(
    skip: int = 0,
    limit: int = 100,
    current_user=Depends(get_current_active_user),
    user_service: UserService = Depends(get_user_service),
):
    users = user_service.list_users(skip=skip, limit=limit)
    return users


@router.get("/{user_id}", response_model=UserResponse, dependencies=[Depends(bearer_scheme)])
def get_user(
    user_id: int,
    current_user=Depends(get_current_active_user),
    user_service: UserService = Depends(get_user_service),
):
    return user_service.get_user_or_fail(user_id)

