from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.medication_log import MedicationLogStatus


class MedicationLogCreateRequest(BaseModel):
    schedule_id: UUID
    scheduled_at: datetime
    status: MedicationLogStatus
    notes: str | None = Field(default=None, max_length=1000)


class MedicationLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    log_id: UUID
    medicine_id: UUID
    schedule_id: UUID
    receiver_id: UUID
    occurrence_key: str
    status: MedicationLogStatus
    scheduled_at: datetime
    responded_at: datetime | None = None
    notes: str | None = None
    created_at: datetime


class MedicationSummaryResponse(BaseModel):
    total_due: int
    taken: int
    not_taken: int
    missed: int
    snoozed: int
    pending: int
    adherence_rate: float
