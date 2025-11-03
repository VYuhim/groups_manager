from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Table
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.base import Base

user_group_association = Table(
    "user_groups",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    Column("group_id", Integer, ForeignKey("groups.id", ondelete="CASCADE"), primary_key=True),
)


class Group(Base):
    __tablename__ = "groups"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    description = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    users = relationship(
        "User",
        secondary=user_group_association,
        back_populates="groups",
    )

    owner_links = relationship(
        "GroupOwner",
        back_populates="group",
        cascade="all, delete-orphan",
    )

    owners = relationship(
        "User",
        secondary="group_owners",
        viewonly=True,
        back_populates="owned_groups",
    )

    @property
    def primary_owner_id(self) -> int | None:
        for link in self.owner_links:
            if link.is_primary:
                return link.user_id
        return None

    @property
    def primary_owner(self) -> str | None:
        for link in self.owner_links:
            if link.is_primary:
                return link.user.username
        return None

    @property
    def co_owner_ids(self) -> list[int]:
        return [link.user_id for link in self.owner_links if not link.is_primary]

    @property
    def co_owners(self) -> list[str]:
        return [link.user.username for link in self.owner_links if not link.is_primary]


class GroupOwner(Base):
    __tablename__ = "group_owners"

    group_id = Column(Integer, ForeignKey("groups.id", ondelete="CASCADE"), primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    is_primary = Column(Boolean, nullable=False, default=False)

    group = relationship("Group", back_populates="owner_links")
    user = relationship("User", back_populates="group_owner_links")

