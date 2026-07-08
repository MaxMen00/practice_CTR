from pydantic import BaseModel


class TopEntitySchema(BaseModel):
    id: str
    name: str
    total_cost: float


class DashboardSummarySchema(BaseModel):
    total_cost: float
    avg_operation_cost: float
    avg_case_cost: float
    operations_count: int
    cases_count: int
    employees_count: int
    departments_count: int
    expensive_cases_count: int
    most_expensive_department: TopEntitySchema | None
    most_expensive_employee: TopEntitySchema | None
    anomalies_count: int
    potential_overrun: float


class ChartSeriesItemSchema(BaseModel):
    name: str
    value: float


class DashboardChartsSchema(BaseModel):
    top_expensive_operations: list[ChartSeriesItemSchema]
    cost_by_departments: list[ChartSeriesItemSchema]
    cost_by_employees: list[ChartSeriesItemSchema]
    case_cost_distribution: list[ChartSeriesItemSchema]
    cost_dynamics_by_day: list[ChartSeriesItemSchema]
