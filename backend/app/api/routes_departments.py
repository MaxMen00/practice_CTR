from typing import Annotated

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.api.pagination import pagination_params
from app.core.database import get_db
from app.repositories.data_repository import (
    DepartmentRepository,
    to_department_schema,
)
from app.schemas.department_schema import DepartmentSchema
from app.schemas.common_schema import UploadResultSchema
from app.schemas.pagination_schema import PaginatedResponse, build_paginated_response
from app.services.data_loader_service import DataLoaderService

router = APIRouter(prefix="/api/departments", tags=["Departments"])


@router.get("", response_model=PaginatedResponse[DepartmentSchema])
def list_departments(
    db: Session = Depends(get_db),
    pagination: Annotated[tuple[int, int], Depends(pagination_params)] = (1, 20),
) -> PaginatedResponse[DepartmentSchema]:
    page, page_size = pagination
    repo = DepartmentRepository(db)
    items, total = repo.list_page(page, page_size)
    return build_paginated_response(
        [to_department_schema(item) for item in items],
        total,
        page,
        page_size,
    )


@router.post("/upload", response_model=UploadResultSchema)
async def upload_departments(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> UploadResultSchema:
    content = await file.read()
    service = DataLoaderService(db)
    return service.upload_departments(content)
