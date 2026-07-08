from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.pagination import pagination_params
from app.core.database import get_db
from app.schemas.anomaly_schema import (
    AnomalyDetailSchema,
    AnomalyDetectResultSchema,
    AnomalySchema,
)
from app.schemas.pagination_schema import PaginatedResponse, build_paginated_response
from app.services.anomaly_detection_service import AnomalyDetectionService

router = APIRouter(prefix="/api/anomalies", tags=["Anomalies"])


@router.post("/detect", response_model=AnomalyDetectResultSchema)
def detect_anomalies(db: Session = Depends(get_db)) -> AnomalyDetectResultSchema:
    service = AnomalyDetectionService(db)
    return service.detect_anomalies()


@router.get("", response_model=PaginatedResponse[AnomalySchema])
def list_anomalies(
    db: Session = Depends(get_db),
    pagination: Annotated[tuple[int, int], Depends(pagination_params)] = (1, 20),
) -> PaginatedResponse[AnomalySchema]:
    page, page_size = pagination
    service = AnomalyDetectionService(db)
    items, total = service.list_anomalies(page, page_size)
    return build_paginated_response(items, total, page, page_size)


@router.get("/{case_id}", response_model=AnomalyDetailSchema)
def get_anomaly_detail(
    case_id: str,
    db: Session = Depends(get_db),
) -> AnomalyDetailSchema:
    service = AnomalyDetectionService(db)
    detail = service.get_anomaly_detail(case_id)
    if not detail:
        raise HTTPException(status_code=404, detail="Anomaly not found")
    return detail
