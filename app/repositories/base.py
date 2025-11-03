from collections.abc import Sequence
from typing import Generic, TypeVar

from sqlalchemy.orm import Session

T = TypeVar("T")


class Repository(Generic[T]):
    def __init__(self, session: Session):
        self.session = session

    def add(self, entity: T) -> T:
        self.session.add(entity)
        self.session.flush()
        return entity

    def delete(self, entity: T) -> None:
        self.session.delete(entity)

    def list(self, model: type[T], skip: int = 0, limit: int = 100) -> Sequence[T]:
        return self.session.query(model).offset(skip).limit(limit).all()


