from datetime import date, datetime, time, timezone
from enum import Enum
from uuid import uuid4

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, String, Time, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class ScheduleFrequency(str, Enum):
    DAILY = "daily"
    WEEKLY = "weekly"
    ALTERNATE_DAYS = "alternate_days"


class MedicineSchedule(Base):
    __tablename__ = "medicine_schedules"

    schedule_id: Mapped[object] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    medicine_id: Mapped[object] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("medicines.medicine_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    receiver_id: Mapped[object] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.user_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    reminder_time: Mapped[time] = mapped_column(Time, nullable=False)
    frequency: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default=ScheduleFrequency.DAILY.value,
    )
    timezone_name: Mapped[str] = mapped_column(String(64), nullable=False, default="UTC")
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
