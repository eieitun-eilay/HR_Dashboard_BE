from fastapi import HTTPException
from sqlalchemy.orm import Session, selectinload

from app.model.candidate import Candidate
from app.model.role import Role
from app.schemas import CandidateCreate, CandidateUpdate


def _resolve_roles(db: Session, role_ids: list[int]) -> list[Role]:
    unique_ids = set(role_ids)

    if not unique_ids:
        return []

    roles = (
        db.query(Role)
        .filter(
            Role.id.in_(unique_ids),
            Role.is_active.is_(True),
        )
        .all()
    )

    if len(roles) != len(unique_ids):
        raise HTTPException(
            status_code=404,
            detail="One or more roles not found or inactive",
        )

    return roles


def create_candidate(
    db: Session,
    data: CandidateCreate,
) -> Candidate:

    if data.email:
        existing = db.query(Candidate).filter(
            Candidate.email == data.email
        ).first()

        if existing:
            raise HTTPException(
                status_code=409,
                detail="Email already exists"
            )

    roles = _resolve_roles(db, data.role_ids)

    candidate = Candidate(
        full_name=data.full_name,
        email=data.email,
        phone=data.phone,
        roles=roles,
    )

    db.add(candidate)

    try:
        db.commit()
        db.refresh(candidate)
    except Exception:
        db.rollback()
        raise

    return candidate


def get_candidates(db: Session) -> list[Candidate]:
    return (
        db.query(Candidate)
        .options(selectinload(Candidate.roles))
        .all()
    )


def get_candidate(db: Session, candidate_id: int) -> Candidate:
    candidate = (
        db.query(Candidate)
        .options(selectinload(Candidate.roles))
        .filter(Candidate.id == candidate_id)
        .first()
    )

    if not candidate:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found"
        )

    return candidate


def update_candidate(
    db: Session,
    candidate_id: int,
    data: CandidateUpdate,
) -> Candidate:
    candidate = (
        db.query(Candidate)
        .options(selectinload(Candidate.roles))
        .filter(Candidate.id == candidate_id)
        .first()
    )

    if not candidate:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found"
        )

    update_data = data.model_dump(exclude_unset=True)

    email = update_data.get("email")
    if email:
        existing = db.query(Candidate).filter(
            Candidate.email == email,
            Candidate.id != candidate_id,
        ).first()

        if existing:
            raise HTTPException(
                status_code=409,
                detail="Email already exists"
            )

    role_ids = update_data.pop("role_ids", None)

    for field, value in update_data.items():
        setattr(candidate, field, value)

    if role_ids is not None:
        candidate.roles = _resolve_roles(db, role_ids)

    try:
        db.commit()
        db.refresh(candidate)
    except Exception:
        db.rollback()
        raise

    return candidate


def delete_candidate(db: Session, candidate_id: int) -> None:
    candidate = db.get(Candidate, candidate_id)

    if not candidate:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found"
        )

    try:
        db.delete(candidate)
        db.commit()
    except Exception:
        db.rollback()
        raise
