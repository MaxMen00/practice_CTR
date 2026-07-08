from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class DepartmentSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    department_code: str
    department_name: str
    default_hourly_rate: Decimal
    description: str | None
    created_at: datetime


class DepartmentCreateSchema(BaseModel):
    department_code: str
    department_name: str
    default_hourly_rate: Decimal
    description: str | None = None
