from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class CostAnomaly(Base):
    __tablename__ = "cost_anomalies"

    id: Mapped[int] = mapped_column(primary_key=True)
    case_id: Mapped[int] = mapped_column(ForeignKey("cases.id"))
    anomaly_type: Mapped[str] = mapped_column(String(64))
    anomaly_score: Mapped[Decimal | None] = mapped_column(Numeric(10, 4), nullable=True)
    actual_cost: Mapped[Decimal | None] = mapped_column(Numeric(14, 2), nullable=True)
    expected_cost: Mapped[Decimal | None] = mapped_column(Numeric(14, 2), nullable=True)
    absolute_deviation: Mapped[Decimal | None] = mapped_column(Numeric(14, 2), nullable=True)
    relative_deviation_percent: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    reason: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    detected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    case: Mapped["Case"] = relationship(back_populates="anomalies")
