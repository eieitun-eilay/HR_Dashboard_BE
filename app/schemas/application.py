from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict

from app.schemas.question import CandidateQuestionResponse


ApplicationStatus = Literal[
    "not_started",
    "in_progress",
    "completed"
]


class ApplicationCreate(BaseModel):
    candidate_id: int
    role_id: int


class ApplicationUpdate(BaseModel):
    status: ApplicationStatus | None = None
    started_at: datetime | None = None
    current_question: int | None = None
    completed_at: datetime | None = None


class ApplicationResponse(BaseModel):
    id: int
    candidate_id: int
    role_id: int
    invitation_generated_at: datetime | None
    status: ApplicationStatus
    started_at: datetime | None
    current_question: int
    completed_at: datetime | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ApplicationLinkResponse(BaseModel):
    application_id: int
    candidate_name: str
    role_title: str
    candidate_url: str
    status: ApplicationStatus


class CandidateSessionResponse(BaseModel):
    """Returned when a candidate opens or starts their session via the token link."""
    application_id: int
    candidate_name: str
    role_title: str
    status: ApplicationStatus
    started_at: datetime | None
    current_question: int
    questions: list[CandidateQuestionResponse]