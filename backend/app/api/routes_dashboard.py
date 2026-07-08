from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.common_schema import (
    SampleGenerateRequestSchema,
    SampleGenerateResultSchema,
)
from app.schemas.dashboard_schema import DashboardChartsSchema, DashboardSummarySchema
from app.services.dashboard_analytics_service import DashboardAnalyticsService
from app.services.sample_data_service import SampleDataService

router = APIRouter(prefix="/api", tags=["Dashboard & Sample Data"])


@router.post("/sample/generate", response_model=SampleGenerateResultSchema)
def generate_sample_data(
    params: SampleGenerateRequestSchema | None = None,
    db: Session = Depends(get_db),
) -> SampleGenerateResultSchema:
    request = params or SampleGenerateRequestSchema()
    service = SampleDataService(db)
    return service.generate(request)


@router.get("/dashboard/summary", response_model=DashboardSummarySchema)
def dashboard_summary(db: Session = Depends(get_db)) -> DashboardSummarySchema:
    service = DashboardAnalyticsService(db)
    return service.get_summary()


@router.get("/dashboard/charts", response_model=DashboardChartsSchema)
def dashboard_charts(db: Session = Depends(get_db)) -> DashboardChartsSchema:
    service = DashboardAnalyticsService(db)
    return service.get_charts()
