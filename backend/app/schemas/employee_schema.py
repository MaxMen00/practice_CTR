from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class EmployeeSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    employee_id: str
    employee_name: str
    department_id: int
    department_code: str | None = None
    department_name: str | None = None
    position: str | None
    individual_hourly_rate: Decimal | None
    is_active: bool
    created_at: datetime
