from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.medicine import MedicineStatus, MedicineType


class MedicineCreateRequest(BaseModel):
    receiver_id: UUID
    medicine_name: str = Field(..., min_length=1, max_length=150)
    dosage: str = Field(..., min_length=1, max_length=80)
    medicine_type: MedicineType = MedicineType.TABLET
    quantity: int = Field(..., ge=0)
    instructions: str | None = Field(default=None, max_length=1000)
    start_date: date | None = None
    end_date: date | None = None

    @model_validator(mode="after")
    def validate_dates(self):
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValueError("end_date must be on or after start_date.")
        return self


class MedicineUpdateRequest(BaseModel):
    medicine_name: str | None = Field(default=None, min_length=1, max_length=150)
    dosage: str | None = Field(default=None, min_length=1, max_length=80)
    medicine_type: MedicineType | None = None
    quantity: int | None = Field(default=None, ge=0)
    instructions: str | None = Field(default=None, max_length=1000)
    start_date: date | None = None
    end_date: date | None = None


class MedicineStatusUpdateRequest(BaseModel):
    status: MedicineStatus


class MedicineResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    medicine_id: UUID
    receiver_id: UUID
    sender_id: UUID
    medicine_name: str
    dosage: str
    medicine_type: MedicineType
    quantity: int
    instructions: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    status: MedicineStatus
    created_at: datetime
