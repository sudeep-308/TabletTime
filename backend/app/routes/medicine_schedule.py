from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.auth import MessageResponse
from app.schemas.medicine_schedule import (
    MedicineScheduleCreateRequest,
    MedicineScheduleResponse,
    MedicineScheduleStatusUpdateRequest,
    MedicineScheduleUpdateRequest,
    TodayScheduleItemResponse,
)
from app.services.scheduling_service import (
    create_schedule,
    delete_schedule,
    get_today_schedules,
    list_schedules,
    update_schedule,
    update_schedule_status,
)

router = APIRouter(prefix="/schedules", tags=["Reminder Schedules"])


@router.post("", response_model=MedicineScheduleResponse, status_code=status.HTTP_201_CREATED)
def add_schedule(
    payload: MedicineScheduleCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    schedule = create_schedule(db, current_user, payload)
    return MedicineScheduleResponse.model_validate(schedule)


@router.get("", response_model=list[MedicineScheduleResponse])
def get_schedules(
    receiver_id: UUID | None = Query(default=None),
    medicine_id: UUID | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return [
        MedicineScheduleResponse.model_validate(item)
        for item in list_schedules(db, current_user, receiver_id=receiver_id, medicine_id=medicine_id)
    ]


@router.get("/today", response_model=list[TodayScheduleItemResponse])
def get_todays_schedules(
    receiver_id: UUID | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_today_schedules(db, current_user, receiver_id=receiver_id)


@router.put("/{schedule_id}", response_model=MedicineScheduleResponse)
def edit_schedule(
    schedule_id: UUID,
    payload: MedicineScheduleUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    schedule = update_schedule(db, schedule_id, current_user, payload)
    return MedicineScheduleResponse.model_validate(schedule)


@router.delete("/{schedule_id}", response_model=MessageResponse)
def remove_schedule(
    schedule_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    delete_schedule(db, schedule_id, current_user)
    return MessageResponse(message="Medicine schedule deleted successfully.")


@router.patch("/{schedule_id}/status", response_model=MedicineScheduleResponse)
def change_schedule_status(
    schedule_id: UUID,
    payload: MedicineScheduleStatusUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    schedule = update_schedule_status(db, schedule_id, current_user, payload.is_active)
    return MedicineScheduleResponse.model_validate(schedule)
