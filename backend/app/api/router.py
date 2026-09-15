from fastapi import APIRouter

from app.api.v1.auth import router as auth_router
from app.api.v1.students import router as students_router
from app.api.v1.faculty import router as faculty_router
from app.api.v1.predictions import router as predictions_router
from app.api.v1.simulator import router as simulator_router
from app.api.v1.interventions import router as interventions_router
from app.api.v1.imports import router as imports_router
from app.api.v1.analytics import router as analytics_router
from app.api.v1.models import router as models_router
from app.api.v1.audit import router as audit_router
from app.api.v1.notifications import router as notifications_router

api_v1_router = APIRouter(prefix="/api/v1")

api_v1_router.include_router(auth_router)
api_v1_router.include_router(students_router)
api_v1_router.include_router(faculty_router)
api_v1_router.include_router(predictions_router)
api_v1_router.include_router(simulator_router)
api_v1_router.include_router(interventions_router)
api_v1_router.include_router(imports_router)
api_v1_router.include_router(analytics_router)
api_v1_router.include_router(models_router)
api_v1_router.include_router(audit_router)
api_v1_router.include_router(notifications_router)
