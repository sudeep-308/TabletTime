from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.auth import MessageResponse
from app.schemas.medicine import (
    MedicineCreateRequest,
    MedicineResponse,
    MedicineStatusUpdateRequest,
    MedicineUpdateRequest,
)
from app.services.medicine_service import (
    create_medicine,
    delete_medicine,
    get_medicine_by_id,
    list_medicines,
    update_medicine,
    update_medicine_status,
)

router = APIRouter(prefix="/medicines", tags=["Medicines"])


@router.post("", response_model=MedicineResponse, status_code=status.HTTP_201_CREATED)
def add_medicine(
    payload: MedicineCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    medicine = create_medicine(db, current_user, payload)
    return MedicineResponse.model_validate(medicine)


@router.get("", response_model=list[MedicineResponse])
def get_medicines(
    receiver_id: UUID | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return [
        MedicineResponse.model_validate(med)
        for med in list_medicines(db, current_user, receiver_id=receiver_id)
    ]


@router.get("/{medicine_id}", response_model=MedicineResponse)
def get_medicine(
    medicine_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    medicine = get_medicine_by_id(db, medicine_id, current_user)
    return MedicineResponse.model_validate(medicine)


@router.put("/{medicine_id}", response_model=MedicineResponse)
def edit_medicine(
    medicine_id: UUID,
    payload: MedicineUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    medicine = update_medicine(db, medicine_id, current_user, payload)
    return MedicineResponse.model_validate(medicine)


@router.delete("/{medicine_id}", response_model=MessageResponse)
def remove_medicine(
    medicine_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    delete_medicine(db, medicine_id, current_user)
    return MessageResponse(message="Medicine deleted successfully.")


@router.patch("/{medicine_id}/status", response_model=MedicineResponse)
def change_medicine_status(
    medicine_id: UUID,
    payload: MedicineStatusUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    medicine = update_medicine_status(db, medicine_id, current_user, payload.status)
    return MedicineResponse.model_validate(medicine)
