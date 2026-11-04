from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.model.answer import Answer
from app.model.evaluation import Evaluation
from app.schemas import EvaluationCreate, EvaluationUpdate, EvaluationAIResult


def create_evaluation(db: Session, data: EvaluationCreate) -> Evaluation:
    answer = db.get(Answer, data.answer_id)

    if not answer:
        raise HTTPException(status_code=404, detail="Answer not found")

    existing = db.query(Evaluation).filter(
        Evaluation.answer_id == data.answer_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Evaluation already exists for this answer",
        )

    evaluation = Evaluation(
        answer_id=data.answer_id,
        status="queued",
    )

    db.add(evaluation)
    db.commit()
    db.refresh(evaluation)

    return evaluation


def get_evaluations(db: Session) -> list[Evaluation]:
    return db.query(Evaluation).all()


def get_evaluation(db: Session, evaluation_id: int) -> Evaluation:
    evaluation = db.get(Evaluation, evaluation_id)

    if not evaluation:
        raise HTTPException(status_code=404, detail="Evaluation not found")

    return evaluation


def record_ai_result(
    db: Session,
    evaluation_id: int,
    data: EvaluationAIResult,
) -> Evaluation:
    evaluation = db.get(Evaluation, evaluation_id)

    if not evaluation:
        raise HTTPException(status_code=404, detail="Evaluation not found")

    evaluation.ai_score = data.ai_score
    evaluation.ai_reasoning = data.ai_reasoning
    evaluation.status = "scored"
    evaluation.completed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(evaluation)

    return evaluation


def mark_failed(
    db: Session,
    evaluation_id: int,
    error_message: str,
) -> Evaluation:
    evaluation = db.get(Evaluation, evaluation_id)

    if not evaluation:
        raise HTTPException(status_code=404, detail="Evaluation not found")

    evaluation.status = "failed"
    evaluation.error_message = error_message
    evaluation.completed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(evaluation)

    return evaluation


def update_evaluation(
    db: Session,
    evaluation_id: int,
    data: EvaluationUpdate,
) -> Evaluation:
    evaluation = db.get(Evaluation, evaluation_id)

    if not evaluation:
        raise HTTPException(status_code=404, detail="Evaluation not found")

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(evaluation, key, value)

    db.commit()
    db.refresh(evaluation)

    return evaluation