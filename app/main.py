from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse

from app.schemas.common import ok

from app.config import get_settings
from app.core.logging import setup_logging
from app.core.middleware import RequestContextMiddleware, add_exception_handlers
from app.api.v1.health import router as health_router
from app.api.v1.analytics import router as analytics_router

settings = get_settings()
setup_logging(settings.log_level)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting %s (%s)", settings.app_name, settings.app_env)
    yield
    logger.info("Shutting down %s", settings.app_name)


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    openapi_url="/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
    default_response_class=ORJSONResponse,
    lifespan=lifespan,
)

app.add_middleware(RequestContextMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

add_exception_handlers(app)


@app.get("/", tags=["Root"])
def root():
    return ok(
        "HealthPulse AI Backend is running",
        data={
            "service": settings.app_name,
            "environment": settings.app_env,
            "docs": "/docs",
            "openapi": "/openapi.json",
            "health": "/api/v1/health",
        },
    )


app.include_router(health_router)
app.include_router(health_router, prefix=settings.api_v1_prefix)
app.include_router(analytics_router, prefix=settings.api_v1_prefix)
