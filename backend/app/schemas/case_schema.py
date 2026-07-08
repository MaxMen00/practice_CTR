from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class CaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    case_id: str
    case_type: str | None
    started_at: datetime | None
    finished_at: datetime | None
    total_duration_minutes: int | None
    total_cost: Decimal | None
    operation_count: int
    is_anomaly: bool
    created_at: datetime
