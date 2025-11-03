
from sqlalchemy.orm import Session

from app.models.group import Group


class GroupRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, group_id: int) -> Group | None:
        return self.session.query(Group).filter(Group.id == group_id).first()

    def get_by_name(self, name: str) -> Group | None:
        return self.session.query(Group).filter(Group.name == name).first()

    def add(self, group: Group) -> Group:
        self.session.add(group)
        self.session.flush()
        return group

    def delete(self, group: Group) -> None:
        self.session.delete(group)

    def list(self, skip: int = 0, limit: int = 100) -> list[Group]:
        return self.session.query(Group).offset(skip).limit(limit).all()


