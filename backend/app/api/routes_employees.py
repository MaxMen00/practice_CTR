from typing import Annotated

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.api.pagination import pagination_params
from app.core.database import get_db
from app.repositories.data_repository import (
    EmployeeRepository,
    to_employee_schema,
)
from app.schemas.employee_schema import EmployeeSchema
from app.schemas.common_schema import UploadResultSchema
from app.schemas.pagination_schema import PaginatedResponse, build_paginated_response
from app.services.data_loader_service import DataLoaderService

router = APIRouter(prefix="/api/employees", tags=["Employees"])


@router.get("", response_model=PaginatedResponse[EmployeeSchema])
def list_employees(
    db: Session = Depends(get_db),
    pagination: Annotated[tuple[int, int], Depends(pagination_params)] = (1, 20),
) -> PaginatedResponse[EmployeeSchema]:
    page, page_size = pagination
    repo = EmployeeRepository(db)
    items, total = repo.list_page(page, page_size)
    return build_paginated_response(
        [to_employee_schema(item) for item in items],
        total,
        page,
        page_size,
    )


@router.post("/upload", response_model=UploadResultSchema)
async def upload_employees(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> UploadResultSchema:
    content = await file.read()
    service = DataLoaderService(db)
    return service.upload_employees(content)
