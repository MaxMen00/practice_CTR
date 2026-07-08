from decimal import Decimal

from app.models.department import Department
from app.models.employee import Employee
from app.utils.cost_calculator import calculate_operation_cost, resolve_hourly_rate


def test_calculate_operation_cost():
    cost = calculate_operation_cost(45, Decimal("1200"))
    assert cost == Decimal("900.00")


def test_resolve_employee_rate():
    employee = Employee(
        employee_id="EMP-1",
        employee_name="Test",
        department_id=1,
        individual_hourly_rate=Decimal("1500"),
    )
    department = Department(
        department_code="D1",
        department_name="Dept",
        default_hourly_rate=Decimal("1000"),
    )

    result = resolve_hourly_rate(employee, department, Decimal("800"))
    assert result.hourly_rate == Decimal("1500")
    assert result.rate_source == "employee"


def test_resolve_department_rate():
    employee = Employee(
        employee_id="EMP-2",
        employee_name="Test",
        department_id=1,
        individual_hourly_rate=None,
    )
    department = Department(
        department_code="D1",
        department_name="Dept",
        default_hourly_rate=Decimal("1100"),
    )

    result = resolve_hourly_rate(employee, department, Decimal("800"))
    assert result.hourly_rate == Decimal("1100")
    assert result.rate_source == "department"


def test_resolve_system_default_rate():
    employee = Employee(
        employee_id="EMP-3",
        employee_name="Test",
        department_id=1,
        individual_hourly_rate=None,
    )

    result = resolve_hourly_rate(employee, None, Decimal("1000"))
    assert result.hourly_rate == Decimal("1000")
    assert result.rate_source == "system_default"
