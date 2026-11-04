import hashlib

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.model.application import Application
from app.model.answer import Answer
from app.model.question import Question
from app.schemas import AnswerCreate


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def submit_answer(db: Session, token: str, data: AnswerCreate) -> Answer:
    application = db.query(Application).filter(
        Application.access_token_hash == hash_token(token)
    ).first()

    if not application:
        raise HTTPException(status_code=404, detail="Invalid invitation link")

    if application.status == "completed":
        raise HTTPException(status_code=400, detail="Application is completed")

    question = db.get(Question, data.question_id)

    if not question or question.role_id != application.role_id:
        raise HTTPException(status_code=404, detail="Question not found")

    existing = db.query(Answer).filter(
        Answer.application_id == application.id,
        Answer.question_id == data.question_id,
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Answer already submitted for this question",
        )

    answer = Answer(
        application_id=application.id,
        question_id=data.question_id,
        answer_type=data.answer_type,
        text_content=data.text_content,
    )

    db.add(answer)

    if application.status == "not_started":
        application.status = "in_progress"

    db.commit()
    db.refresh(answer)

    return answer


def get_application_answers(
    db: Session,
    application_id: int,
) -> list[Answer]:
    application = db.get(Application, application_id)

    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    return db.query(Answer).filter(
        Answer.application_id == application_id
    ).all()