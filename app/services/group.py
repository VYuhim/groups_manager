from fastapi import Depends
from sqlalchemy import or_

from app.core.enums import RoleName
from app.core.exceptions import raise_validation_error
from app.domain.errors import (
    GroupNotFound,
    PermissionDenied,
)
from app.models.group import Group, GroupOwner
from app.models.user import User
from app.schemas.group import GroupCreate, GroupUpdate
from app.services.user import UserService
from app.uow import UnitOfWork, get_uow


class GroupService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow
        self.user_service = UserService(uow)

    def user_is_group_owner(self, user: User, group: Group) -> bool:
        return any(link.user_id == user.id for link in group.owner_links)

    def user_is_primary_owner(self, user: User, group: Group) -> bool:
        return any(link.user_id == user.id and link.is_primary for link in group.owner_links)

    def user_can_manage_group(self, user: User, group: Group) -> bool:
        if self.user_service.user_has_role(user, RoleName.admin):
            return True
        if self.user_service.user_has_role(user, RoleName.teacher):
            return self.user_is_group_owner(user, group)
        return False

    def user_can_manage_owners(self, user: User, group: Group) -> bool:
        if self.user_service.user_has_role(user, RoleName.admin):
            return True
        if self.user_service.user_has_role(user, RoleName.teacher):
            return self.user_is_primary_owner(user, group)
        return False

    def set_primary_owner(self, group: Group, owner: User) -> None:
        for link in group.owner_links:
            link.is_primary = link.user_id == owner.id
        if not any(link.user_id == owner.id for link in group.owner_links):
            group.owner_links.append(GroupOwner(user=owner, group=group, is_primary=True))

    def add_co_owner(self, group: Group, owner: User) -> None:
        for link in group.owner_links:
            if link.user_id == owner.id:
                return
        group.owner_links.append(GroupOwner(user=owner, group=group, is_primary=False))

    def remove_owner(self, group: Group, user_id: int) -> None:
        group.owner_links[:] = [link for link in group.owner_links if link.user_id != user_id]

    def create_group(self, current_user: User, group_data: GroupCreate) -> Group:
        conflict = self.uow.groups.get_by_name(group_data.name)
        if conflict:
            raise_validation_error({"name": "Группа с таким именем уже существует"})

        group = Group(name=group_data.name, description=group_data.description)
        self.uow.groups.add(group)

        primary_owner: User | None = None
        if group_data.primary_owner is not None:
            owner_candidate = self.uow.users.get_by_username(group_data.primary_owner)
            if not owner_candidate:
                raise_validation_error({"primary_owner": "Пользователь не найден"})
            if not self.user_service.user_has_role(owner_candidate, RoleName.teacher):
                raise_validation_error({"primary_owner": "Первичный владелец должен иметь роль учителя"})
            if not self.user_service.user_has_role(current_user, RoleName.admin) and owner_candidate.id != current_user.id:
                raise PermissionDenied("not_allowed", "Not allowed to assign another primary owner")
            primary_owner = owner_candidate
        else:
            if self.user_service.user_has_role(current_user, RoleName.teacher):
                primary_owner = current_user
            elif self.user_service.user_has_role(current_user, RoleName.admin):
                raise_validation_error({"primary_owner": "Укажите первичного владельца"})

        if not primary_owner:
            raise_validation_error({"primary_owner": "Укажите первичного владельца"})

        group.owner_links.append(GroupOwner(user=primary_owner, group=group, is_primary=True))

        if group_data.co_owners:
            if not self.user_service.user_has_role(current_user, RoleName.admin):
                raise PermissionDenied("co_owner_forbidden", "Only admins can assign co-owners on creation")
            co_owner_usernames = set(group_data.co_owners) - {primary_owner.username}
            if co_owner_usernames:
                teachers = [self.uow.users.get_by_username(username) for username in co_owner_usernames]
                if any(t is None for t in teachers):
                    raise_validation_error({"co_owners": "Один или несколько совладельцев не найдены"})
                for teacher in teachers:
                    if not self.user_service.user_has_role(teacher, RoleName.teacher):
                        raise_validation_error({"co_owners": "Совладелец должен иметь роль учителя"})
                    self.add_co_owner(group, teacher)

        self.uow.commit()
        return group


    def list_groups_for_user(self, current_user: User, skip: int, limit: int) -> list[Group]:
        session = self.uow.session
        query = session.query(Group)
        if self.user_service.user_has_role(current_user, RoleName.admin):
            return query.offset(skip).limit(limit).all()
        filters = []
        if self.user_service.user_has_role(current_user, RoleName.teacher):
            filters.append(Group.owner_links.any(GroupOwner.user_id == current_user.id))
        if self.user_service.user_has_role(current_user, RoleName.student):
            filters.append(Group.users.any(User.id == current_user.id))
        if not filters:
            return []
        query = query.filter(or_(*filters))
        return query.offset(skip).limit(limit).all()


    def get_group_for_user(self, current_user: User, group_id: int) -> Group:
        group = self.uow.groups.get_by_id(group_id)
        if not group:
            raise GroupNotFound()
        if self.user_service.user_has_role(current_user, RoleName.admin):
            return group
        if self.user_service.user_has_role(current_user, RoleName.teacher) and self.user_is_group_owner(current_user, group):
            return group
        if self.user_service.user_has_role(current_user, RoleName.student) and self._is_member(current_user.id, group.id):
            return group
        raise PermissionDenied("access_denied", "Access denied")


    def update_group_info(self, current_user: User, group_id: int, group_data: GroupUpdate) -> Group:
        group = self.uow.groups.get_by_id(group_id)
        if not group:
            raise GroupNotFound()
        if not self.user_can_manage_group(current_user, group):
            raise PermissionDenied("access_denied", "Access denied")

        if group_data.name is not None:
            conflict = self.uow.groups.get_by_name(group_data.name)
            if conflict and conflict.id != group.id:
                raise_validation_error({"name": "Группа с таким именем уже существует"})
            group.name = group_data.name

        if group_data.description is not None:
            group.description = group_data.description

        self.uow.commit()
        return group


    def delete_group(self, current_user: User, group_id: int) -> None:
        group = self.uow.groups.get_by_id(group_id)
        if not group:
            raise GroupNotFound()
        if not self.user_service.user_has_role(current_user, RoleName.admin) and not self.user_is_group_owner(current_user, group):
            raise PermissionDenied("access_denied", "Access denied")
        self.uow.groups.delete(group)
        self.uow.commit()


    def add_user_to_group(self, current_user: User, group_id: int, username: str) -> None:
        group = self.uow.groups.get_by_id(group_id)
        if not group:
            raise GroupNotFound()
        if not self.user_can_manage_group(current_user, group):
            raise PermissionDenied("access_denied", "Access denied")
        user = self.uow.users.get_by_username(username)
        if not user:
            raise_validation_error({"username": "Пользователь не найден"})
        if self._is_member(user.id, group.id):
            raise_validation_error({"username": "Пользователь уже состоит в группе"})
        group.users.append(user)
        self.uow.commit()


    def remove_user_from_group(self, current_user: User, group_id: int, username: str) -> None:
        group = self.uow.groups.get_by_id(group_id)
        if not group:
            raise GroupNotFound()
        if not self.user_can_manage_group(current_user, group):
            raise PermissionDenied("access_denied", "Access denied")
        user = self.uow.users.get_by_username(username)
        if not user:
            raise_validation_error({"username": "Пользователь не найден"})
        if not self._is_member(user.id, group.id):
            raise_validation_error({"username": "Пользователя нет в группе"})
        group.users.remove(user)
        self.uow.commit()


    def add_owner_to_group(self, current_user: User, group_id: int, username: str) -> Group:
        group = self.uow.groups.get_by_id(group_id)
        if not group:
            raise GroupNotFound()
        if not self.user_can_manage_owners(current_user, group):
            raise PermissionDenied("access_denied", "Access denied")
        teacher = self.uow.users.get_by_username(username)
        if not teacher:
            raise_validation_error({"username": "Пользователь не найден"})
        if not self.user_service.user_has_role(teacher, RoleName.teacher):
            raise_validation_error({"username": "Владелец должен иметь роль учителя"})
        self.add_co_owner(group, teacher)
        self.uow.commit()
        return group


    def change_primary_owner(self, current_user: User, group_id: int, username: str) -> Group:
        if not self.user_service.user_has_role(current_user, RoleName.admin):
            raise PermissionDenied("access_denied", "Access denied")
        group = self.uow.groups.get_by_id(group_id)
        if not group:
            raise GroupNotFound()
        teacher = self.uow.users.get_by_username(username)
        if not teacher:
            raise_validation_error({"username": "Пользователь не найден"})
        if not self.user_service.user_has_role(teacher, RoleName.teacher):
            raise_validation_error({"username": "Первичный владелец должен иметь роль учителя"})
        self.set_primary_owner(group, teacher)
        self.uow.commit()
        return group


    def remove_owner_from_group(self, current_user: User, group_id: int, username: str) -> Group:
        group = self.uow.groups.get_by_id(group_id)
        if not group:
            raise GroupNotFound()
        if not self.user_can_manage_owners(current_user, group):
            raise PermissionDenied("access_denied", "Access denied")
        user = self.uow.users.get_by_username(username)
        if not user:
            raise_validation_error({"username": "Пользователь не найден"})
        if group.primary_owner == username:
            raise_validation_error({"username": "Нельзя удалить первичного владельца"})
        self.remove_owner(group, user.id)
        self.uow.commit()
        return group

    def _is_member(self, user_id: int, group_id: int) -> bool:
        session = self.uow.session
        return (
            session.query(Group)
            .filter(Group.id == group_id, Group.users.any(User.id == user_id))
            .first()
            is not None
        )


def get_group_service(uow: UnitOfWork = Depends(get_uow)) -> "GroupService":
    return GroupService(uow)

