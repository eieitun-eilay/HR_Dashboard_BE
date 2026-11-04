from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.model.question import Question
from app.model.role import Role
from app.schemas import QuestionCreate, QuestionUpdate, QuestionResponse

router = APIRouter(prefix="/questions", tags=["Questions"])


@router.post("/", response_model=QuestionResponse, status_code=status.HTTP_201_CREATED)
def create_question(data: QuestionCreate, db: Session = Depends(get_db)):
    role = db.get(Role, data.role_id)

    if not role:
        raise HTTPException(status_code=404, detail="Role not found")

    existing = db.query(Question).filter(
        Question.role_id == data.role_id,
        Question.question_number == data.question_number,
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Question number already exists for this role",
        )

    question = Question(**data.model_dump())
    db.add(question)
    db.commit()
    db.refresh(question)

    return question


@router.get("/", response_model=list[QuestionResponse])
def get_questions(
    role_id: int | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(Question)

    if role_id is not None:
        query = query.filter(Question.role_id == role_id)

    return query.order_by(Question.question_number).all()


@router.get("/{question_id}", response_model=QuestionResponse)
def get_question(question_id: int, db: Session = Depends(get_db)):
    question = db.get(Question, question_id)

    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    return question


@router.patch("/{question_id}", response_model=QuestionResponse)
def update_question(
    question_id: int,
    data: QuestionUpdate,
    db: Session = Depends(get_db),
):
    question = db.get(Question, question_id)

    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    updates = data.model_dump(exclude_unset=True)

    role_id = updates.get("role_id", question.role_id)
    question_number = updates.get(
        "question_number",
        question.question_number,
    )

    if "role_id" in updates and not db.get(Role, role_id):
        raise HTTPException(status_code=404, detail="Role not found")

    duplicate = db.query(Question).filter(
        Question.role_id == role_id,
        Question.question_number == question_number,
        Question.id != question_id,
    ).first()

    if duplicate:
        raise HTTPException(status_code=409, detail="Question number already exists")

    for key, value in updates.items():
        setattr(question, key, value)

    db.commit()
    db.refresh(question)

    return question


@router.delete("/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_question(question_id: int, db: Session = Depends(get_db)):
    question = db.get(Question, question_id)

    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    db.delete(question)
    db.commit()