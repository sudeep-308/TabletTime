from datetime import date, datetime, timezone
from uuid import UUID
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.medicine import Medicine, MedicineStatus
from app.models.medicine_schedule import MedicineSchedule, ScheduleFrequency
from app.models.user import User, UserRole
from app.schemas.medicine_schedule import (
    MedicineScheduleCreateRequest,
    MedicineScheduleUpdateRequest,
    TodayScheduleItemResponse,
)
from app.services.connection_service import is_connected


def _get_zoneinfo(tz_name: str) -> ZoneInfo:
    try:
        return ZoneInfo(tz_name)
    except ZoneInfoNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid timezone: {tz_name}",
        ) from exc


def build_occurrence_key(schedule_id: UUID, scheduled_at_utc: datetime) -> str:
    """Create a deterministic unique identifier for one scheduled medicine occurrence."""
    utc_dt = scheduled_at_utc.astimezone(timezone.utc)
    return f"{schedule_id}:{utc_dt.strftime('%Y-%m-%dT%H:%MZ')}"


def _is_due_on_date(schedule: MedicineSchedule, target_date: date) -> bool:
    if not schedule.is_active:
        return False
    if target_date < schedule.start_date:
        return False
    if schedule.end_date and target_date > schedule.end_date:
        return False

    delta_days = (target_date - schedule.start_date).days
    if schedule.frequency == ScheduleFrequency.DAILY.value:
        return True
    if schedule.frequency == ScheduleFrequency.WEEKLY.value:
        return delta_days % 7 == 0
    if schedule.frequency == ScheduleFrequency.ALTERNATE_DAYS.value:
        return delta_days % 2 == 0
    return False


def _ensure_sender_owns_medicine(db: Session, sender: User, medicine_id: UUID) -> Medicine:
    if sender.role != UserRole.SENDER.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only senders can manage medicine schedules.",
        )
    medicine = db.query(Medicine).filter(Medicine.medicine_id == medicine_id).first()
    if not medicine:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Medicine not found.",
        )
    if medicine.sender_id != sender.user_id or not is_connected(
        db, sender.user_id, medicine.receiver_id
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to schedule reminders for this medicine.",
        )
    return medicine


def create_schedule(
    db: Session,
    sender: User,
    payload: MedicineScheduleCreateRequest,
) -> MedicineSchedule:
    medicine = _ensure_sender_owns_medicine(db, sender, payload.medicine_id)
    _get_zoneinfo(payload.timezone_name)

    schedule = MedicineSchedule(
        medicine_id=medicine.medicine_id,
        receiver_id=medicine.receiver_id,
        reminder_time=payload.reminder_time,
        frequency=payload.frequency.value,
        timezone_name=payload.timezone_name,
        start_date=payload.start_date,
        end_date=payload.end_date,
        is_active=True,
    )
    db.add(schedule)
    db.commit()
    db.refresh(schedule)
    return schedule


def list_schedules(
    db: Session,
    current_user: User,
    receiver_id: UUID | None = None,
    medicine_id: UUID | None = None,
) -> list[MedicineSchedule]:
    query = db.query(MedicineSchedule)

    if current_user.role == UserRole.RECEIVER.value:
        query = query.filter(MedicineSchedule.receiver_id == current_user.user_id)
    else:
        sender_meds = (
            db.query(Medicine.medicine_id)
            .filter(Medicine.sender_id == current_user.user_id)
            .subquery()
        )
        query = query.filter(MedicineSchedule.medicine_id.in_(sender_meds))
        if receiver_id is not None:
            if not is_connected(db, current_user.user_id, receiver_id):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You are not connected to this receiver.",
                )
            query = query.filter(MedicineSchedule.receiver_id == receiver_id)

    if medicine_id is not None:
        query = query.filter(MedicineSchedule.medicine_id == medicine_id)

    return query.order_by(MedicineSchedule.reminder_time.asc()).all()


def get_today_schedules(
    db: Session,
    current_user: User,
    receiver_id: UUID | None = None,
) -> list[TodayScheduleItemResponse]:
    target_receiver_id = current_user.user_id if current_user.role == UserRole.RECEIVER.value else receiver_id
    if current_user.role == UserRole.SENDER.value and target_receiver_id is not None:
        if not is_connected(db, current_user.user_id, target_receiver_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not connected to this receiver.",
            )

    query = db.query(MedicineSchedule, Medicine).join(
        Medicine, MedicineSchedule.medicine_id == Medicine.medicine_id
    )
    query = query.filter(
        MedicineSchedule.is_active.is_(True),
        Medicine.status == MedicineStatus.ACTIVE.value,
    )

    if current_user.role == UserRole.RECEIVER.value:
        query = query.filter(MedicineSchedule.receiver_id == current_user.user_id)
    else:
        query = query.filter(Medicine.sender_id == current_user.user_id)
        if target_receiver_id is not None:
            query = query.filter(MedicineSchedule.receiver_id == target_receiver_id)

    now_utc = datetime.now(timezone.utc)
    items: list[TodayScheduleItemResponse] = []
    for schedule, medicine in query.all():
        tz = ZoneInfo(schedule.timezone_name)
        local_today = now_utc.astimezone(tz).date()
        if not _is_due_on_date(schedule, local_today):
            continue
        scheduled_local = datetime.combine(local_today, schedule.reminder_time, tzinfo=tz)
        scheduled_utc = scheduled_local.astimezone(timezone.utc)
        items.append(
            TodayScheduleItemResponse(
                occurrence_key=build_occurrence_key(schedule.schedule_id, scheduled_utc),
                schedule_id=schedule.schedule_id,
                medicine_id=medicine.medicine_id,
                medicine_name=medicine.medicine_name,
                dosage=medicine.dosage,
                reminder_time=schedule.reminder_time,
                scheduled_at_utc=scheduled_utc,
                timezone_name=schedule.timezone_name,
                frequency=schedule.frequency,
            )
        )

    items.sort(key=lambda item: item.scheduled_at_utc)
    return items


def _get_schedule_for_sender(db: Session, schedule_id: UUID, sender: User) -> MedicineSchedule:
    schedule = (
        db.query(MedicineSchedule)
        .filter(MedicineSchedule.schedule_id == schedule_id)
        .first()
    )
    if not schedule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Medicine schedule not found.",
        )
    _ensure_sender_owns_medicine(db, sender, schedule.medicine_id)
    return schedule


def update_schedule(
    db: Session,
    schedule_id: UUID,
    sender: User,
    payload: MedicineScheduleUpdateRequest,
) -> MedicineSchedule:
    schedule = _get_schedule_for_sender(db, schedule_id, sender)
    update_data = payload.model_dump(exclude_unset=True)

    new_start = update_data.get("start_date", schedule.start_date)
    new_end = update_data.get("end_date", schedule.end_date)
    if new_end and new_end < new_start:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="end_date must be on or after start_date.",
        )
    if "timezone_name" in update_data and update_data["timezone_name"] is not None:
        _get_zoneinfo(update_data["timezone_name"])
        schedule.timezone_name = update_data["timezone_name"]
    if "reminder_time" in update_data and update_data["reminder_time"] is not None:
        schedule.reminder_time = update_data["reminder_time"]
    if "frequency" in update_data and update_data["frequency"] is not None:
        schedule.frequency = update_data["frequency"].value
    if "start_date" in update_data and update_data["start_date"] is not None:
        schedule.start_date = update_data["start_date"]
    if "end_date" in update_data:
        schedule.end_date = update_data["end_date"]

    db.commit()
    db.refresh(schedule)
    return schedule


def update_schedule_status(
    db: Session,
    schedule_id: UUID,
    sender: User,
    is_active: bool,
) -> MedicineSchedule:
    schedule = _get_schedule_for_sender(db, schedule_id, sender)
    schedule.is_active = is_active
    db.commit()
    db.refresh(schedule)
    return schedule


def delete_schedule(db: Session, schedule_id: UUID, sender: User) -> None:
    schedule = _get_schedule_for_sender(db, schedule_id, sender)
    db.delete(schedule)
    db.commit()
