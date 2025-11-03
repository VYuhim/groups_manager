from sqlalchemy import Boolean, Column, DateTime, Integer, String
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.base import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    groups = relationship(
        "Group",
        secondary="user_groups",
        back_populates="users",
    )

    roles = relationship(
        "Role",
        secondary="user_roles",
        back_populates="users",
    )

    group_owner_links = relationship(
        "GroupOwner",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    owned_groups = relationship(
        "Group",
        secondary="group_owners",
        viewonly=True,
        back_populates="owners",
    )

