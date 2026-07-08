from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.pagination import pagination_params
from app.core.database import get_db
from app.schemas.cost_schema import (
    CalculateResultSchema,
    CaseCostSchema,
    CostSummarySchema,
    DepartmentCostSchema,
    EmployeeCostSchema,
    OperationCostSchema,
)
from app.schemas.pagination_schema import PaginatedResponse, build_paginated_response
from app.services.cost_calculation_service import CostCalculationService, CostQueryService

router = APIRouter(prefix="/api/costs", tags=["Costs"])


@router.post("/calculate", response_model=CalculateResultSchema)
def calculate_costs(db: Session = Depends(get_db)) -> CalculateResultSchema:
    service = CostCalculationService(db)
    return service.run_calculation()


@router.get("/summary", response_model=CostSummarySchema)
def get_cost_summary(db: Session = Depends(get_db)) -> CostSummarySchema:
    service = CostQueryService(db)
    return service.get_summary()


@router.get("/operations", response_model=PaginatedResponse[OperationCostSchema])
def get_operations_cost(
    db: Session = Depends(get_db),
    pagination: Annotated[tuple[int, int], Depends(pagination_params)] = (1, 20),
) -> PaginatedResponse[OperationCostSchema]:
    page, page_size = pagination
    service = CostQueryService(db)
    items, total = service.get_operations_with_cost(page, page_size)
    return build_paginated_response(items, total, page, page_size)


@router.get("/cases", response_model=PaginatedResponse[CaseCostSchema])
def get_cases_cost(
    db: Session = Depends(get_db),
    pagination: Annotated[tuple[int, int], Depends(pagination_params)] = (1, 20),
) -> PaginatedResponse[CaseCostSchema]:
    page, page_size = pagination
    service = CostQueryService(db)
    items, total = service.get_case_costs(page, page_size)
    return build_paginated_response(items, total, page, page_size)


@router.get("/employees", response_model=PaginatedResponse[EmployeeCostSchema])
def get_employees_cost(
    db: Session = Depends(get_db),
    pagination: Annotated[tuple[int, int], Depends(pagination_params)] = (1, 20),
) -> PaginatedResponse[EmployeeCostSchema]:
    page, page_size = pagination
    service = CostQueryService(db)
    items, total = service.get_employee_costs(page, page_size)
    return build_paginated_response(items, total, page, page_size)


@router.get("/departments", response_model=PaginatedResponse[DepartmentCostSchema])
def get_departments_cost(
    db: Session = Depends(get_db),
    pagination: Annotated[tuple[int, int], Depends(pagination_params)] = (1, 20),
) -> PaginatedResponse[DepartmentCostSchema]:
    page, page_size = pagination
    service = CostQueryService(db)
    items, total = service.get_department_costs(page, page_size)
    return build_paginated_response(items, total, page, page_size)
