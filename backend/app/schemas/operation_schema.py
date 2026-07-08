from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class OperationSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    operation_id: str
    case_id: str
    operation_name: str
    operation_category: str | None
    employee_id: str
    employee_name: str | None = None
    department_code: str | None = None
    department_name: str | None = None
    timestamp_start: datetime | None
    timestamp_end: datetime | None
    duration_minutes: int
    status: str | None
    hourly_rate_used: Decimal | None
    rate_source: str | None
    operation_cost: Decimal | None
    created_at: datetime
