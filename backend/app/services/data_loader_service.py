from sqlalchemy.orm import Session

from app.models.case import Case
from app.models.department import Department
from app.models.employee import Employee
from app.models.operation import Operation
from app.schemas.common_schema import UploadResultSchema
from app.utils.csv_loader import get_row_value, parse_csv_content
from app.utils.date_utils import parse_datetime
from app.utils.validators import ValidationError, parse_decimal, parse_int, require_fields


DEPARTMENT_REQUIRED = ["department_code", "department_name", "default_hourly_rate"]
EMPLOYEE_REQUIRED = ["employee_id", "employee_name", "department_code"]
OPERATION_REQUIRED = [
    "case_id",
    "operation_id",
    "operation_name",
    "employee_id",
    "department_code",
    "duration_minutes",
]


class DataLoaderService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def upload_departments(self, content: bytes) -> UploadResultSchema:
        rows = parse_csv_content(content)
        created = updated = skipped = 0
        errors: list[str] = []

        for index, row in enumerate(rows, start=2):
            try:
                require_fields(row, DEPARTMENT_REQUIRED, index)
                code = get_row_value(row, "department_code")
                name = get_row_value(row, "department_name")
                rate = parse_decimal(
                    get_row_value(row, "default_hourly_rate"),
                    "default_hourly_rate",
                    index,
                )
                description = get_row_value(row, "description") or None

                existing = self.db.query(Department).filter(
                    Department.department_code == code
                ).first()

                if existing:
                    existing.department_name = name
                    existing.default_hourly_rate = rate
                    existing.description = description
                    updated += 1
                else:
                    self.db.add(
                        Department(
                            department_code=code,
                            department_name=name,
                            default_hourly_rate=rate,
                            description=description,
                        )
                    )
                    created += 1
            except ValidationError as exc:
                errors.append(str(exc))
                skipped += 1

        self.db.commit()
        return UploadResultSchema(
            entity="departments",
            created=created,
            updated=updated,
            skipped=skipped,
            errors=errors,
        )

    def upload_employees(self, content: bytes) -> UploadResultSchema:
        rows = parse_csv_content(content)
        created = updated = skipped = 0
        errors: list[str] = []

        for index, row in enumerate(rows, start=2):
            try:
                require_fields(row, EMPLOYEE_REQUIRED, index)
                employee_id = get_row_value(row, "employee_id")
                employee_name = get_row_value(row, "employee_name")
                department_code = get_row_value(row, "department_code")
                position = get_row_value(row, "position") or None
                hourly_rate_raw = get_row_value(row, "hourly_rate")
                hourly_rate = (
                    parse_decimal(hourly_rate_raw, "hourly_rate", index)
                    if hourly_rate_raw
                    else None
                )

                department = self.db.query(Department).filter(
                    Department.department_code == department_code
                ).first()
                if not department:
                    raise ValidationError(
                        f"Row {index}: department '{department_code}' not found"
                    )

                existing = self.db.query(Employee).filter(
                    Employee.employee_id == employee_id
                ).first()

                if existing:
                    existing.employee_name = employee_name
                    existing.department_id = department.id
                    existing.position = position
                    existing.individual_hourly_rate = hourly_rate
                    updated += 1
                else:
                    self.db.add(
                        Employee(
                            employee_id=employee_id,
                            employee_name=employee_name,
                            department_id=department.id,
                            position=position,
                            individual_hourly_rate=hourly_rate,
                            is_active=True,
                        )
                    )
                    created += 1
            except ValidationError as exc:
                errors.append(str(exc))
                skipped += 1

        self.db.commit()
        return UploadResultSchema(
            entity="employees",
            created=created,
            updated=updated,
            skipped=skipped,
            errors=errors,
        )

    def upload_operations(self, content: bytes) -> UploadResultSchema:
        rows = parse_csv_content(content)
        created = updated = skipped = 0
        errors: list[str] = []

        for index, row in enumerate(rows, start=2):
            try:
                require_fields(row, OPERATION_REQUIRED, index)
                case_business_id = get_row_value(row, "case_id")
                operation_id = get_row_value(row, "operation_id")
                operation_name = get_row_value(row, "operation_name")
                operation_category = get_row_value(row, "operation_category") or None
                employee_business_id = get_row_value(row, "employee_id")
                department_code = get_row_value(row, "department_code")
                duration = parse_int(
                    get_row_value(row, "duration_minutes"),
                    "duration_minutes",
                    index,
                )
                status = get_row_value(row, "status") or None
                timestamp_start = parse_datetime(get_row_value(row, "timestamp_start"))
                timestamp_end = parse_datetime(get_row_value(row, "timestamp_end"))

                department = self.db.query(Department).filter(
                    Department.department_code == department_code
                ).first()
                if not department:
                    raise ValidationError(
                        f"Row {index}: department '{department_code}' not found"
                    )

                employee = self.db.query(Employee).filter(
                    Employee.employee_id == employee_business_id
                ).first()
                if not employee:
                    raise ValidationError(
                        f"Row {index}: employee '{employee_business_id}' not found"
                    )

                case = self.db.query(Case).filter(
                    Case.case_id == case_business_id
                ).first()
                if not case:
                    case = Case(
                        case_id=case_business_id,
                        case_type="imported",
                        started_at=timestamp_start,
                        finished_at=timestamp_end,
                        operation_count=0,
                    )
                    self.db.add(case)
                    self.db.flush()

                existing = self.db.query(Operation).filter(
                    Operation.operation_id == operation_id
                ).first()

                if existing:
                    old_case_id = existing.case_id
                    existing.case_id = case.id
                    existing.operation_name = operation_name
                    existing.operation_category = operation_category
                    existing.employee_id = employee.id
                    existing.department_id = department.id
                    existing.timestamp_start = timestamp_start
                    existing.timestamp_end = timestamp_end
                    existing.duration_minutes = duration
                    existing.status = status
                    if old_case_id != case.id:
                        old_case = self.db.get(Case, old_case_id)
                        if old_case and old_case.operation_count > 0:
                            old_case.operation_count -= 1
                        case.operation_count += 1
                    updated += 1
                else:
                    self.db.add(
                        Operation(
                            operation_id=operation_id,
                            case_id=case.id,
                            operation_name=operation_name,
                            operation_category=operation_category,
                            employee_id=employee.id,
                            department_id=department.id,
                            timestamp_start=timestamp_start,
                            timestamp_end=timestamp_end,
                            duration_minutes=duration,
                            status=status,
                        )
                    )
                    case.operation_count += 1
                    created += 1
            except ValidationError as exc:
                errors.append(str(exc))
                skipped += 1

        self.db.commit()
        return UploadResultSchema(
            entity="operations",
            created=created,
            updated=updated,
            skipped=skipped,
            errors=errors,
        )
