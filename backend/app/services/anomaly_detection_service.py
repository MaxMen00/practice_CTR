from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session, joinedload

from app.models.case import Case
from app.models.cost_anomaly import CostAnomaly
from app.models.department import Department
from app.models.operation import Operation
from app.schemas.anomaly_schema import (
    AnomalyDetailSchema,
    AnomalyDetectResultSchema,
    AnomalySchema,
)
from app.schemas.pagination_schema import get_offset
from app.utils.statistics_utils import compute_case_cost_stats, z_score

METHODS_USED = ["median", "percentile_75", "percentile_95", "iqr", "z_score"]
MEDIAN_RATIO_THRESHOLD = 2.0
Z_SCORE_THRESHOLD = 3.0


class AnomalyDetectionService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def detect_anomalies(self) -> AnomalyDetectResultSchema:
        cases = list(
            self.db.scalars(
                select(Case).where(
                    Case.total_cost.is_not(None), Case.total_cost > 0
                )
            ).all()
        )

        if not cases:
            return AnomalyDetectResultSchema(
                cases_analyzed=0,
                anomalies_found=0,
                median_cost=0.0,
                percentile_75=0.0,
                percentile_95=0.0,
                iqr_upper_bound=0.0,
                methods_used=METHODS_USED,
                message="No cases with calculated cost found",
            )

        costs = [float(case.total_cost) for case in cases]
        stats = compute_case_cost_stats(costs)

        self.db.execute(delete(CostAnomaly))
        for case in self.db.scalars(select(Case)).all():
            case.is_anomaly = False
        self.db.flush()

        anomalies_found = 0
        for case in cases:
            actual = float(case.total_cost)
            detection = self._evaluate_case(actual, stats)
            if not detection:
                continue

            anomaly_type, score = detection
            expected = Decimal(str(stats["median"])).quantize(Decimal("0.01"))
            actual_dec = Decimal(str(actual)).quantize(Decimal("0.01"))
            absolute_deviation = (actual_dec - expected).quantize(Decimal("0.01"))
            relative_percent = (
                (absolute_deviation / expected * Decimal("100"))
                if expected > 0
                else Decimal("0")
            ).quantize(Decimal("0.01"))

            self.db.add(
                CostAnomaly(
                    case_id=case.id,
                    anomaly_type=anomaly_type,
                    anomaly_score=Decimal(str(round(score, 4))),
                    actual_cost=actual_dec,
                    expected_cost=expected,
                    absolute_deviation=absolute_deviation,
                    relative_deviation_percent=relative_percent,
                    reason=self._build_reason(case, actual, stats, anomaly_type),
                    detected_at=datetime.now(timezone.utc),
                )
            )
            case.is_anomaly = True
            anomalies_found += 1

        self.db.commit()

        return AnomalyDetectResultSchema(
            cases_analyzed=len(cases),
            anomalies_found=anomalies_found,
            median_cost=stats["median"],
            percentile_75=stats["percentile_75"],
            percentile_95=stats["percentile_95"],
            iqr_upper_bound=stats["iqr_upper_bound"],
            methods_used=METHODS_USED,
            message=f"Detected {anomalies_found} suspicious cases",
        )

    def list_anomalies(
        self, page: int, page_size: int
    ) -> tuple[list[AnomalySchema], int]:
        total = self.db.scalar(select(func.count()).select_from(CostAnomaly)) or 0
        rows = list(
            self.db.scalars(
                select(CostAnomaly)
                .options(joinedload(CostAnomaly.case))
                .order_by(CostAnomaly.actual_cost.desc())
                .offset(get_offset(page, page_size))
                .limit(page_size)
            ).all()
        )

        return [self._to_schema(row) for row in rows], total

    def get_anomaly_detail(self, business_case_id: str) -> AnomalyDetailSchema | None:
        case = self.db.scalar(
            select(Case).where(Case.case_id == business_case_id)
        )
        if not case:
            return None

        anomaly = self.db.scalar(
            select(CostAnomaly).where(CostAnomaly.case_id == case.id)
        )
        if not anomaly:
            return None

        top_operations = list(
            self.db.scalars(
                select(Operation.operation_name)
                .where(Operation.case_id == case.id)
                .order_by(Operation.operation_cost.desc().nullslast())
                .limit(5)
            ).all()
        )

        return AnomalyDetailSchema(
            id=anomaly.id,
            case_id=case.case_id,
            anomaly_type=anomaly.anomaly_type,
            anomaly_score=anomaly.anomaly_score,
            actual_cost=anomaly.actual_cost,
            expected_cost=anomaly.expected_cost,
            absolute_deviation=anomaly.absolute_deviation,
            relative_deviation_percent=anomaly.relative_deviation_percent,
            reason=anomaly.reason,
            detected_at=anomaly.detected_at,
            operation_count=case.operation_count,
            total_duration_minutes=case.total_duration_minutes,
            top_operations=top_operations,
        )

    def _evaluate_case(
        self, actual: float, stats: dict[str, float]
    ) -> tuple[str, float] | None:
        triggers: list[tuple[str, float]] = []

        if stats["median"] > 0 and actual >= stats["median"] * MEDIAN_RATIO_THRESHOLD:
            ratio = actual / stats["median"]
            triggers.append(("median", ratio))

        if actual > stats["percentile_95"]:
            score = actual / stats["percentile_95"] if stats["percentile_95"] else 0
            triggers.append(("percentile_95", score))

        if actual > stats["iqr_upper_bound"]:
            score = (
                (actual - stats["iqr_upper_bound"]) / stats["iqr"]
                if stats["iqr"] > 0
                else 1.0
            )
            triggers.append(("iqr", score))

        z = z_score(actual, stats["mean"], stats["stdev"])
        if z > Z_SCORE_THRESHOLD:
            triggers.append(("z_score", z))

        if not triggers:
            return None

        priority = {
            "z_score": 5,
            "iqr": 4,
            "percentile_95": 3,
            "median": 1,
        }
        triggers.sort(key=lambda item: priority.get(item[0], 0), reverse=True)
        return triggers[0]

    def _build_reason(
        self,
        case: Case,
        actual: float,
        stats: dict[str, float],
        anomaly_type: str,
    ) -> str:
        median = stats["median"]
        ratio = actual / median if median > 0 else 0

        type_labels = {
            "median": "превышением медианы",
            "percentile_75": "превышением 75-го перцентиля",
            "percentile_95": "превышением 95-го перцентиля",
            "iqr": "методом IQR",
            "z_score": "высоким z-score",
        }
        method_text = type_labels.get(anomaly_type, anomaly_type)

        top_departments = self._get_top_departments(case.id)
        dept_text = ""
        if top_departments:
            dept_text = (
                f" Основной вклад внесли операции отделов: {', '.join(top_departments)}."
            )

        return (
            f"Кейс {case.case_id} признан подозрительным из-за {method_text}. "
            f"Стоимость составляет {actual:,.0f} руб., "
            f"что в {ratio:.1f} раза выше медианной ({median:,.0f} руб.)."
            f"{dept_text}"
        )

    def _get_top_departments(self, case_db_id: int) -> list[str]:
        rows = self.db.execute(
            select(Department.department_name, func.sum(Operation.operation_cost))
            .join(Operation, Operation.department_id == Department.id)
            .where(Operation.case_id == case_db_id)
            .group_by(Department.department_name)
            .order_by(func.sum(Operation.operation_cost).desc())
            .limit(2)
        ).all()
        return [row[0] for row in rows]

    def _to_schema(self, anomaly: CostAnomaly) -> AnomalySchema:
        case = anomaly.case
        return AnomalySchema(
            id=anomaly.id,
            case_id=case.case_id if case else str(anomaly.case_id),
            anomaly_type=anomaly.anomaly_type,
            anomaly_score=anomaly.anomaly_score,
            actual_cost=anomaly.actual_cost,
            expected_cost=anomaly.expected_cost,
            absolute_deviation=anomaly.absolute_deviation,
            relative_deviation_percent=anomaly.relative_deviation_percent,
            reason=anomaly.reason,
            detected_at=anomaly.detected_at,
        )
