from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.medication_log import MedicationLogStatus
from app.models.user import User
from app.schemas.medication_log import (
    MedicationLogCreateRequest,
    MedicationLogResponse,
    MedicationSummaryResponse,
)
from app.services.tracking_service import (
    compute_adherence_summary,
    list_medication_logs,
    record_medication_status,
)

router = APIRouter(prefix="/medication-logs", tags=["Medication Tracking"])


@router.post("", response_model=MedicationLogResponse, status_code=status.HTTP_201_CREATED)
def submit_medication_status(
    payload: MedicationLogCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    log = record_medication_status(db, current_user, payload)
    return MedicationLogResponse.model_validate(log)


@router.get("", response_model=list[MedicationLogResponse])
def get_medication_history(
    receiver_id: UUID | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return [
        MedicationLogResponse.model_validate(item)
        for item in list_medication_logs(db, current_user, receiver_id=receiver_id)
    ]


@router.get("/today", response_model=list[MedicationLogResponse])
def get_today_logs(
    receiver_id: UUID | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return [
        MedicationLogResponse.model_validate(item)
        for item in list_medication_logs(db, current_user, receiver_id=receiver_id, today_only=True)
    ]


@router.get("/missed", response_model=list[MedicationLogResponse])
def get_missed_logs(
    receiver_id: UUID | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return [
        MedicationLogResponse.model_validate(item)
        for item in list_medication_logs(
            db,
            current_user,
            receiver_id=receiver_id,
            status_filter=MedicationLogStatus.MISSED,
        )
    ]


@router.get("/summary", response_model=MedicationSummaryResponse)
def get_tracking_summary(
    receiver_id: UUID | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    logs = list_medication_logs(db, current_user, receiver_id=receiver_id)
    return compute_adherence_summary(logs)
