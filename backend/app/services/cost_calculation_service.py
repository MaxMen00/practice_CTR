from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.core.config import settings
from app.models.calculation_run import CalculationRun
from app.models.case import Case
from app.models.department import Department
from app.models.employee import Employee
from app.models.operation import Operation
from app.schemas.cost_schema import (
    CalculateResultSchema,
    CaseCostSchema,
    CostSummarySchema,
    DepartmentCostSchema,
    EmployeeCostSchema,
    OperationCostSchema,
)
from app.schemas.pagination_schema import get_offset
from app.utils.cost_calculator import calculate_operation_cost, resolve_hourly_rate


class OperationCostService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.system_default_rate = Decimal(str(settings.default_hourly_rate))

    def calculate_all_operations(self) -> int:
        operations = list(
            self.db.scalars(
                select(Operation).options(
                    joinedload(Operation.employee).joinedload(Employee.department),
                    joinedload(Operation.department),
                )
            ).all()
        )

        for operation in operations:
            rate = resolve_hourly_rate(
                operation.employee,
                operation.department or operation.employee.department,
                self.system_default_rate,
            )
            operation.hourly_rate_used = rate.hourly_rate
            operation.rate_source = rate.rate_source
            operation.operation_cost = calculate_operation_cost(
                operation.duration_minutes,
                rate.hourly_rate,
            )

        self.db.flush()
        return len(operations)


class CaseCostService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def aggregate_all_cases(self) -> int:
        cases = list(self.db.scalars(select(Case)).all())
        updated = 0

        for case in cases:
            stats = self.db.execute(
                select(
                    func.count(Operation.id),
                    func.coalesce(func.sum(Operation.duration_minutes), 0),
                    func.coalesce(func.sum(Operation.operation_cost), 0),
                ).where(Operation.case_id == case.id)
            ).one()

            operation_count, total_duration, total_cost = stats
            case.operation_count = int(operation_count)
            case.total_duration_minutes = int(total_duration)
            case.total_cost = Decimal(str(total_cost)).quantize(Decimal("0.01"))
            updated += 1

        self.db.flush()
        return updated


class CostQueryService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_operations_with_cost(
        self, page: int, page_size: int
    ) -> tuple[list[OperationCostSchema], int]:
        total = (
            self.db.scalar(
                select(func.count())
                .select_from(Operation)
                .where(Operation.operation_cost.is_not(None))
            )
            or 0
        )
        operations = list(
            self.db.scalars(
                select(Operation)
                .options(
                    joinedload(Operation.case),
                    joinedload(Operation.employee),
                    joinedload(Operation.department),
                )
                .where(Operation.operation_cost.is_not(None))
                .order_by(Operation.operation_cost.desc())
                .offset(get_offset(page, page_size))
                .limit(page_size)
            ).all()
        )

        items = [
            OperationCostSchema(
                operation_id=operation.operation_id,
                case_id=operation.case.case_id if operation.case else "",
                operation_name=operation.operation_name,
                employee_id=operation.employee.employee_id if operation.employee else "",
                department=operation.department.department_name if operation.department else "",
                duration_minutes=operation.duration_minutes,
                hourly_rate_used=operation.hourly_rate_used or Decimal("0"),
                rate_source=operation.rate_source or "",
                operation_cost=operation.operation_cost or Decimal("0"),
            )
            for operation in operations
        ]
        return items, total

    def get_case_costs(
        self, page: int, page_size: int
    ) -> tuple[list[CaseCostSchema], int]:
        total = (
            self.db.scalar(
                select(func.count())
                .select_from(Case)
                .where(Case.total_cost.is_not(None))
            )
            or 0
        )
        cases = list(
            self.db.scalars(
                select(Case)
                .where(Case.total_cost.is_not(None))
                .order_by(Case.total_cost.desc())
                .offset(get_offset(page, page_size))
                .limit(page_size)
            ).all()
        )

        result: list[CaseCostSchema] = []
        for case in cases:
            max_op = self.db.scalar(
                select(Operation.operation_name)
                .where(Operation.case_id == case.id)
                .order_by(Operation.operation_cost.desc().nullslast())
                .limit(1)
            )
            max_cost = self.db.scalar(
                select(func.max(Operation.operation_cost)).where(
                    Operation.case_id == case.id
                )
            ) or Decimal("0")
            total_cost = case.total_cost or Decimal("0")
            op_count = case.operation_count or 0
            avg_cost = (
                total_cost / Decimal(op_count) if op_count else Decimal("0")
            )

            result.append(
                CaseCostSchema(
                    case_id=case.case_id,
                    operation_count=op_count,
                    total_duration_minutes=case.total_duration_minutes or 0,
                    total_cost=total_cost,
                    avg_operation_cost=avg_cost.quantize(Decimal("0.01")),
                    most_expensive_operation=max_op,
                    max_operation_cost=Decimal(str(max_cost)).quantize(Decimal("0.01")),
                    is_anomaly=case.is_anomaly,
                )
            )

        return result, total

    def get_employee_costs(
        self, page: int, page_size: int
    ) -> tuple[list[EmployeeCostSchema], int]:
        total_cost = self.db.scalar(
            select(func.coalesce(func.sum(Operation.operation_cost), 0))
        ) or Decimal("0")

        base_query = (
            select(
                Employee.employee_id,
                Employee.employee_name,
                Department.department_name,
                func.count(Operation.id),
                func.coalesce(func.sum(Operation.duration_minutes), 0),
                func.coalesce(func.sum(Operation.operation_cost), 0),
            )
            .join(Operation, Operation.employee_id == Employee.id)
            .join(Department, Department.id == Employee.department_id)
            .where(Operation.operation_cost.is_not(None))
            .group_by(
                Employee.id,
                Employee.employee_id,
                Employee.employee_name,
                Department.department_name,
            )
            .order_by(func.sum(Operation.operation_cost).desc())
        )

        total = (
            self.db.scalar(
                select(func.count(func.distinct(Employee.id)))
                .join(Operation, Operation.employee_id == Employee.id)
                .where(Operation.operation_cost.is_not(None))
            )
            or 0
        )
        rows = self.db.execute(
            base_query.offset(get_offset(page, page_size)).limit(page_size)
        ).all()

        items = [
            EmployeeCostSchema(
                employee_id=row[0],
                employee_name=row[1],
                department=row[2],
                operations_count=int(row[3]),
                total_duration_minutes=int(row[4]),
                total_cost=Decimal(str(row[5])).quantize(Decimal("0.01")),
                avg_operation_cost=(
                    Decimal(str(row[5])) / Decimal(row[3]) if row[3] else Decimal("0")
                ).quantize(Decimal("0.01")),
                cost_share_percent=(
                    (Decimal(str(row[5])) / Decimal(str(total_cost)) * Decimal("100"))
                    if total_cost
                    else Decimal("0")
                ).quantize(Decimal("0.01")),
            )
            for row in rows
        ]
        return items, total

    def get_department_costs(
        self, page: int, page_size: int
    ) -> tuple[list[DepartmentCostSchema], int]:
        total_cost = self.db.scalar(
            select(func.coalesce(func.sum(Operation.operation_cost), 0))
        ) or Decimal("0")

        base_query = (
            select(
                Department.department_code,
                Department.department_name,
                func.count(func.distinct(Operation.employee_id)),
                func.count(Operation.id),
                func.coalesce(func.sum(Operation.duration_minutes), 0),
                func.coalesce(func.sum(Operation.operation_cost), 0),
            )
            .join(Operation, Operation.department_id == Department.id)
            .where(Operation.operation_cost.is_not(None))
            .group_by(
                Department.id,
                Department.department_code,
                Department.department_name,
            )
            .order_by(func.sum(Operation.operation_cost).desc())
        )

        total = (
            self.db.scalar(
                select(func.count(func.distinct(Department.id)))
                .join(Operation, Operation.department_id == Department.id)
                .where(Operation.operation_cost.is_not(None))
            )
            or 0
        )
        rows = self.db.execute(
            base_query.offset(get_offset(page, page_size)).limit(page_size)
        ).all()

        items = [
            DepartmentCostSchema(
                department_code=row[0],
                department_name=row[1],
                employees_count=int(row[2]),
                operations_count=int(row[3]),
                total_duration_minutes=int(row[4]),
                total_cost=Decimal(str(row[5])).quantize(Decimal("0.01")),
                avg_operation_cost=(
                    Decimal(str(row[5])) / Decimal(row[3]) if row[3] else Decimal("0")
                ).quantize(Decimal("0.01")),
                cost_share_percent=(
                    (Decimal(str(row[5])) / Decimal(str(total_cost)) * Decimal("100"))
                    if total_cost
                    else Decimal("0")
                ).quantize(Decimal("0.01")),
            )
            for row in rows
        ]
        return items, total

    def get_summary(self) -> CostSummarySchema:
        total_cost = self.db.scalar(
            select(func.coalesce(func.sum(Operation.operation_cost), 0))
        ) or Decimal("0")
        operations_count = (
            self.db.scalar(
                select(func.count()).select_from(Operation).where(
                    Operation.operation_cost.is_not(None)
                )
            )
            or 0
        )
        cases_count = (
            self.db.scalar(
                select(func.count()).select_from(Case).where(Case.total_cost.is_not(None))
            )
            or 0
        )

        avg_operation_cost = (
            Decimal(str(total_cost)) / Decimal(operations_count)
            if operations_count
            else Decimal("0")
        )
        total_case_cost = self.db.scalar(
            select(func.coalesce(func.sum(Case.total_cost), 0))
        ) or Decimal("0")
        avg_case_cost = (
            Decimal(str(total_case_cost)) / Decimal(cases_count)
            if cases_count
            else Decimal("0")
        )

        return CostSummarySchema(
            total_cost=Decimal(str(total_cost)).quantize(Decimal("0.01")),
            operations_count=operations_count,
            cases_count=cases_count,
            avg_operation_cost=avg_operation_cost.quantize(Decimal("0.01")),
            avg_case_cost=avg_case_cost.quantize(Decimal("0.01")),
        )


class CostCalculationService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.operation_service = OperationCostService(db)
        self.case_service = CaseCostService(db)
        self.query_service = CostQueryService(db)

    def run_calculation(self) -> CalculateResultSchema:
        run = CalculationRun(status="running", started_at=datetime.now(timezone.utc))
        self.db.add(run)
        self.db.flush()

        operations_calculated = self.operation_service.calculate_all_operations()
        cases_updated = self.case_service.aggregate_all_cases()

        total_cost = self.db.scalar(
            select(func.coalesce(func.sum(Operation.operation_cost), 0))
        ) or Decimal("0")

        run.finished_at = datetime.now(timezone.utc)
        run.status = "completed"
        run.operations_count = operations_calculated
        run.cases_count = cases_updated
        run.total_cost = Decimal(str(total_cost)).quantize(Decimal("0.01"))
        run.comment = "Cost calculation completed"

        self.db.commit()

        return CalculateResultSchema(
            operations_calculated=operations_calculated,
            cases_updated=cases_updated,
            total_cost=run.total_cost,
            message="Cost calculation completed successfully",
        )
