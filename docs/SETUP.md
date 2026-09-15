# EduPredict Setup & Installation Guide

This guide details instructions for setting up **EduPredict** locally for development or testing on Windows, macOS, or Linux.

---

## 1. Prerequisites

- **Python**: 3.11 or 3.12 (Recommended)
- **Node.js**: 18.x or 20.x (Recommended: Node 20 LTS)
- **npm**: 9.x or 10.x
- **Git**

*(Optional for containerized deployments: Docker & Docker Compose)*

---

## 2. Quick Setup (Automated via Scripts)

### On Windows
```cmd
# 1. Clone repository and navigate to root
cd "i:\student perfrmance prdiction sys"

# 2. Set up Python virtual environment
python -m venv .venv
call .venv\Scripts\activate
pip install -r backend\requirements.txt

# 3. Train ML models & create artifacts
scripts\train_models.bat

# 4. Seed database with realistic institutional cohort
scripts\seed_db.bat

# 5. Install frontend dependencies
cd frontend
npm install
cd ..

# 6. Start Backend (in terminal 1)
scripts\start_backend.bat

# 7. Start Frontend (in terminal 2)
scripts\start_frontend.bat
```

### On macOS / Linux
```bash
# 1. Set up Python virtual environment
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt

# 2. Train ML models & create artifacts
chmod +x scripts/*.sh
./scripts/train_models.sh

# 3. Seed database
./scripts/seed_db.sh

# 4. Install frontend dependencies
cd frontend && npm install && cd ..

# 5. Start servers
./scripts/start_backend.sh    # in terminal 1
./scripts/start_frontend.sh   # in terminal 2
```

---

## 3. Environment Configuration

Copy the example environment template:
```bash
cp .env.example .env
```

Key environment variables:
| Variable | Default Value | Description |
| :--- | :--- | :--- |
| `APP_NAME` | `EduPredict` | Application brand name |
| `ENVIRONMENT` | `development` | Runtime mode (`development`, `staging`, `production`) |
| `DEBUG` | `true` | Enable debug logs & reloaders |
| `DATABASE_URL` | `sqlite:///./edupredict.db` | SQLAlchemy connection URI (SQLite or PostgreSQL) |
| `SECRET_KEY` | *(Random 32-char hex)* | Cryptographic secret for signing JWTs |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `120` | Bearer token validity duration |
| `CORS_ORIGINS` | `["http://localhost:3000"]` | Authorized frontend origins |
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` | Backend base URL for Next.js client calls |

---

## 4. Default Demonstration Accounts

EduPredict ships with 3 pre-seeded accounts corresponding to the primary institutional personas:

| Role | Email | Password | Persona & Focus |
| :--- | :--- | :--- | :--- |
| **Student** | `student@edupredict.edu` | `StudentPass123!` | Sarah Jenkins (`CS-2024-042`). Demonstrates declining attendance, mid-term grade drop, and counterfactual simulation. |
| **Faculty** | `faculty@edupredict.edu` | `FacultyPass123!` | Dr. Marcus Vance. Demonstrates cohort analytics, at-risk filters, and 1-click intervention dispatch. |
| **Administrator** | `admin@edupredict.edu` | `AdminPass123!` | Institutional Admin. Demonstrates model performance telemetry, drift tracking, and audit trails. |

*Quick-Fill buttons are available directly on the login page (`/login`) for convenience.*

---

## 5. Verification & Running Tests

To verify that both backend API controllers and ML pipelines are working properly:
```bash
pytest -v tests/
```
Or use the provided script:
```bash
scripts\run_tests.bat    # Windows
./scripts/run_tests.sh   # Linux/macOS
```
