from datetime import datetime
from pydantic import BaseModel, ConfigDict


class AnswerCreate(BaseModel):
    question_id: int
    answer_type: str
    text_content: str | None = None


class AnswerUpdate(BaseModel):
    answer_type: str | None = None
    text_content: str | None = None


class AnswerResponse(BaseModel):
    id: int
    application_id: int
    question_id: int
    answer_type: str
    text_content: str | None
    audio_path: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)