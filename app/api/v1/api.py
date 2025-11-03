from fastapi import APIRouter, Depends

from app.api.v1.endpoints import auth, groups, roles, users
from app.core.security import bearer_scheme

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(
    groups.router,
    prefix="/groups",
    tags=["groups"],
    dependencies=[Depends(bearer_scheme)]
)
api_router.include_router(
    roles.router,
    prefix="/roles",
    tags=["roles"],
    dependencies=[Depends(bearer_scheme)]
)
api_router.include_router(
    users.router,
    prefix="/users",
    tags=["users"],
)

