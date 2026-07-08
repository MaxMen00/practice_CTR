from typing import Annotated

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.api.pagination import pagination_params
from app.core.database import get_db
from app.repositories.data_repository import (
    OperationRepository,
    to_operation_schema,
)
from app.schemas.operation_schema import OperationSchema
from app.schemas.common_schema import UploadResultSchema
from app.schemas.pagination_schema import PaginatedResponse, build_paginated_response
from app.services.data_loader_service import DataLoaderService

router = APIRouter(prefix="/api/operations", tags=["Operations"])


@router.get("", response_model=PaginatedResponse[OperationSchema])
def list_operations(
    db: Session = Depends(get_db),
    pagination: Annotated[tuple[int, int], Depends(pagination_params)] = (1, 20),
) -> PaginatedResponse[OperationSchema]:
    page, page_size = pagination
    repo = OperationRepository(db)
    items, total = repo.list_page(page, page_size)
    return build_paginated_response(
        [to_operation_schema(item) for item in items],
        total,
        page,
        page_size,
    )


@router.post("/upload", response_model=UploadResultSchema)
async def upload_operations(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> UploadResultSchema:
    content = await file.read()
    service = DataLoaderService(db)
    return service.upload_operations(content)
