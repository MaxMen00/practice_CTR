from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from app.models.department import Department
from app.models.employee import Employee


@dataclass
class RateResolution:
    hourly_rate: Decimal
    rate_source: str


def calculate_operation_cost(duration_minutes: int, hourly_rate: Decimal) -> Decimal:
    cost = (Decimal(duration_minutes) / Decimal(60)) * hourly_rate
    return cost.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def resolve_hourly_rate(
    employee: Employee,
    department: Department | None,
    system_default_rate: Decimal,
) -> RateResolution:
    if employee.individual_hourly_rate is not None:
        return RateResolution(employee.individual_hourly_rate, "employee")

    if department is not None and department.default_hourly_rate is not None:
        return RateResolution(department.default_hourly_rate, "department")

    return RateResolution(system_default_rate, "system_default")
