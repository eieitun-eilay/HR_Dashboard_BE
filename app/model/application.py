from sqlalchemy import (
    String,
    Integer,
    DateTime,
    ForeignKey,
    func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.model import Base


class Application(Base):
    __tablename__ = "applications"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    candidate_id: Mapped[int] = mapped_column(
        ForeignKey("candidates.id"),
        nullable=False
    )

    role_id: Mapped[int] = mapped_column(
        ForeignKey("roles.id"),
        nullable=False
    )

    access_token_hash: Mapped[str | None] = mapped_column(
        String(255),
        unique=True,
        nullable=True
    )

    invitation_generated_at: Mapped[DateTime | None] = mapped_column(
        DateTime,
        nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="not_started",
        nullable=False
    )

    started_at: Mapped[DateTime | None] = mapped_column(
        DateTime,
        nullable=True
    )

    current_question: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False
    )

    completed_at: Mapped[DateTime | None] = mapped_column(
        DateTime,
        nullable=True
    )

    created_at: Mapped[DateTime] = mapped_column(
        DateTime,
        server_default=func.now()
    )

    candidate: Mapped["Candidate"] = relationship(
        "Candidate",
        back_populates="applications",
    )

    role: Mapped["Role"] = relationship(
        "Role",
        lazy="joined",
    )

    @property
    def application_id(self) -> int:
        return self.id

    @property
    def role_title(self) -> str | None:
        return self.role.title if self.role else None