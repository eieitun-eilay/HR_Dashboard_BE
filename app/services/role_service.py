from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.model.role import Role
from app.schemas import RoleCreate, RoleUpdate


def create_role(db: Session, data: RoleCreate) -> Role:
    existing = db.query(Role).filter(Role.title == data.title).first()

    if existing:
        raise HTTPException(status_code=409, detail="Role already exists")

    role = Role(**data.model_dump())
    db.add(role)
    db.commit()
    db.refresh(role)

    return role


def get_roles(db: Session) -> list[Role]:
    return db.query(Role).all()


def get_role(db: Session, role_id: int) -> Role:
    role = db.get(Role, role_id)

    if not role:
        raise HTTPException(status_code=404, detail="Role not found")

    return role


def update_role(db: Session, role_id: int, data: RoleUpdate) -> Role:
    role = db.get(Role, role_id)

    if not role:
        raise HTTPException(status_code=404, detail="Role not found")

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(role, key, value)

    db.commit()
    db.refresh(role)

    return role


def delete_role(db: Session, role_id: int) -> None:
    role = db.get(Role, role_id)

    if not role:
        raise HTTPException(status_code=404, detail="Role not found")

    db.delete(role)
    db.commit()