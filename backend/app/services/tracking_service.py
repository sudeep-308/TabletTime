from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.family_connection import ConnectionStatus, FamilyConnection
from app.models.medication_log import MedicationLog, MedicationLogStatus
from app.models.medicine import Medicine
from app.models.medicine_schedule import MedicineSchedule
from app.models.notification import NotificationType
from app.models.user import User, UserRole
from app.schemas.medication_log import MedicationLogCreateRequest, MedicationSummaryResponse
from app.services.connection_service import is_connected
from app.services.notification_service import create_notification
from app.services.scheduling_service import build_occurrence_key


def _resolve_receiver_scope(
    db: Session,
    current_user: User,
    receiver_id: UUID | None = None,
) -> list[UUID]:
    if current_user.role == UserRole.RECEIVER.value:
        return [current_user.user_id]

    if receiver_id is not None:
        if not is_connected(db, current_user.user_id, receiver_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not connected to this receiver.",
            )
        return [receiver_id]

    links = (
        db.query(FamilyConnection)
        .filter(
            FamilyConnection.sender_id == current_user.user_id,
            FamilyConnection.status == ConnectionStatus.ACCEPTED.value,
        )
        .all()
    )
    return [link.receiver_id for link in links]


def record_medication_status(
    db: Session,
    current_user: User,
    payload: MedicationLogCreateRequest,
) -> MedicationLog:
    schedule = (
        db.query(MedicineSchedule)
        .filter(MedicineSchedule.schedule_id == payload.schedule_id)
        .first()
    )
    if not schedule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Medicine schedule not found.",
        )

    medicine = db.query(Medicine).filter(Medicine.medicine_id == schedule.medicine_id).first()
    if not medicine:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Associated medicine not found.",
        )

    if current_user.role == UserRole.RECEIVER.value:
        if schedule.receiver_id != current_user.user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not authorized to log this medicine.",
            )
    else:
        if not is_connected(db, current_user.user_id, schedule.receiver_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not connected to this receiver.",
            )

    scheduled_utc = (
        payload.scheduled_at.replace(tzinfo=timezone.utc)
        if payload.scheduled_at.tzinfo is None
        else payload.scheduled_at.astimezone(timezone.utc)
    )
    occurrence_key = build_occurrence_key(schedule.schedule_id, scheduled_utc)
    now = datetime.now(timezone.utc)

    existing = db.query(MedicationLog).filter(MedicationLog.occurrence_key == occurrence_key).first()
    if existing:
        existing.status = payload.status.value
        existing.responded_at = now if payload.status != MedicationLogStatus.PENDING else None
        if payload.notes is not None:
            existing.notes = payload.notes.strip() or None
        log = existing
    else:
        log = MedicationLog(
            medicine_id=medicine.medicine_id,
            schedule_id=schedule.schedule_id,
            receiver_id=schedule.receiver_id,
            occurrence_key=occurrence_key,
            status=payload.status.value,
            scheduled_at=scheduled_utc,
            responded_at=now if payload.status != MedicationLogStatus.PENDING else None,
            notes=payload.notes.strip() if payload.notes else None,
        )
        db.add(log)

    db.commit()
    db.refresh(log)

    # Alert connected sender if explicitly not taken or missed
    if payload.status in (MedicationLogStatus.NOT_TAKEN, MedicationLogStatus.MISSED):
        notif_type = (
            NotificationType.MISSED_DOSE
            if payload.status == MedicationLogStatus.MISSED
            else NotificationType.NOT_TAKEN
        )
        create_notification(
            db,
            receiver_id=medicine.sender_id,
            schedule_id=schedule.schedule_id,
            occurrence_key=occurrence_key,
            title=f"TabletTime Alert: {medicine.medicine_name}",
            message=(
                f"{medicine.medicine_name} ({medicine.dosage}) was marked as "
                f"{payload.status.value.replace('_', ' ')}."
            ),
            notification_type=notif_type,
            scheduled_at=scheduled_utc,
        )

    return log


def list_medication_logs(
    db: Session,
    current_user: User,
    receiver_id: UUID | None = None,
    status_filter: MedicationLogStatus | None = None,
    today_only: bool = False,
) -> list[MedicationLog]:
    receiver_ids = _resolve_receiver_scope(db, current_user, receiver_id)
    if not receiver_ids:
        return []

    query = db.query(MedicationLog).filter(MedicationLog.receiver_id.in_(receiver_ids))
    if status_filter is not None:
        query = query.filter(MedicationLog.status == status_filter.value)
    if today_only:
        now = datetime.now(timezone.utc)
        start_of_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = now.replace(hour=23, minute=59, second=59, microsecond=999999)
        query = query.filter(
            MedicationLog.scheduled_at >= start_of_day,
            MedicationLog.scheduled_at <= end_of_day,
        )

    return query.order_by(MedicationLog.scheduled_at.desc()).all()


def compute_adherence_summary(logs: list[MedicationLog]) -> MedicationSummaryResponse:
    taken = sum(1 for log in logs if log.status == MedicationLogStatus.TAKEN.value)
    not_taken = sum(1 for log in logs if log.status == MedicationLogStatus.NOT_TAKEN.value)
    missed = sum(1 for log in logs if log.status == MedicationLogStatus.MISSED.value)
    snoozed = sum(1 for log in logs if log.status == MedicationLogStatus.SNOOZED.value)
    pending = sum(1 for log in logs if log.status == MedicationLogStatus.PENDING.value)

    # Exclude still-pending occurrences from the adherence denominator.
    total_due = taken + not_taken + missed + snoozed
    adherence_rate = round((taken / total_due) * 100.0, 2) if total_due > 0 else 0.0

    return MedicationSummaryResponse(
        total_due=total_due,
        taken=taken,
        not_taken=not_taken,
        missed=missed,
        snoozed=snoozed,
        pending=pending,
        adherence_rate=adherence_rate,
    )
