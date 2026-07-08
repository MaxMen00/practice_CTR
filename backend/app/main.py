from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import SQLAlchemyError

from app.api.routes_anomalies import router as anomalies_router
from app.api.routes_cases import router as cases_router
from app.api.routes_costs import router as costs_router
from app.api.routes_dashboard import router as dashboard_router
from app.api.routes_departments import router as departments_router
from app.api.routes_employees import router as employees_router
from app.api.routes_operations import router as operations_router
from app.api.routes_reports import router as reports_router
from app.core.config import settings
from app.core.database import Base, check_database_connection, engine
from app import models  # noqa: F401


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Web system for calculating and analyzing operation costs "
        "based on employee labor and department rates."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(departments_router)
app.include_router(employees_router)
app.include_router(operations_router)
app.include_router(cases_router)
app.include_router(costs_router)
app.include_router(anomalies_router)
app.include_router(reports_router)
app.include_router(dashboard_router)


@app.get("/api/health", tags=["Health"])
def health_check() -> dict:
    db_status = "disconnected"
    try:
        check_database_connection()
        db_status = "connected"
    except SQLAlchemyError:
        db_status = "disconnected"

    return {
        "status": "ok",
        "service": settings.app_name,
        "version": settings.app_version,
        "database": db_status,
    }
