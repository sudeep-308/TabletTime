from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.notification import NotificationType
from app.models.user import User
from app.schemas.notification import (
    DeviceRegisterRequest,
    DeviceRegisterResponse,
    NotificationResponse,
    NotificationTestRequest,
)
from app.services.notification_service import (
    create_notification,
    list_notifications,
    mark_notification_read,
    register_device_token,
)

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.post("/register-device", response_model=DeviceRegisterResponse, status_code=status.HTTP_201_CREATED)
def register_device(
    payload: DeviceRegisterRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record = register_device_token(db, current_user, payload.device_token, payload.platform)
    return DeviceRegisterResponse.model_validate(record)


@router.get("", response_model=list[NotificationResponse])
def get_notifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return [NotificationResponse.model_validate(item) for item in list_notifications(db, current_user)]


@router.get("/unread", response_model=list[NotificationResponse])
def get_unread_notifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return [
        NotificationResponse.model_validate(item)
        for item in list_notifications(db, current_user, unread_only=True)
    ]


@router.patch("/{notification_id}/read", response_model=NotificationResponse)
def read_notification(
    notification_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    notification = mark_notification_read(db, notification_id, current_user)
    return NotificationResponse.model_validate(notification)


@router.post("/test", response_model=NotificationResponse, status_code=status.HTTP_201_CREATED)
def send_test_notification(
    payload: NotificationTestRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    notification = create_notification(
        db,
        receiver_id=current_user.user_id,
        title=payload.title,
        message=payload.message,
        notification_type=NotificationType.SYSTEM,
    )
    return NotificationResponse.model_validate(notification)
