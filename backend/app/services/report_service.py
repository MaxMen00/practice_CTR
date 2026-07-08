import json
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.cost_anomaly import CostAnomaly
from app.schemas.dashboard_schema import DashboardSummarySchema
from app.services.anomaly_detection_service import AnomalyDetectionService
from app.services.cost_calculation_service import CostQueryService
from app.services.dashboard_analytics_service import DashboardAnalyticsService
from app.utils.csv_exporter import rows_to_csv

EXPORT_LIMIT = 100_000


class ReportService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.cost_query = CostQueryService(db)
        self.dashboard = DashboardAnalyticsService(db)
        self.anomaly_service = AnomalyDetectionService(db)

    def export_operations_csv(self) -> str:
        items, _ = self.cost_query.get_operations_with_cost(1, EXPORT_LIMIT)
        headers = [
            "operation_id",
            "case_id",
            "operation_name",
            "employee_id",
            "department",
            "duration_minutes",
            "hourly_rate_used",
            "rate_source",
            "operation_cost",
        ]
        rows = [
            [
                item.operation_id,
                item.case_id,
                item.operation_name,
                item.employee_id,
                item.department,
                item.duration_minutes,
                float(item.hourly_rate_used),
                item.rate_source,
                float(item.operation_cost),
            ]
            for item in items
        ]
        return rows_to_csv(headers, rows)

    def export_cases_csv(self) -> str:
        items, _ = self.cost_query.get_case_costs(1, EXPORT_LIMIT)
        headers = [
            "case_id",
            "operation_count",
            "total_duration_minutes",
            "total_cost",
            "avg_operation_cost",
            "most_expensive_operation",
            "max_operation_cost",
            "is_anomaly",
        ]
        rows = [
            [
                item.case_id,
                item.operation_count,
                item.total_duration_minutes,
                float(item.total_cost),
                float(item.avg_operation_cost),
                item.most_expensive_operation or "",
                float(item.max_operation_cost),
                item.is_anomaly,
            ]
            for item in items
        ]
        return rows_to_csv(headers, rows)

    def export_employees_csv(self) -> str:
        items, _ = self.cost_query.get_employee_costs(1, EXPORT_LIMIT)
        headers = [
            "employee_id",
            "employee_name",
            "department",
            "operations_count",
            "total_duration_minutes",
            "total_cost",
            "avg_operation_cost",
            "cost_share_percent",
        ]
        rows = [
            [
                item.employee_id,
                item.employee_name,
                item.department,
                item.operations_count,
                item.total_duration_minutes,
                float(item.total_cost),
                float(item.avg_operation_cost),
                float(item.cost_share_percent),
            ]
            for item in items
        ]
        return rows_to_csv(headers, rows)

    def export_departments_csv(self) -> str:
        items, _ = self.cost_query.get_department_costs(1, EXPORT_LIMIT)
        headers = [
            "department_code",
            "department_name",
            "employees_count",
            "operations_count",
            "total_duration_minutes",
            "total_cost",
            "avg_operation_cost",
            "cost_share_percent",
        ]
        rows = [
            [
                item.department_code,
                item.department_name,
                item.employees_count,
                item.operations_count,
                item.total_duration_minutes,
                float(item.total_cost),
                float(item.avg_operation_cost),
                float(item.cost_share_percent),
            ]
            for item in items
        ]
        return rows_to_csv(headers, rows)

    def export_anomalies_csv(self) -> str:
        items, _ = self.anomaly_service.list_anomalies(1, EXPORT_LIMIT)
        headers = [
            "case_id",
            "anomaly_type",
            "anomaly_score",
            "actual_cost",
            "expected_cost",
            "absolute_deviation",
            "relative_deviation_percent",
            "reason",
            "detected_at",
        ]
        rows = [
            [
                item.case_id,
                item.anomaly_type,
                float(item.anomaly_score) if item.anomaly_score else "",
                float(item.actual_cost) if item.actual_cost else "",
                float(item.expected_cost) if item.expected_cost else "",
                float(item.absolute_deviation) if item.absolute_deviation else "",
                float(item.relative_deviation_percent)
                if item.relative_deviation_percent
                else "",
                item.reason or "",
                item.detected_at.isoformat(),
            ]
            for item in items
        ]
        return rows_to_csv(headers, rows)

    def export_summary_json(self) -> str:
        summary = self.dashboard.get_summary()
        cost_summary = self.cost_query.get_summary()
        anomalies_count = self.db.scalar(select(func.count()).select_from(CostAnomaly)) or 0

        payload = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "financial_summary": summary.model_dump(),
            "cost_summary": {
                "total_cost": float(cost_summary.total_cost),
                "operations_count": cost_summary.operations_count,
                "cases_count": cost_summary.cases_count,
                "avg_operation_cost": float(cost_summary.avg_operation_cost),
                "avg_case_cost": float(cost_summary.avg_case_cost),
            },
            "anomalies_count": anomalies_count,
        }
        return json.dumps(payload, ensure_ascii=False, indent=2)

    def export_summary_txt(self) -> str:
        summary = self.dashboard.get_summary()
        return self._build_summary_text(summary)

    def _build_summary_text(self, summary: DashboardSummarySchema) -> str:
        top_department = summary.most_expensive_department
        top_employee = summary.most_expensive_employee
        department_line = (
            f"{top_department.name} ({top_department.total_cost:,.0f} руб.)"
            if top_department
            else "нет данных"
        )
        employee_line = (
            f"{top_employee.name} ({top_employee.total_cost:,.0f} руб.)"
            if top_employee
            else "нет данных"
        )

        lines = [
            "ФИНАНСОВАЯ СВОДКА",
            "=" * 50,
            f"Дата формирования: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
            "",
            "ОСНОВНЫЕ ПОКАЗАТЕЛИ",
            f"  Общая стоимость операций:     {summary.total_cost:,.0f} руб.",
            f"  Средняя стоимость операции:   {summary.avg_operation_cost:,.0f} руб.",
            f"  Средняя стоимость кейса:      {summary.avg_case_cost:,.0f} руб.",
            f"  Количество операций:          {summary.operations_count}",
            f"  Количество кейсов:            {summary.cases_count}",
            f"  Количество сотрудников:       {summary.employees_count}",
            f"  Количество отделов:           {summary.departments_count}",
            "",
            "АНОМАЛИИ И ПЕРЕРАСХОД",
            f"  Дорогих кейсов:               {summary.expensive_cases_count}",
            f"  Потенциальный перерасход:     {summary.potential_overrun:,.0f} руб.",
            "",
            "ЛИДЕРЫ ПО СТОИМОСТИ",
            f"  Самый дорогой отдел:          {department_line}",
            f"  Самый дорогой сотрудник:      {employee_line}",
            "",
            "=" * 50,
        ]
        return "\n".join(lines)
