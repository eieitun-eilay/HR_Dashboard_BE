from sqlalchemy import (
    String,
    DateTime,
    ForeignKey,
    Table,
    Column,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.model import Base


candidate_roles = Table(
    "candidate_roles",
    Base.metadata,
    Column(
        "candidate_id",
        ForeignKey("candidates.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "role_id",
        ForeignKey("roles.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)


class Candidate(Base):
    __tablename__ = "candidates"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    full_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(150),
        unique=True,
        nullable=True
    )

    phone: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True
    )

    created_at: Mapped[DateTime] = mapped_column(
        DateTime,
        server_default=func.now()
    )

    roles: Mapped[list["Role"]] = relationship(
        "Role",
        secondary=candidate_roles,
        backref="candidates",
        lazy="selectin",
    )

    applications: Mapped[list["Application"]] = relationship(
        "Application",
        back_populates="candidate",
        lazy="selectin",
    )