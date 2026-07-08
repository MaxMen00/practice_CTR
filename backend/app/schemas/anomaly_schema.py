from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class AnomalySchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    case_id: str
    anomaly_type: str
    anomaly_score: Decimal | None
    actual_cost: Decimal | None
    expected_cost: Decimal | None
    absolute_deviation: Decimal | None
    relative_deviation_percent: Decimal | None
    reason: str | None
    detected_at: datetime


class AnomalyDetailSchema(AnomalySchema):
    operation_count: int | None = None
    total_duration_minutes: int | None = None
    top_operations: list[str] = []


class AnomalyDetectResultSchema(BaseModel):
    cases_analyzed: int
    anomalies_found: int
    median_cost: float
    percentile_75: float
    percentile_95: float
    iqr_upper_bound: float
    methods_used: list[str]
    message: str


class AnomalyStatsSchema(BaseModel):
    median_cost: float
    percentile_75: float
    percentile_95: float
    iqr_upper_bound: float
    mean_cost: float
