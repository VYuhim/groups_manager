
from sqlalchemy.orm import Session, selectinload

from app.models.user import User


class UserRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, user_id: int) -> User | None:
        return (
            self.session.query(User)
            .options(selectinload(User.roles))
            .filter(User.id == user_id)
            .first()
        )

    def get_by_email(self, email: str) -> User | None:
        return self.session.query(User).filter(User.email == email).first()

    def get_by_username(self, username: str) -> User | None:
        return (
            self.session.query(User)
            .options(selectinload(User.roles))
            .filter(User.username == username)
            .first()
        )

    def add(self, user: User) -> User:
        self.session.add(user)
        self.session.flush()
        return user

    def list(self, skip: int = 0, limit: int = 100) -> list[User]:
        return self.session.query(User).offset(skip).limit(limit).all()


