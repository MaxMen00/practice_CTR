from decimal import Decimal

from sqlalchemy import Date, cast, func, select
from sqlalchemy.orm import Session

from app.models.case import Case
from app.models.cost_anomaly import CostAnomaly
from app.models.department import Department
from app.models.employee import Employee
from app.models.operation import Operation
from app.schemas.dashboard_schema import (
    ChartSeriesItemSchema,
    DashboardChartsSchema,
    DashboardSummarySchema,
    TopEntitySchema,
)


class DashboardAnalyticsService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_summary(self) -> DashboardSummarySchema:
        total_cost = self.db.scalar(
            select(func.coalesce(func.sum(Operation.operation_cost), 0))
        ) or Decimal("0")
        operations_count = self.db.scalar(select(func.count()).select_from(Operation)) or 0
        cases_count = self.db.scalar(select(func.count()).select_from(Case)) or 0
        employees_count = self.db.scalar(select(func.count()).select_from(Employee)) or 0
        departments_count = self.db.scalar(select(func.count()).select_from(Department)) or 0
        anomalies_count = self.db.scalar(select(func.count()).select_from(CostAnomaly)) or 0

        expensive_cases_count = anomalies_count

        potential_overrun = float(
            self.db.scalar(
                select(func.coalesce(func.sum(CostAnomaly.absolute_deviation), 0))
            )
            or 0
        )

        avg_operation_cost = (
            float(total_cost) / operations_count if operations_count else 0.0
        )
        total_case_cost = self.db.scalar(
            select(func.coalesce(func.sum(Case.total_cost), 0))
        ) or Decimal("0")
        avg_case_cost = float(total_case_cost) / cases_count if cases_count else 0.0

        top_department = self._get_top_department()
        top_employee = self._get_top_employee()

        return DashboardSummarySchema(
            total_cost=float(total_cost),
            avg_operation_cost=avg_operation_cost,
            avg_case_cost=avg_case_cost,
            operations_count=operations_count,
            cases_count=cases_count,
            employees_count=employees_count,
            departments_count=departments_count,
            expensive_cases_count=expensive_cases_count,
            most_expensive_department=top_department,
            most_expensive_employee=top_employee,
            anomalies_count=anomalies_count,
            potential_overrun=potential_overrun,
        )

    def get_charts(self) -> DashboardChartsSchema:
        return DashboardChartsSchema(
            top_expensive_operations=self._get_top_expensive_operations(),
            cost_by_departments=self._get_cost_by_departments(),
            cost_by_employees=self._get_cost_by_employees(),
            case_cost_distribution=self._get_case_cost_distribution(),
            cost_dynamics_by_day=self._get_cost_dynamics_by_day(),
        )

    def _get_top_department(self) -> TopEntitySchema | None:
        row = self.db.execute(
            select(
                Department.department_code,
                Department.department_name,
                func.coalesce(func.sum(Operation.operation_cost), 0),
            )
            .join(Operation, Operation.department_id == Department.id)
            .where(Operation.operation_cost.is_not(None))
            .group_by(Department.id, Department.department_code, Department.department_name)
            .order_by(func.sum(Operation.operation_cost).desc())
            .limit(1)
        ).first()

        if not row:
            return None

        return TopEntitySchema(
            id=row[0],
            name=row[1],
            total_cost=float(row[2]),
        )

    def _get_top_employee(self) -> TopEntitySchema | None:
        row = self.db.execute(
            select(
                Employee.employee_id,
                Employee.employee_name,
                func.coalesce(func.sum(Operation.operation_cost), 0),
            )
            .join(Operation, Operation.employee_id == Employee.id)
            .where(Operation.operation_cost.is_not(None))
            .group_by(Employee.id, Employee.employee_id, Employee.employee_name)
            .order_by(func.sum(Operation.operation_cost).desc())
            .limit(1)
        ).first()

        if not row:
            return None

        return TopEntitySchema(
            id=row[0],
            name=row[1],
            total_cost=float(row[2]),
        )

    def _get_top_expensive_operations(self, limit: int = 10) -> list[ChartSeriesItemSchema]:
        rows = self.db.execute(
            select(Operation.operation_name, Operation.operation_cost)
            .where(Operation.operation_cost.is_not(None))
            .order_by(Operation.operation_cost.desc())
            .limit(limit)
        ).all()

        return [
            ChartSeriesItemSchema(name=row[0], value=float(row[1]))
            for row in rows
        ]

    def _get_cost_by_departments(self) -> list[ChartSeriesItemSchema]:
        rows = self.db.execute(
            select(
                Department.department_name,
                func.coalesce(func.sum(Operation.operation_cost), 0),
            )
            .join(Operation, Operation.department_id == Department.id)
            .where(Operation.operation_cost.is_not(None))
            .group_by(Department.id, Department.department_name)
            .order_by(func.sum(Operation.operation_cost).desc())
        ).all()

        return [
            ChartSeriesItemSchema(name=row[0], value=float(row[1]))
            for row in rows
        ]

    def _get_cost_by_employees(self, limit: int = 10) -> list[ChartSeriesItemSchema]:
        rows = self.db.execute(
            select(
                Employee.employee_name,
                func.coalesce(func.sum(Operation.operation_cost), 0),
            )
            .join(Operation, Operation.employee_id == Employee.id)
            .where(Operation.operation_cost.is_not(None))
            .group_by(Employee.id, Employee.employee_name)
            .order_by(func.sum(Operation.operation_cost).desc())
            .limit(limit)
        ).all()

        return [
            ChartSeriesItemSchema(name=row[0], value=float(row[1]))
            for row in rows
        ]

    def _get_case_cost_distribution(self) -> list[ChartSeriesItemSchema]:
        buckets = [
            ("до 1 000 ₽", 0, 1000),
            ("1 000 – 5 000 ₽", 1000, 5000),
            ("5 000 – 10 000 ₽", 5000, 10000),
            ("10 000 – 25 000 ₽", 10000, 25000),
            ("25 000 – 50 000 ₽", 25000, 50000),
            ("свыше 50 000 ₽", 50000, None),
        ]

        result: list[ChartSeriesItemSchema] = []
        for label, lower, upper in buckets:
            query = select(func.count()).select_from(Case).where(
                Case.total_cost.is_not(None),
                Case.total_cost >= lower,
            )
            if upper is not None:
                query = query.where(Case.total_cost < upper)

            count = self.db.scalar(query) or 0
            result.append(ChartSeriesItemSchema(name=label, value=float(count)))

        return result

    def _get_cost_dynamics_by_day(self, limit_days: int = 30) -> list[ChartSeriesItemSchema]:
        rows = self.db.execute(
            select(
                cast(Operation.timestamp_start, Date).label("day"),
                func.coalesce(func.sum(Operation.operation_cost), 0),
            )
            .where(
                Operation.operation_cost.is_not(None),
                Operation.timestamp_start.is_not(None),
            )
            .group_by(cast(Operation.timestamp_start, Date))
            .order_by(cast(Operation.timestamp_start, Date).desc())
            .limit(limit_days)
        ).all()

        rows = list(reversed(rows))

        return [
            ChartSeriesItemSchema(
                name=row[0].isoformat() if row[0] else "",
                value=float(row[1]),
            )
            for row in rows
            if row[0]
        ]
