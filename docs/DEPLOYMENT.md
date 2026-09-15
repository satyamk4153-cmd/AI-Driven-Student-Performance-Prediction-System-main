# EduPredict Production Deployment Guide

## 1. Production Architecture Overview

In a production deployment, EduPredict enforces strict security boundaries:
- **Database Network Isolation**: PostgreSQL database container communicates solely via internal bridge network (`edupredict_internal`) without host port bindings.
- **Non-Root Execution**: Backend runs under `edupredict` (UID 10001); Frontend runs under `nextjs` (UID 1001).
- **Fail-Fast Settings**: The backend application refuses to start if `APP_ENV=production` and any of the following conditions exist:
  - `DEBUG=true`
  - `SESSION_SECRET` is default or shorter than 32 bytes
  - `DATABASE_URL` contains `sqlite`
  - `CORS_ALLOWED_ORIGINS` contains `*`
  - The specified `ACTIVE_MODEL_BUNDLE` directory is missing or lacks required artifacts

---

## 2. Environment Configuration

Create `/etc/edupredict/.env` (or project `.env`) with secure values:

```env
APP_NAME=EduPredict
APP_ENV=production
DEBUG=false

# Database Configuration
POSTGRES_USER=edupredict_admin
POSTGRES_PASSWORD=UseAStrongRandomPasswordHere_32Chars!
POSTGRES_DB=edupredict
DATABASE_URL=postgresql://edupredict_admin:UseAStrongRandomPasswordHere_32Chars!@db:5432/edupredict

# Authentication & Session Security
SESSION_SECRET=a_cryptographically_secure_random_hex_key_at_least_32_bytes_long
SESSION_EXPIRE_MINUTES=120
SESSION_COOKIE_SECURE=true
SESSION_COOKIE_SAMESITE=lax

# Institutional Access Controls
CORS_ALLOWED_ORIGINS=https://edupredict.university.edu
RATE_LIMIT_ENABLED=true
DEMO_MODE=false

# Active Model Bundle
ACTIVE_MODEL_BUNDLE=bundle_v1.0.0
```

---

## 3. Docker Compose Production Deployment

Deploy the multi-tier isolated stack using `docker-compose.prod.yml`:

```bash
# 1. Build hardened images
docker compose -f docker-compose.prod.yml build

# 2. Start services in background
docker compose -f docker-compose.prod.yml up -d

# 3. Apply database migrations
docker compose -f docker-compose.prod.yml exec backend alembic upgrade head

# 4. Verify system health and readiness probes
curl -f http://localhost:8000/health
curl -f http://localhost:8000/ready
```

---

## 4. Observability & Health Probes

### Liveness Probe (`GET /health`)
- **Purpose**: Verifies that the FastAPI process is responsive.
- **Dependency**: Independent of database and storage.
- **Return**: `{"status": "healthy", "timestamp": "..."}` with HTTP 200.

### Readiness Probe (`GET /ready`)
- **Purpose**: Verifies database connectivity and ML inference engine readiness.
- **Security**: Never leaks internal exception traces or credentials.
- **Return**: HTTP 200 when ready; HTTP 503 when database or ML engine is degraded.
