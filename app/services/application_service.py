import hashlib
import os
import secrets
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.model.application import Application
from app.model.answer import Answer
from app.model.candidate import Candidate
from app.model.question import Question
from app.model.role import Role
from app.schemas import (
    ApplicationCreate,
    ApplicationUpdate,
    ApplicationLinkResponse,
    CandidateSessionResponse,
    CandidateQuestionResponse,
)


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def generate_application_link(
    db: Session,
    data: ApplicationCreate,
) -> ApplicationLinkResponse:
    candidate = db.get(Candidate, data.candidate_id)
    role = db.get(Role, data.role_id)

    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    if not role:
        raise HTTPException(status_code=404, detail="Role not found")

    if not role.is_active:
        raise HTTPException(status_code=400, detail="Role is inactive")

    token = secrets.token_urlsafe(32)
    token_hash = hash_token(token)

    application = Application(
        candidate_id=data.candidate_id,
        role_id=data.role_id,
        access_token_hash=token_hash,
        invitation_generated_at=datetime.now(timezone.utc),
        status="not_started",
        current_question=1,
    )

    db.add(application)
    db.commit()
    db.refresh(application)

    frontend_url = os.getenv(
        "FRONTEND_URL",
        "http://localhost:3000",
    ).rstrip("/")

    candidate_url = f"{frontend_url}/candidate/{token}"

    return ApplicationLinkResponse(
        application_id=application.id,
        candidate_name=candidate.full_name,
        role_title=role.title,
        candidate_url=candidate_url,
        status=application.status,
    )


def get_applications(db: Session) -> list[Application]:
    return db.query(Application).all()


def get_application(db: Session, application_id: int) -> Application:
    application = db.get(Application, application_id)

    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    return application


def update_application(
    db: Session,
    application_id: int,
    data: ApplicationUpdate,
) -> Application:
    application = db.get(Application, application_id)

    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(application, key, value)

    db.commit()
    db.refresh(application)

    return application


# ---------------------------------------------------------------------------
# Candidate session helpers
# ---------------------------------------------------------------------------

def _get_application_by_token(db: Session, token: str) -> Application:
    """Resolve a plain token to its Application row, or raise 404."""
    application = db.query(Application).filter(
        Application.access_token_hash == hash_token(token)
    ).first()

    if not application:
        raise HTTPException(status_code=404, detail="Invalid or expired invitation link")

    return application


def _build_session_response(
    db: Session,
    application: Application,
) -> CandidateSessionResponse:
    """Assemble the full candidate session payload (questions + answered flags)."""
    candidate = db.get(Candidate, application.candidate_id)
    role = db.get(Role, application.role_id)

    questions = (
        db.query(Question)
        .filter(Question.role_id == application.role_id)
        .order_by(Question.question_number)
        .all()
    )

    # Collect question_ids the candidate already answered
    answered_ids = {
        row.question_id
        for row in db.query(Answer.question_id).filter(
            Answer.application_id == application.id
        ).all()
    }

    return CandidateSessionResponse(
        application_id=application.id,
        candidate_name=candidate.full_name if candidate else "",
        role_title=role.title if role else "",
        status=application.status,
        started_at=application.started_at,
        current_question=application.current_question,
        questions=[
            CandidateQuestionResponse(
                question_id=q.id,
                question_number=q.question_number,
                question_text=q.question_text,
                answered=q.id in answered_ids,
            )
            for q in questions
        ],
    )


def get_candidate_session(db: Session, token: str) -> CandidateSessionResponse:
    """GET /applications/candidate/{token}
    Called when the candidate page loads. Read-only — does not change status.
    """
    application = _get_application_by_token(db, token)
    return _build_session_response(db, application)


def start_application(db: Session, token: str) -> CandidateSessionResponse:
    """POST /applications/candidate/{token}/start
    Called when the candidate clicks 'Start to Answer the Question'.
    - Flips status  not_started -> in_progress and records started_at.
    - If already in_progress or completed, returns the session as-is (idempotent).
    """
    application = _get_application_by_token(db, token)

    if application.status == "completed":
        raise HTTPException(
            status_code=400,
            detail="This application has already been completed.",
        )

    if application.status == "not_started":
        application.status = "in_progress"
        application.started_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(application)

    return _build_session_response(db, application)