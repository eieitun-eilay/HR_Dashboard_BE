from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.model.answer import Answer
from app.model.evaluation import Evaluation
from app.schemas import (
    EvaluationCreate,
    EvaluationUpdate,
    EvaluationAIResult,
    EvaluationResponse,
)

router = APIRouter(prefix="/evaluations", tags=["Evaluations"])


@router.post(
    "/",
    response_model=EvaluationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_evaluation(
    data: EvaluationCreate,
    db: Session = Depends(get_db),
):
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


@router.get("/", response_model=list[EvaluationResponse])
def get_evaluations(db: Session = Depends(get_db)):
    return db.query(Evaluation).all()


@router.get("/{evaluation_id}", response_model=EvaluationResponse)
def get_evaluation(evaluation_id: int, db: Session = Depends(get_db)):
    evaluation = db.get(Evaluation, evaluation_id)

    if not evaluation:
        raise HTTPException(status_code=404, detail="Evaluation not found")

    return evaluation


@router.patch("/{evaluation_id}", response_model=EvaluationResponse)
def update_evaluation(
    evaluation_id: int,
    data: EvaluationUpdate,
    db: Session = Depends(get_db),
):
    evaluation = db.get(Evaluation, evaluation_id)

    if not evaluation:
        raise HTTPException(status_code=404, detail="Evaluation not found")

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(evaluation, key, value)

    db.commit()
    db.refresh(evaluation)

    return evaluation


@router.post(
    "/{evaluation_id}/ai-result",
    response_model=EvaluationResponse,
)
def submit_ai_result(
    evaluation_id: int,
    data: EvaluationAIResult,
    db: Session = Depends(get_db),
):
    evaluation = db.get(Evaluation, evaluation_id)

    if not evaluation:
        raise HTTPException(status_code=404, detail="Evaluation not found")

    evaluation.ai_score = data.ai_score
    evaluation.ai_reasoning = data.ai_reasoning
    evaluation.status = "scored"

    from datetime import datetime, timezone
    evaluation.completed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(evaluation)

    return evaluation


@router.post(
    "/{evaluation_id}/mark-failed",
    response_model=EvaluationResponse,
)
def mark_evaluation_failed(
    evaluation_id: int,
    error_message: str,
    db: Session = Depends(get_db),
):
    evaluation = db.get(Evaluation, evaluation_id)

    if not evaluation:
        raise HTTPException(status_code=404, detail="Evaluation not found")

    evaluation.status = "failed"
    evaluation.error_message = error_message

    from datetime import datetime, timezone
    evaluation.completed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(evaluation)

    return evaluation
