from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Operation(Base):
    __tablename__ = "operations"

    id: Mapped[int] = mapped_column(primary_key=True)
    operation_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    case_id: Mapped[int] = mapped_column(ForeignKey("cases.id"))
    operation_name: Mapped[str] = mapped_column(String(255))
    operation_category: Mapped[str | None] = mapped_column(String(255), nullable=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id"))
    department_id: Mapped[int] = mapped_column(ForeignKey("departments.id"))
    timestamp_start: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    timestamp_end: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    duration_minutes: Mapped[int] = mapped_column(Integer)
    status: Mapped[str | None] = mapped_column(String(64), nullable=True)
    hourly_rate_used: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    rate_source: Mapped[str | None] = mapped_column(String(64), nullable=True)
    operation_cost: Mapped[Decimal | None] = mapped_column(Numeric(14, 2), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    case: Mapped["Case"] = relationship(back_populates="operations")
    employee: Mapped["Employee"] = relationship(back_populates="operations")
    department: Mapped["Department"] = relationship(back_populates="operations")
