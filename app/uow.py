
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.repositories.group import GroupRepository
from app.repositories.role import RoleRepository
from app.repositories.user import UserRepository


class UnitOfWork:
    def __init__(self, session: Session | None = None):
        self._external_session = session is not None
        self.session = session or SessionLocal()
        self.users = UserRepository(self.session)
        self.roles = RoleRepository(self.session)
        self.groups = GroupRepository(self.session)

    def __enter__(self) -> "UnitOfWork":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        if exc_type is None:
            self.commit()
        else:
            self.rollback()
        if not self._external_session:
            self.session.close()

    def commit(self) -> None:
        self.session.commit()

    def rollback(self) -> None:
        self.session.rollback()


def get_uow() -> UnitOfWork:
    uow = UnitOfWork()
    try:
        yield uow
    finally:
        uow.session.close()


