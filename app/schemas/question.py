from pydantic import BaseModel, ConfigDict


class QuestionCreate(BaseModel):
    role_id: int
    question_number: int
    question_text: str
    grading_guide: str


class QuestionUpdate(BaseModel):
    role_id: int | None = None
    question_number: int | None = None
    question_text: str | None = None
    grading_guide: str | None = None


class QuestionResponse(BaseModel):
    id: int
    role_id: int
    question_number: int
    question_text: str
    grading_guide: str

    model_config = ConfigDict(from_attributes=True)


class CandidateQuestionResponse(BaseModel):
    """Question shape returned to the candidate — grading_guide is intentionally excluded."""
    question_id: int
    question_number: int
    question_text: str
    answered: bool = False  # True if this application already has an answer