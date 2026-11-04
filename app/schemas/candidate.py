from pydantic import BaseModel, ConfigDict, Field


class CandidateCreate(BaseModel):
    full_name: str
    email: str | None = None
    phone: str | None = None
    role_ids: list[int] = Field(default_factory=list)


class CandidateUpdate(BaseModel):
    full_name: str | None = None
    email: str | None = None
    phone: str | None = None
    role_ids: list[int] | None = None


class CandidateRoleInfo(BaseModel):
    id: int
    title: str

    model_config = ConfigDict(from_attributes=True)


class CandidateResponse(BaseModel):
    id: int
    full_name: str
    email: str | None
    phone: str | None
    roles: list[CandidateRoleInfo] = Field(
        default_factory=list
    )

    model_config = ConfigDict(from_attributes=True)
