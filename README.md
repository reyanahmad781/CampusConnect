# CampusConnect: College Management and Complaint System

React + Tailwind CSS, FastAPI, SQLite.

## Features
- **Student:** register, log in, submit complaints with a photo, track status and history
- **Admin:** view all complaints, assign or reassign, reject, view analytics
- **Staff:** view assigned complaints, start work, resolve with a note
- JWT login, PBKDF2 password hashing, role checks on the server, private image access

## Setup
Needs Python 3.10+ and Node 18+.

**Terminal 1 (backend)**
```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python seed.py
uvicorn app.main:app --reload
```

**Terminal 2 (frontend)**
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173. API docs are at http://localhost:8000/docs.

## Demo accounts (password `Campus@123`)
admin@campus.edu, ravi@campus.edu, neha@campus.edu. Students register in the app.

Set `SEED_PASSWORD` before seeding to choose another password. Set `SECRET_KEY`
(a long random string) so logins survive backend restarts.

## Structure
```
backend/app/    main, database, models, schemas, security, routes/
frontend/src/   App, api, components/
```

## Database
- `users` 1 to many `complaints` (as student, and as assigned staff)
- `complaints` 1 to many `updates` (status history); each update records its user

## Status flow
pending → assigned → in_progress → resolved (admin can reject before work starts)

## Not included yet
Login rate limiting, password reset, adding staff from the UI (edit `seed.py`),
pagination, database migrations, deployment setup.
