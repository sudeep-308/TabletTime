from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.medication_log import MedicationLog
from app.models.user import User
from app.schemas.medication_log import MedicationSummaryResponse
from app.services.tracking_service import _resolve_receiver_scope, compute_adherence_summary


def _get_logs_in_window(
    db: Session,
    current_user: User,
    days: int | None = None,
    receiver_id: UUID | None = None,
) -> list[MedicationLog]:
    receiver_ids = _resolve_receiver_scope(db, current_user, receiver_id)
    if not receiver_ids:
        return []

    query = db.query(MedicationLog).filter(MedicationLog.receiver_id.in_(receiver_ids))
    if days is not None:
        cutoff = datetime.now(timezone.utc) - timedelta(days=days)
        query = query.filter(MedicationLog.scheduled_at >= cutoff)
    return query.all()


def get_overall_summary(
    db: Session,
    current_user: User,
    receiver_id: UUID | None = None,
) -> MedicationSummaryResponse:
    return compute_adherence_summary(_get_logs_in_window(db, current_user, None, receiver_id))


def get_daily_report(
    db: Session,
    current_user: User,
    receiver_id: UUID | None = None,
) -> MedicationSummaryResponse:
    return compute_adherence_summary(_get_logs_in_window(db, current_user, 1, receiver_id))


def get_weekly_report(
    db: Session,
    current_user: User,
    receiver_id: UUID | None = None,
) -> MedicationSummaryResponse:
    return compute_adherence_summary(_get_logs_in_window(db, current_user, 7, receiver_id))


def get_monthly_report(
    db: Session,
    current_user: User,
    receiver_id: UUID | None = None,
) -> MedicationSummaryResponse:
    return compute_adherence_summary(_get_logs_in_window(db, current_user, 30, receiver_id))
