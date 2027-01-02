from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.medicine import Medicine, MedicineStatus
from app.models.user import User, UserRole
from app.schemas.medicine import MedicineCreateRequest, MedicineUpdateRequest
from app.services.connection_service import is_connected


def _ensure_sender_connected(db: Session, sender: User, receiver_id: UUID) -> None:
    if sender.role != UserRole.SENDER.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only senders can manage medicines.",
        )
    if not is_connected(db, sender.user_id, receiver_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You must have an accepted family connection with this receiver.",
        )


def create_medicine(db: Session, sender: User, payload: MedicineCreateRequest) -> Medicine:
    _ensure_sender_connected(db, sender, payload.receiver_id)

    medicine = Medicine(
        receiver_id=payload.receiver_id,
        sender_id=sender.user_id,
        medicine_name=payload.medicine_name.strip(),
        dosage=payload.dosage.strip(),
        medicine_type=payload.medicine_type.value,
        quantity=payload.quantity,
        instructions=payload.instructions.strip() if payload.instructions else None,
        start_date=payload.start_date,
        end_date=payload.end_date,
        status=MedicineStatus.ACTIVE.value,
    )
    db.add(medicine)
    db.commit()
    db.refresh(medicine)
    return medicine


def list_medicines(
    db: Session,
    current_user: User,
    receiver_id: UUID | None = None,
) -> list[Medicine]:
    if current_user.role == UserRole.RECEIVER.value:
        return (
            db.query(Medicine)
            .filter(Medicine.receiver_id == current_user.user_id)
            .order_by(Medicine.created_at.desc())
            .all()
        )

    query = db.query(Medicine).filter(Medicine.sender_id == current_user.user_id)
    if receiver_id is not None:
        _ensure_sender_connected(db, current_user, receiver_id)
        query = query.filter(Medicine.receiver_id == receiver_id)
    return query.order_by(Medicine.created_at.desc()).all()


def get_medicine_by_id(db: Session, medicine_id: UUID, current_user: User) -> Medicine:
    medicine = db.query(Medicine).filter(Medicine.medicine_id == medicine_id).first()
    if not medicine:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Medicine not found.",
        )

    if current_user.role == UserRole.RECEIVER.value:
        if medicine.receiver_id != current_user.user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not authorized to view this medicine.",
            )
    else:
        if medicine.sender_id != current_user.user_id or not is_connected(
            db, current_user.user_id, medicine.receiver_id
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not authorized to access this family's medicine record.",
            )

    return medicine


def update_medicine(
    db: Session,
    medicine_id: UUID,
    sender: User,
    payload: MedicineUpdateRequest,
) -> Medicine:
    medicine = get_medicine_by_id(db, medicine_id, sender)
    _ensure_sender_connected(db, sender, medicine.receiver_id)

    update_data = payload.model_dump(exclude_unset=True)
    new_start = update_data.get("start_date", medicine.start_date)
    new_end = update_data.get("end_date", medicine.end_date)
    if new_start and new_end and new_end < new_start:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="end_date must be on or after start_date.",
        )

    if "medicine_name" in update_data and update_data["medicine_name"] is not None:
        medicine.medicine_name = update_data["medicine_name"].strip()
    if "dosage" in update_data and update_data["dosage"] is not None:
        medicine.dosage = update_data["dosage"].strip()
    if "medicine_type" in update_data and update_data["medicine_type"] is not None:
        medicine.medicine_type = update_data["medicine_type"].value
    if "quantity" in update_data and update_data["quantity"] is not None:
        medicine.quantity = update_data["quantity"]
    if "instructions" in update_data:
        medicine.instructions = (
            update_data["instructions"].strip() if update_data["instructions"] else None
        )
    if "start_date" in update_data:
        medicine.start_date = update_data["start_date"]
    if "end_date" in update_data:
        medicine.end_date = update_data["end_date"]

    db.commit()
    db.refresh(medicine)
    return medicine


def update_medicine_status(
    db: Session,
    medicine_id: UUID,
    sender: User,
    new_status: MedicineStatus,
) -> Medicine:
    medicine = get_medicine_by_id(db, medicine_id, sender)
    _ensure_sender_connected(db, sender, medicine.receiver_id)

    medicine.status = new_status.value
    db.commit()
    db.refresh(medicine)
    return medicine


def delete_medicine(db: Session, medicine_id: UUID, sender: User) -> None:
    medicine = get_medicine_by_id(db, medicine_id, sender)
    _ensure_sender_connected(db, sender, medicine.receiver_id)

    db.delete(medicine)
    db.commit()
