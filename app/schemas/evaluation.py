from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


EvaluationStatus = Literal[
    "queued",
    "scored",
    "failed",
    "needs_person",
]


class EvaluationCreate(BaseModel):
    answer_id: int


class EvaluationUpdate(BaseModel):
    final_score: int | None = Field(
        default=None, ge=1, le=4
    )
    override_reason: str | None = None


class EvaluationAIResult(BaseModel):
    ai_score: int = Field(ge=1, le=4)
    ai_reasoning: str


class EvaluationResponse(BaseModel):
    id: int
    answer_id: int
    ai_score: int | None
    ai_reasoning: str | None
    final_score: int | None
    override_reason: str | None
    status: EvaluationStatus
    error_message: str | None
    created_at: datetime
    completed_at: datetime | None

    model_config = ConfigDict(from_attributes=True)