from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.medication_log import MedicationSummaryResponse
from app.services.analytics_service import (
    get_daily_report,
    get_monthly_report,
    get_overall_summary,
    get_weekly_report,
)

router = APIRouter(prefix="/dashboard", tags=["Adherence Dashboard"])


@router.get("/summary", response_model=MedicationSummaryResponse)
def dashboard_summary(
    receiver_id: UUID | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_overall_summary(db, current_user, receiver_id=receiver_id)


@router.get("/daily", response_model=MedicationSummaryResponse)
def dashboard_daily(
    receiver_id: UUID | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_daily_report(db, current_user, receiver_id=receiver_id)


@router.get("/weekly", response_model=MedicationSummaryResponse)
def dashboard_weekly(
    receiver_id: UUID | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_weekly_report(db, current_user, receiver_id=receiver_id)


@router.get("/monthly", response_model=MedicationSummaryResponse)
def dashboard_monthly(
    receiver_id: UUID | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_monthly_report(db, current_user, receiver_id=receiver_id)


@router.get("/adherence")
def dashboard_adherence(
    receiver_id: UUID | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    summary = get_overall_summary(db, current_user, receiver_id=receiver_id)
    return {
        "adherence_rate": summary.adherence_rate,
        "taken": summary.taken,
        "total_due": summary.total_due,
    }
