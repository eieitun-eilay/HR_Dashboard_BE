# TaloTrace – HR Interview Backend

FastAPI backend for structured candidate interviews: create roles, invite candidates, collect answers, and score them.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install fastapi uvicorn sqlalchemy pydantic
```

No `.env` required – SQLite (`talotrace.db`) is created on first start.

## Run

```bash
uvicorn app.main:app --reload
```

Swagger docs at http://127.0.0.1:8000/docs.

## Test

```bash
pytest
```

---

## Architecture (one-pager)

### Data Model

| Table | Key fields | Relationship |
|---|---|---|
| **Role** | title, is_active | 1-N Questions, N-M Candidates (via candidate_roles) |
| **Candidate** | full_name, email | 1-N Applications |
| **Question** | role_id, question_number, question_text, grading_guide | belongs to Role |
| **Application** | candidate_id, role_id, access_token_hash, status | links Candidate ↔ Role |
| **Answer** | application_id, question_id, text_content | unique per (application, question) |
| **Evaluation** | answer_id, ai_score, final_score, status | 1-1 with Answer |

Application status lifecycle: `not_started → in_progress → completed`
Evaluation status lifecycle: `queued → scored | failed | needs_person`

### API Endpoints (prefix `/api/v1`)

| Verb | Path | Purpose |
|---|---|---|
| POST | `/role/` | Create role |
| GET | `/role/` | List roles |
| PATCH | `/role/{id}` | Update role |
| DELETE | `/role/{id}` | Delete role |
| POST | `/candidates/` | Create candidate |
| GET | `/candidates/` | List candidates |
| PATCH | `/candidates/{id}` | Update candidate |
| DELETE | `/candidates/{id}` | Delete candidate |
| POST | `/questions/` | Create question |
| GET | `/questions/` | List questions (filter by `role_id`) |
| PATCH | `/questions/{id}` | Update question |
| DELETE | `/questions/{id}` | Delete question |
| POST | `/applications/generate-link` | Create application + invitation token |
| GET | `/applications/candidate/{token}` | Get candidate session (questions, progress) |
| POST | `/applications/candidate/{token}/start` | Flip status to in_progress |
| POST | `/answers/candidate/{token}` | Submit an answer |
| GET | `/answers/application/{id}` | List answers for an application |
| POST | `/evaluations/` | Queue an evaluation for an answer |
| POST | `/evaluations/{id}/ai-result` | Record AI score (1-4) |
| POST | `/evaluations/{id}/mark-failed` | Mark evaluation failed |
| PATCH | `/evaluations/{id}` | Override final_score / status |

### Answer → Score Flow

```
Candidate opens /applications/candidate/{token}
        ↓
Submits answer  →  POST /answers/candidate/{token}
        ↓
Answer row persisted (status → in_progress)
        ↓
Evaluation queued → POST /evaluations/  (status = "queued")
        ↓
External AI service scores it
        ↓
POST /evaluations/{id}/ai-result  (status → "scored", ai_score 1-4)
        ↓
(Optional) HR reviewer PATCH /evaluations/{id} to override final_score
```

### What I Chose NOT to Build

- **Authentication / authorisation** – no JWT or session layer; assumes a trusted internal network.
- **AI scoring worker** – endpoints accept scores; the actual LLM call is delegated to an external service.
- **Email / SMS invitations** – token URL is returned; delivery is out of scope.
- **Frontend** – API only; Swagger UI is the dev-time client.
- **Async task queue (Celery, etc.)** – evaluation is synchronous for simplicity.
- **Migrations (Alembic)** – `create_all` on startup is sufficient at this scale.
