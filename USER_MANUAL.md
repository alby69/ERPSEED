# ERPSeed User Manual

## Quick Start

### Docker Installation
```bash
docker-compose up -d --build
# or: docker compose up -d --build
```

Services start:
- Backend: http://localhost:5000
- Frontend: http://localhost:5173
- PostgreSQL: port 5432
- Redis: port 6380

Create first admin:
```bash
docker-compose exec backend python -m backend.cli bootstrap
```
Follow prompts for email/password.
```### Local Installation

#### Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cd ..
```

Create `backend/.env` (or use environment variables):
```dotenv
DATABASE_URL=sqlite:///data.db
JWT_SECRET_KEY=replace-with-a-long-random-secret
SECRET_KEY=replace-with-a-random-flask-secret
FLASK_ENV=development
FLASK_DEBUG=1
PYTHONPATH=..
```

Start:
```bash
python run.py
# or: flask run --host=0.0.0.0 --port=5000
```

Seed initial data (optional):
```bash
PYTHONPATH=. python -m backend.seeds.seed_initial
PYTHONPATH=. python -m backend.seeds.seed_metadata
```

Bootstrap admin:
```bash
PYTHONPATH=. python -m backend.cli bootstrap
```

#### Frontend
```bash
cd frontend
npm install
npm run dev
```
Create `frontend/.env.local` with `VITE_API_URL=http://localhost:5000`.
App: http://localhost:5173.
```