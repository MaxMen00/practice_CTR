from fastapi import Query

from app.schemas.pagination_schema import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE


def pagination_params(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(
        DEFAULT_PAGE_SIZE,
        ge=1,
        le=MAX_PAGE_SIZE,
        description="Items per page",
    ),
) -> tuple[int, int]:
    return page, page_size
