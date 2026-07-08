from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.pagination import pagination_params
from app.core.database import get_db
from app.repositories.data_repository import (
    CaseRepository,
    to_case_schema,
)
from app.schemas.case_schema import CaseSchema
from app.schemas.pagination_schema import PaginatedResponse, build_paginated_response

router = APIRouter(prefix="/api/cases", tags=["Cases"])


@router.get("", response_model=PaginatedResponse[CaseSchema])
def list_cases(
    db: Session = Depends(get_db),
    pagination: Annotated[tuple[int, int], Depends(pagination_params)] = (1, 20),
) -> PaginatedResponse[CaseSchema]:
    page, page_size = pagination
    repo = CaseRepository(db)
    items, total = repo.list_page(page, page_size)
    return build_paginated_response(
        [to_case_schema(item) for item in items],
        total,
        page,
        page_size,
    )
