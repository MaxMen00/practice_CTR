from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.case import Case
from app.models.department import Department
from app.models.employee import Employee
from app.models.operation import Operation
from app.schemas.case_schema import CaseSchema
from app.schemas.department_schema import DepartmentSchema
from app.schemas.employee_schema import EmployeeSchema
from app.schemas.operation_schema import OperationSchema
from app.schemas.pagination_schema import get_offset


class DepartmentRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_page(self, page: int, page_size: int) -> tuple[list[Department], int]:
        total = self.count()
        items = list(
            self.db.scalars(
                select(Department)
                .order_by(Department.id)
                .offset(get_offset(page, page_size))
                .limit(page_size)
            ).all()
        )
        return items, total

    def get_by_code(self, code: str) -> Department | None:
        return self.db.scalar(
            select(Department).where(Department.department_code == code)
        )

    def count(self) -> int:
        return self.db.scalar(select(func.count()).select_from(Department)) or 0


class EmployeeRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_page(self, page: int, page_size: int) -> tuple[list[Employee], int]:
        total = self.count()
        items = list(
            self.db.scalars(
                select(Employee)
                .options(joinedload(Employee.department))
                .order_by(Employee.id)
                .offset(get_offset(page, page_size))
                .limit(page_size)
            ).all()
        )
        return items, total

    def get_by_business_id(self, employee_id: str) -> Employee | None:
        return self.db.scalar(
            select(Employee).where(Employee.employee_id == employee_id)
        )

    def count(self) -> int:
        return self.db.scalar(select(func.count()).select_from(Employee)) or 0


class CaseRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_page(self, page: int, page_size: int) -> tuple[list[Case], int]:
        total = self.count()
        items = list(
            self.db.scalars(
                select(Case)
                .order_by(Case.id.desc())
                .offset(get_offset(page, page_size))
                .limit(page_size)
            ).all()
        )
        return items, total

    def get_by_business_id(self, case_id: str) -> Case | None:
        return self.db.scalar(select(Case).where(Case.case_id == case_id))

    def count(self) -> int:
        return self.db.scalar(select(func.count()).select_from(Case)) or 0


class OperationRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_page(self, page: int, page_size: int) -> tuple[list[Operation], int]:
        total = self.count()
        items = list(
            self.db.scalars(
                select(Operation)
                .options(
                    joinedload(Operation.case),
                    joinedload(Operation.employee),
                    joinedload(Operation.department),
                )
                .order_by(Operation.id.desc())
                .offset(get_offset(page, page_size))
                .limit(page_size)
            ).all()
        )
        return items, total

    def get_by_business_id(self, operation_id: str) -> Operation | None:
        return self.db.scalar(
            select(Operation).where(Operation.operation_id == operation_id)
        )

    def count(self) -> int:
        return self.db.scalar(select(func.count()).select_from(Operation)) or 0


def to_department_schema(department: Department) -> DepartmentSchema:
    return DepartmentSchema.model_validate(department)


def to_employee_schema(employee: Employee) -> EmployeeSchema:
    data = EmployeeSchema.model_validate(employee)
    if employee.department:
        data.department_code = employee.department.department_code
        data.department_name = employee.department.department_name
    return data


def to_case_schema(case: Case) -> CaseSchema:
    return CaseSchema.model_validate(case)


def to_operation_schema(operation: Operation) -> OperationSchema:
    data = OperationSchema(
        id=operation.id,
        operation_id=operation.operation_id,
        case_id=operation.case.case_id if operation.case else "",
        operation_name=operation.operation_name,
        operation_category=operation.operation_category,
        employee_id=operation.employee.employee_id if operation.employee else "",
        employee_name=operation.employee.employee_name if operation.employee else None,
        department_code=operation.department.department_code if operation.department else None,
        department_name=operation.department.department_name if operation.department else None,
        timestamp_start=operation.timestamp_start,
        timestamp_end=operation.timestamp_end,
        duration_minutes=operation.duration_minutes,
        status=operation.status,
        hourly_rate_used=operation.hourly_rate_used,
        rate_source=operation.rate_source,
        operation_cost=operation.operation_cost,
        created_at=operation.created_at,
    )
    return data


