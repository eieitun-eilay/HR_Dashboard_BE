from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.model.application import Application
from app.schemas import (
    ApplicationCreate,
    ApplicationUpdate,
    ApplicationResponse,
    ApplicationLinkResponse,
    CandidateSessionResponse,
)
from app.services.application_service import (
    generate_application_link as svc_generate_link,
    get_candidate_session as svc_get_session,
    start_application as svc_start,
)

router = APIRouter(prefix="/applications", tags=["Applications"])


@router.post(
    "/generate-link",
    response_model=ApplicationLinkResponse,
    status_code=status.HTTP_201_CREATED,
)
def generate_application_link(
    data: ApplicationCreate,
    db: Session = Depends(get_db),
):
    return svc_generate_link(db, data)


# ---------------------------------------------------------------------------
# Candidate-facing routes  (must be defined BEFORE /{application_id} routes)
# ---------------------------------------------------------------------------

@router.get(
    "/candidate/{token}",
    response_model=CandidateSessionResponse,
)
def get_candidate_session(token: str, db: Session = Depends(get_db)):
    """Page load: validate token and return application status + questions."""
    return svc_get_session(db, token)


@router.post(
    "/candidate/{token}/start",
    response_model=CandidateSessionResponse,
)
def start_candidate_session(token: str, db: Session = Depends(get_db)):
    """Candidate clicks 'Start to Answer the Question'.
    Flips status not_started -> in_progress, records started_at, returns questions.
    Safe to call multiple times (idempotent when already in_progress).
    """
    return svc_start(db, token)


@router.get("/", response_model=list[ApplicationResponse])
def get_applications(db: Session = Depends(get_db)):
    return db.query(Application).all()


@router.get("/{application_id}", response_model=ApplicationResponse)
def get_application(application_id: int, db: Session = Depends(get_db)):
    application = db.get(Application, application_id)

    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    return application


@router.patch("/{application_id}", response_model=ApplicationResponse)
def update_application(
    application_id: int,
    data: ApplicationUpdate,
    db: Session = Depends(get_db),
):
    application = db.get(Application, application_id)

    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(application, key, value)

    db.commit()
    db.refresh(application)

    return application