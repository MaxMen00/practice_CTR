import random
from datetime import datetime, timedelta
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.case import Case
from app.models.department import Department
from app.models.employee import Employee
from app.models.operation import Operation
from app.schemas.common_schema import SampleGenerateRequestSchema, SampleGenerateResultSchema

DEPARTMENT_TEMPLATES = [
    ("PRIMARY", "Первичная обработка", Decimal("900")),
    ("DOCS", "Проверка документов", Decimal("1100")),
    ("APPROVAL", "Согласование", Decimal("1200")),
    ("LEGAL", "Юридический отдел", Decimal("1500")),
    ("FINANCE", "Финансовый отдел", Decimal("1400")),
    ("SUPPORT", "Клиентская поддержка", Decimal("800")),
    ("QA", "Контроль качества", Decimal("1000")),
    ("EXEC", "Исполнение", Decimal("1300")),
]

OPERATION_NAMES = [
    "Регистрация заявки",
    "Первичная проверка",
    "Проверка документов",
    "Запрос дополнительных данных",
    "Согласование",
    "Финансовая проверка",
    "Юридическая проверка",
    "Исполнение",
    "Контроль качества",
    "Закрытие заявки",
]

POSITIONS = [
    "Специалист",
    "Старший специалист",
    "Ведущий специалист",
    "Аналитик",
    "Руководитель группы",
]


class SampleDataService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def generate(self, params: SampleGenerateRequestSchema) -> SampleGenerateResultSchema:
        departments_created = self._ensure_departments(params.departments_count)
        employees_created = self._generate_employees(params.employees_count)
        cases_created = self._generate_cases(params.cases_count)
        operations_created = self._generate_operations(params.operations_count)

        self.db.commit()
        return SampleGenerateResultSchema(
            departments_created=departments_created,
            employees_created=employees_created,
            cases_created=cases_created,
            operations_created=operations_created,
            message="Тестовые данные успешно сгенерированы",
        )

    def _ensure_departments(self, count: int) -> int:
        created = 0
        templates = DEPARTMENT_TEMPLATES[:count]
        for code, name, rate in templates:
            existing = (
                self.db.query(Department)
                .filter(Department.department_code == code)
                .first()
            )
            if not existing:
                self.db.add(
                    Department(
                        department_code=code,
                        department_name=name,
                        default_hourly_rate=rate,
                        description=f"Подразделение: {name}",
                    )
                )
                created += 1
        self.db.flush()
        return created

    def _generate_employees(self, count: int) -> int:
        departments = self.db.query(Department).all()
        if not departments:
            return 0

        created = 0
        for index in range(1, count + 1):
            employee_id = f"EMP-{index:04d}"
            existing = (
                self.db.query(Employee)
                .filter(Employee.employee_id == employee_id)
                .first()
            )
            if existing:
                continue

            department = random.choice(departments)
            has_individual_rate = random.random() < 0.6
            individual_rate = None
            if has_individual_rate:
                base = float(department.default_hourly_rate)
                individual_rate = Decimal(str(round(base * random.uniform(0.9, 1.3), 2)))

            self.db.add(
                Employee(
                    employee_id=employee_id,
                    employee_name=f"Сотрудник {index}",
                    department_id=department.id,
                    position=random.choice(POSITIONS),
                    individual_hourly_rate=individual_rate,
                    is_active=True,
                )
            )
            created += 1

        self.db.flush()
        return created

    def _generate_cases(self, count: int) -> int:
        created = 0
        base_date = datetime(2025, 1, 1)

        for index in range(1, count + 1):
            case_id = f"CASE-{index:05d}"
            existing = self.db.query(Case).filter(Case.case_id == case_id).first()
            if existing:
                continue

            started_at = base_date + timedelta(days=random.randint(0, 180))
            finished_at = started_at + timedelta(hours=random.randint(1, 72))
            is_expensive = random.random() < 0.05

            self.db.add(
                Case(
                    case_id=case_id,
                    case_type="generated",
                    started_at=started_at,
                    finished_at=finished_at,
                    operation_count=0,
                    is_anomaly=is_expensive,
                )
            )
            created += 1

        self.db.flush()
        return created

    def _generate_operations(self, count: int) -> int:
        employees = self.db.query(Employee).all()
        cases = self.db.query(Case).all()
        if not employees or not cases:
            return 0

        created = 0
        existing_count = self.db.query(Operation).count()
        base_date = datetime(2025, 1, 1)

        for index in range(1, count + 1):
            operation_id = f"OP-{existing_count + index:06d}"
            existing = (
                self.db.query(Operation)
                .filter(Operation.operation_id == operation_id)
                .first()
            )
            if existing:
                continue

            employee = random.choice(employees)
            case = random.choice(cases)
            operation_name = random.choice(OPERATION_NAMES)
            duration = random.randint(10, 180)
            if case.is_anomaly and random.random() < 0.4:
                duration = random.randint(180, 480)

            started_at = base_date + timedelta(
                days=random.randint(0, 200),
                hours=random.randint(8, 18),
            )
            finished_at = started_at + timedelta(minutes=duration)

            self.db.add(
                Operation(
                    operation_id=operation_id,
                    case_id=case.id,
                    operation_name=operation_name,
                    operation_category=operation_name,
                    employee_id=employee.id,
                    department_id=employee.department_id,
                    timestamp_start=started_at,
                    timestamp_end=finished_at,
                    duration_minutes=duration,
                    status=random.choice(["completed", "in_progress", "rework"]),
                )
            )
            case.operation_count += 1
            created += 1

        self.db.flush()
        return created
