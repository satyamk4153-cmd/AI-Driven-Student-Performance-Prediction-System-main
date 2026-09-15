# EduPredict
### Production-Hardened Student Performance Intelligence & Early Intervention Platform

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110-teal.svg)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Next.js-14_Standalone-black.svg)](https://nextjs.org/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.4-orange.svg)](https://scikit-learn.org/)
[![SHAP](https://img.shields.io/badge/SHAP-Explainable_AI-red.svg)](https://shap.readthedocs.io/)
[![Tests](https://img.shields.io/badge/Tests-28%20Passing%20(100%25)-brightgreen.svg)](https://github.com/)

**EduPredict** is an enterprise-grade academic technology platform engineered for universities and post-secondary institutions. It predicts student academic performance trajectories, identifies at-risk students before final evaluations, provides local SHAP attribution explanations, recommends evidence-based interventions, enables counterfactual what-if simulation, and measures whether interventions improve student retention and grade outcomes.

The platform is designed around strict institutional governance principles: **AI is an advisory instrument for educators, never an autonomous judge.**

---

## 🌟 Key Platform Capabilities

### 1. Dual-Task Machine Learning & Conformal Prediction Intervals
- **Continuous Score Regression**: Standard-scaled **Ridge Regression** ($R^2 = 0.922$, Test MAE $= 2.791$, Test RMSE $= 3.484$) trained with nested 5-fold cross-validation to guarantee zero test leakage.
- **Conformal Residual Quantile Intervals**: Provides split-conformal prediction intervals ($\pm 5.43$ points at $90\%$ target coverage, empirical coverage $87.8\%$) communicating honest uncertainty rather than artificial certainty.
- **Calibrated Risk Classification**: **Gradient Boosting Classifier** calibrated with **Isotonic Regression** (`CalibratedClassifierCV`) achieving $86.3\%$ accuracy, $0.858$ macro-F1, $97.4\%$ high-risk precision, and $0.2231$ multiclass Brier score.
- **Rule/ML Risk Fusion**: Fuses institutional academic policies (e.g. $<65\%$ attendance or $\ge 2$ backlogs triggers automatic HIGH risk) with statistical model predictions.

### 2. Explainable AI & Transparent Attribution
- **Local SHAP Attribution**: Computes exact positive and negative factor contributions for every prediction.
- **Non-Stigmatizing Academic Language**: Translates mathematical attributions into constructive, associative explanations for advisors and students.

### 3. Actionable What-If Counterfactual Simulator
- Allows students and faculty to simulate adjustments (e.g. increasing weekly study hours, submitting pending assignments) and observe projected score shifts and risk tier migrations.
- Guarded against IDOR: students can exclusively simulate their own profiles.

### 4. Full-Lifecycle Intervention Management
- **Baseline Snapshot Tracking**: Automatically captures student's predicted score and risk level at intervention scheduling time.
- **Outcome Quantification**: Compares actual post-intervention scores against baseline projections to compute empirical score deltas and track Boolean `risk_reduced`.

### 5. Enterprise Security & Session Authentication
- **HttpOnly Cookie Sessions**: Raw tokens (32 random bytes) transmitted exclusively in `HttpOnly`, `SameSite=Lax` cookies; only SHA-256 hashes are stored in `user_sessions`.
- **CSRF Double-Submit Protection**: Enforces `X-CSRF-Token` headers matching `edupredict_csrf` cookie on all mutating operations.
- **Centralized IDOR Elimination**: `authorize_student_access` guard ensures faculty can only view their assigned course rosters and students can only access their own records.
- **Append-Only Hash-Chained Audit Ledger**: Cryptographic SHA-256 hash chaining on all audit logs.
- **Production Fail-Fast Validation**: Backend startup is blocked if SQLite, default secrets, `DEBUG=true`, wildcard CORS, or missing model bundles are detected in production.

---

## 👥 Demo Personas & Credentials

EduPredict includes 3 pre-seeded institutional accounts (Quick-Fill buttons available in `DEMO_MODE=true`):

| Role | Institutional Email | Password | Access Scope |
| :--- | :--- | :--- | :--- |
| **Student** | `student@edupredict.edu` | `StudentPass123!` | Self profile (`CS-2024-001`), personal prediction intervals, what-if simulator. |
| **Faculty** | `faculty@edupredict.edu` | `FacultyPass123!` | Assigned course sections, at-risk caseloads, student detail drilldown, 1-click interventions. |
| **Admin** | `admin@edupredict.edu` | `AdminPass123!` | Institutional telemetry, ModelBundle activation with dry-run gates, tamper-evident audit logs. |

---

## 🚀 Quick Start & Execution

### Local Development (Virtual Environment)

#### 1. Backend Setup & Test Suite
```bash
# Set PYTHONPATH to include workspace root and backend
export PYTHONPATH=".;backend"

# Run database migrations
alembic upgrade head

# Run full automated test suite (28 tests)
pytest tests/ -v

# Start FastAPI development server
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

#### 2. Frontend Setup
```bash
cd frontend
npm install
npm run build
npm run start
```

### Production Deployment (Docker Compose)
```bash
# Launch production stack with isolated database network and non-root containers
docker compose -f docker-compose.prod.yml up -d --build

# Run database migrations in container
docker compose -f docker-compose.prod.yml exec backend alembic upgrade head

# Verify liveness and readiness probes
curl -f http://localhost:8000/health
curl -f http://localhost:8000/ready
```

---

## 📚 Technical Documentation Index

- [Architecture & System Design](docs/ARCHITECTURE.md)
- [REST API Specification (v1)](docs/API.md)
- [Database Schema & Migration Lineage](docs/DATABASE.md)
- [Production Deployment Guide](docs/DEPLOYMENT.md)
- [Machine Learning Methodology & Validation](docs/ML_METHODOLOGY.md)
- [Security Architecture & Threat Model](docs/SECURITY.md)
- [Automated Testing & Verification](docs/TESTING.md)
- [Ethical Considerations & Algorithmic Governance](docs/ETHICAL_CONSIDERATIONS.md)
