import time
import uuid
from datetime import datetime, timezone
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.logging import logger
from app.core.exceptions import register_exception_handlers
from app.database import engine, Base
from app.api.router import api_v1_router

# Initialize FastAPI App (Requirement 21: disable public docs in production)
app = FastAPI(
    title="EduPredict API",
    description=(
        "EduPredict: Student Performance Intelligence & Early Intervention Platform.\n\n"
        "An institutional academic technology platform that predicts student academic performance, "
        "identifies at-risk trajectories early, explains contributing factors via SHAP/attribution, "
        "recommends evidence-based interventions, and tracks longitudinal outcomes."
    ),
    version="1.0.0",
    docs_url=None if settings.is_production else "/docs",
    redoc_url=None if settings.is_production else "/redoc",
    openapi_url=None if settings.is_production else "/openapi.json"
)

# Register Exception Handlers
register_exception_handlers(app)

# Configure Restricted CORS (Requirement 19: explicit origins, never wildcard with credentials)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization", "X-CSRF-Token", "X-Request-ID", "Accept"],
    max_age=3600
)

# Request Correlation ID & Security Headers Middleware (Requirements 20, 115)
@app.middleware("http")
async def security_and_observability_middleware(request: Request, call_next):
    # 1. Extract or generate Request Correlation ID (Requirement 115)
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    request.state.request_id = request_id

    start_time = time.time()
    response: Response = await call_next(request)
    duration = time.time() - start_time

    # 2. Performance and correlation headers
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Process-Time"] = f"{duration:.4f}s"
    response.headers["X-Platform"] = "EduPredict-Academic-Intelligence"

    # 3. Security Headers (Requirement 20)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), camera=(), microphone=()"

    if settings.is_production:
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains; preload"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data:; connect-src 'self'; frame-ancestors 'none';"
        )

    # 4. Structured operational log (Requirement 115)
    if not request.url.path.startswith("/health"):
        logger.info(
            f"[{request.method}] {request.url.path} -> Status: {response.status_code} "
            f"(Duration: {duration:.4f}s, Request-ID: {request_id})"
        )

    return response

# Mount v1 Router
app.include_router(api_v1_router)

# Health & Observability Endpoints (Requirements 92, 93)
@app.get("/health", tags=["Observability"])
def liveness_probe():
    """
    Liveness probe: verifies that the application process is running and accepting HTTP requests.
    Independent of database status (Requirement 92).
    """
    return {
        "status": "healthy",
        "app_name": settings.APP_NAME,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

@app.get("/ready", tags=["Observability"])
def readiness_probe():
    """
    Readiness probe: validates database connectivity and ML inference readiness.
    Does NOT leak internal exception traces or sensitive connection strings (Requirement 93).
    """
    from sqlalchemy import text
    from ml.inference.predictor import predictor

    db_ready = False
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
            db_ready = True
    except Exception as db_err:
        logger.error(f"[READINESS ERROR] Database health check failed: {db_err}")
        db_ready = False

    ml_ready = (predictor.reg_model is not None)
    is_ready = db_ready and ml_ready

    status_code = 200 if is_ready else 503
    return JSONResponse(
        status_code=status_code,
        content={
            "status": "ready" if is_ready else "not_ready",
            "database": "operational" if db_ready else "unavailable",
            "ml_engine": "operational" if ml_ready else "degraded",
            "active_bundle": predictor.active_bundle_version,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=settings.HOST, port=settings.PORT, reload=settings.DEBUG)
