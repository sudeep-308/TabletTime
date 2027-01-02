# TabletTime Backend (FastAPI)

Implements **Features 2–5**:
- **Feature 2:** Role-Based User Management (`sender` / `receiver`)
- **Feature 3:** Secure User Authentication with JWT, bcrypt hashing, revocable logout, and password reset
- **Feature 4:** Family Connection & Single-Use Invitation Code System
- **Feature 5:** Medicine Management System (with strict family-connection authorization)

## Local Setup

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate      # Windows
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```

Interactive API docs will be available at `http://127.0.0.1:8000/docs`.

## Run Tests

```bash
pytest -v
```
