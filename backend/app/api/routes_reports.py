from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.report_service import ReportService

router = APIRouter(prefix="/api/reports", tags=["Reports"])


def _csv_response(content: str, filename: str) -> Response:
    return Response(
        content=content,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


def _text_response(content: str, filename: str, media_type: str) -> Response:
    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/operations.csv")
def export_operations_csv(db: Session = Depends(get_db)) -> Response:
    service = ReportService(db)
    return _csv_response(service.export_operations_csv(), "operations_cost.csv")


@router.get("/cases.csv")
def export_cases_csv(db: Session = Depends(get_db)) -> Response:
    service = ReportService(db)
    return _csv_response(service.export_cases_csv(), "cases_cost.csv")


@router.get("/employees.csv")
def export_employees_csv(db: Session = Depends(get_db)) -> Response:
    service = ReportService(db)
    return _csv_response(service.export_employees_csv(), "employees_cost.csv")


@router.get("/departments.csv")
def export_departments_csv(db: Session = Depends(get_db)) -> Response:
    service = ReportService(db)
    return _csv_response(service.export_departments_csv(), "departments_cost.csv")


@router.get("/anomalies.csv")
def export_anomalies_csv(db: Session = Depends(get_db)) -> Response:
    service = ReportService(db)
    return _csv_response(service.export_anomalies_csv(), "anomalies.csv")


@router.get("/summary.json")
def export_summary_json(db: Session = Depends(get_db)) -> Response:
    service = ReportService(db)
    return _text_response(
        service.export_summary_json(),
        "financial_summary.json",
        "application/json; charset=utf-8",
    )


@router.get("/summary.txt")
def export_summary_txt(db: Session = Depends(get_db)) -> Response:
    service = ReportService(db)
    return _text_response(
        service.export_summary_txt(),
        "financial_summary.txt",
        "text/plain; charset=utf-8",
    )
