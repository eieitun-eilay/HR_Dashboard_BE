from fastapi import FastAPI

from app.api.routes import (
    tasks,
    role,
    candidate,
    question,
    application,
    answer,
    evaluation,
)
from app.db.database import engine
from app.model import Base

# Ensure all database tables exist on startup
Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(
    tasks.router,
    prefix="/api/v1",
)
app.include_router(role.router, prefix="/api/v1", tags=["Roles"])
app.include_router(candidate.router, prefix="/api/v1", tags=["Candidates"])
app.include_router(question.router, prefix="/api/v1")
app.include_router(application.router, prefix="/api/v1")
app.include_router(answer.router, prefix="/api/v1")
app.include_router(evaluation.router, prefix="/api/v1")


@app.get("/")
def read_root():
    return {"message": "Hello from FastAPI!"}