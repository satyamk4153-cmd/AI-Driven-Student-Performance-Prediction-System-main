# Stage 1: Build dependencies and wheels
FROM python:3.12-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /install

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt /install/requirements.txt
RUN pip install --no-cache-dir --prefix=/install/prefix -r requirements.txt

# Stage 2: Hardened non-root runtime container (Requirement 88)
FROM python:3.12-slim AS runner

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/backend:/app

WORKDIR /app

# Install minimal runtime dependencies (curl for container healthcheck)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy installed Python packages from builder
COPY --from=builder /install/prefix /usr/local

# Create non-privileged system user & group
RUN groupadd -g 10001 edupredict && \
    useradd -u 10001 -g edupredict -s /bin/bash -m edupredict

# Copy application and ML components with proper ownership
COPY --chown=edupredict:edupredict backend/ /app/backend/
COPY --chown=edupredict:edupredict ml/ /app/ml/
COPY --chown=edupredict:edupredict database/ /app/database/
COPY --chown=edupredict:edupredict alembic.ini /app/alembic.ini

# Switch to non-root user
USER edupredict

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
