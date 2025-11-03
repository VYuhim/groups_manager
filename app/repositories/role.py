
from sqlalchemy.orm import Session

from app.models.role import Role


class RoleRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_by_name(self, name: str) -> Role | None:
        return self.session.query(Role).filter(Role.name == name).first()

    def add(self, role: Role) -> Role:
        self.session.add(role)
        self.session.flush()
        return role


