from datetime import datetime
from typing import Literal

from sqlalchemy import (
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    CheckConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.model import Base


EvaluationStatus = Literal[
    "queued",
    "scored",
    "failed",
    "needs_person",
]


class Evaluation(Base):
    __tablename__ = "evaluations"

    __table_args__ = (
        CheckConstraint(
            "ai_score IS NULL OR ai_score BETWEEN 1 AND 4",
            name="ck_evaluation_ai_score",
        ),
        CheckConstraint(
            "final_score IS NULL OR final_score BETWEEN 1 AND 4",
            name="ck_evaluation_final_score",
        ),
        CheckConstraint(
            "status IN ('queued', 'scored', 'failed', 'needs_person')",
            name="ck_evaluation_status",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    answer_id: Mapped[int] = mapped_column(
        ForeignKey("answers.id"),
        unique=True,
        nullable=False,
    )

    ai_score: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )

    ai_reasoning: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    final_score: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )

    override_reason: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="queued",
        nullable=False,
    )

    error_message: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )