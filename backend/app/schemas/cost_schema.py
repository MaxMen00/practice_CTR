from decimal import Decimal

from pydantic import BaseModel


class OperationCostSchema(BaseModel):
    operation_id: str
    case_id: str
    operation_name: str
    employee_id: str
    department: str
    duration_minutes: int
    hourly_rate_used: Decimal
    rate_source: str
    operation_cost: Decimal


class CaseCostSchema(BaseModel):
    case_id: str
    operation_count: int
    total_duration_minutes: int
    total_cost: Decimal
    avg_operation_cost: Decimal
    most_expensive_operation: str | None
    max_operation_cost: Decimal
    is_anomaly: bool


class EmployeeCostSchema(BaseModel):
    employee_id: str
    employee_name: str
    department: str
    operations_count: int
    total_duration_minutes: int
    total_cost: Decimal
    avg_operation_cost: Decimal
    cost_share_percent: Decimal


class DepartmentCostSchema(BaseModel):
    department_code: str
    department_name: str
    employees_count: int
    operations_count: int
    total_duration_minutes: int
    total_cost: Decimal
    avg_operation_cost: Decimal
    cost_share_percent: Decimal


class CostSummarySchema(BaseModel):
    total_cost: Decimal
    operations_count: int
    cases_count: int
    avg_operation_cost: Decimal
    avg_case_cost: Decimal


class CalculateResultSchema(BaseModel):
    operations_calculated: int
    cases_updated: int
    total_cost: Decimal
    message: str
