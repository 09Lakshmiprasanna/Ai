import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1 import (
    admin,
    applications,
    auth,
    analytics,
    documents,
    models,
    notifications,
    predictions,
    programs,
    student_performance,
    students,
    ws,
)
from app.core.config import settings
from app.core.limiter import limiter
from app.core.model_registry import registry
from app.db.database import engine
from app.db.migrations import ensure_schema
from slowapi.errors import RateLimitExceeded

logger = logging.getLogger("admission")


# Apply additive migrations at import time as well as in lifespan: test clients
# and WSGI-style harnesses do not always run lifespan handlers.
ensure_schema()


@asynccontextmanager
async def lifespan(app):
    try:
        registry.load("admission", settings.ADMISSION_MODEL)
    except Exception as exc:
        logger.warning("Could not load admission model: %s", exc)
    yield


app = FastAPI(title=settings.APP_NAME, version=settings.APP_VERSION, lifespan=lifespan)
app.state.limiter = limiter


@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request, exc):
    return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded"})


@app.exception_handler(Exception)
async def generic_error_handler(request: Request, exc: Exception):
    # Do not leak internals to clients; keep the detail in server logs.
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(students.router, prefix="/api/v1/students", tags=["students"])
app.include_router(predictions.router, prefix="/api/v1/predictions", tags=["predictions"])
app.include_router(analytics.router, prefix="/api/v1/analytics", tags=["analytics"])
app.include_router(models.router, prefix="/api/v1/models", tags=["models"])
app.include_router(student_performance.router, prefix="/api/v1/student-performance", tags=["student-performance"])
app.include_router(applications.router, prefix="/api/v1/applications", tags=["applications"])
app.include_router(documents.router, prefix="/api/v1/applications", tags=["documents"])
app.include_router(programs.router, prefix="/api/v1/programs", tags=["programs"])
app.include_router(notifications.router, prefix="/api/v1/notifications", tags=["notifications"])
app.include_router(admin.router, prefix="/api/v1/admin", tags=["admin"])
app.include_router(ws.router, prefix="/api/v1", tags=["realtime"])


@app.get("/api/v1/health")
def health():
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "models": registry.status(),
        "security_warning": (
            "SECRET_KEY is the default placeholder; set a strong secret before deployment."
            if settings.SECRET_KEY == "change-me-in-production-use-secure-key"
            else None
        ),
    }
