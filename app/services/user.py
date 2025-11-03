from collections.abc import Iterable

from fastapi import Depends

from app.core.enums import RoleName
from app.core.exceptions import raise_validation_error
from app.core.security import get_password_hash, verify_password
from app.domain.errors import UserNotFound
from app.models.role import Role
from app.models.user import User
from app.schemas.user import UserCreate
from app.uow import UnitOfWork, get_uow


class UserService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    def get_user_by_id(self, user_id: int) -> User | None:
        return self.uow.users.get_by_id(user_id)

    def get_user_by_email(self, email: str) -> User | None:
        return self.uow.users.get_by_email(email)

    def get_user_by_username(self, username: str) -> User | None:
        return self.uow.users.get_by_username(username)

    def create_user(self, user_in: UserCreate) -> User:
        if self.get_user_by_email(user_in.email):
            raise_validation_error({"email": "Данный email уже используется"})
        if self.get_user_by_username(user_in.username):
            raise_validation_error({"username": "Данный логин уже используется"})
        hashed_password = get_password_hash(user_in.password)
        user = User(email=user_in.email, username=user_in.username, hashed_password=hashed_password)
        self.uow.users.add(user)
        self.uow.commit()
        return user

    def authenticate_user(self, email: str, password: str) -> User:
        user = self.get_user_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            raise_validation_error({"email": "Неверный email или пароль"})
        return user

    def get_or_create_role(self, name: RoleName | str) -> Role:
        normalized = Role.normalize_name(name)
        role = self.uow.roles.get_by_name(normalized)
        if role:
            return role
        role = Role(name=normalized)
        self.uow.roles.add(role)
        return role

    def assign_role(self, user: User, name: RoleName | str) -> None:
        role = self.get_or_create_role(name)
        if role not in user.roles:
            user.roles.append(role)
            self.uow.commit()

    def remove_role(self, user: User, name: RoleName | str) -> None:
        normalized = Role.normalize_name(name)
        user.roles[:] = [role for role in user.roles if role.name != normalized]
        self.uow.commit()

    def assign_roles(self, user: User, names: Iterable[RoleName | str]) -> None:
        for name in names:
            role = self.get_or_create_role(name)
            if role not in user.roles:
                user.roles.append(role)
        self.uow.commit()

    def remove_roles(self, user: User, names: Iterable[RoleName | str]) -> None:
        normalized_targets = {Role.normalize_name(name) for name in names}
        user.roles[:] = [role for role in user.roles if role.name not in normalized_targets]
        self.uow.commit()

    @staticmethod
    def user_has_role(user: User, name: RoleName | str) -> bool:
        normalized = Role.normalize_name(name)
        return any(role.name == normalized for role in user.roles)

    def sync_roles(self, user: User, names: Iterable[RoleName | str]) -> None:
        normalized_targets = {Role.normalize_name(name) for name in names}
        current = {role.name for role in user.roles}
        for name in normalized_targets - current:
            self.assign_role(user, name)
        for name in current - normalized_targets:
            self.remove_role(user, name)
        self.uow.commit()

    def list_users(self, skip: int = 0, limit: int = 100) -> list[User]:
        return self.uow.users.list(skip=skip, limit=limit)

    def get_user_or_fail(self, user_id: int) -> User:
        user = self.get_user_by_id(user_id)
        if not user:
            raise UserNotFound()
        return user

    def get_user_by_username_or_fail(self, username: str) -> User:
        user = self.get_user_by_username(username)
        if not user:
            raise_validation_error({"username": "Пользователь не найден"})
        return user


def get_user_service(uow: UnitOfWork = Depends(get_uow)) -> "UserService":
    return UserService(uow)

