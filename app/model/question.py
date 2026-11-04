from sqlalchemy import (
    Integer,
    Text,
    ForeignKey,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column

from app.model import Base


class Question(Base):
    __tablename__ = "questions"

    __table_args__ = (
        UniqueConstraint(
            "role_id",
            "question_number",
            name="uq_role_question_number"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    role_id: Mapped[int] = mapped_column(
        ForeignKey("roles.id"),
        nullable=False
    )

    question_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    question_text: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    grading_guide: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )