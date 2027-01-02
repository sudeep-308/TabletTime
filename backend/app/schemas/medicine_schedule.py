from datetime import date, datetime, time
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.medicine_schedule import ScheduleFrequency


class MedicineScheduleCreateRequest(BaseModel):
    medicine_id: UUID
    reminder_time: time
    frequency: ScheduleFrequency = ScheduleFrequency.DAILY
    timezone_name: str = Field(default="UTC", min_length=1, max_length=64)
    start_date: date
    end_date: date | None = None

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date and self.end_date < self.start_date:
            raise ValueError("end_date must be on or after start_date.")
        return self


class MedicineScheduleUpdateRequest(BaseModel):
    reminder_time: time | None = None
    frequency: ScheduleFrequency | None = None
    timezone_name: str | None = Field(default=None, min_length=1, max_length=64)
    start_date: date | None = None
    end_date: date | None = None


class MedicineScheduleStatusUpdateRequest(BaseModel):
    is_active: bool


class MedicineScheduleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    schedule_id: UUID
    medicine_id: UUID
    receiver_id: UUID
    reminder_time: time
    frequency: ScheduleFrequency
    timezone_name: str
    start_date: date
    end_date: date | None = None
    is_active: bool
    created_at: datetime


class TodayScheduleItemResponse(BaseModel):
    occurrence_key: str
    schedule_id: UUID
    medicine_id: UUID
    medicine_name: str
    dosage: str
    reminder_time: time
    scheduled_at_utc: datetime
    timezone_name: str
    frequency: ScheduleFrequency
