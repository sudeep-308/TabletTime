from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.notification import (
    DeviceToken,
    Notification,
    NotificationStatus,
    NotificationType,
)
from app.models.user import User


def register_device_token(
    db: Session,
    user: User,
    device_token: str,
    platform: str,
) -> DeviceToken:
    existing = db.query(DeviceToken).filter(DeviceToken.device_token == device_token).first()
    now = datetime.now(timezone.utc)
    if existing:
        existing.user_id = user.user_id
        existing.platform = platform
        existing.updated_at = now
        db.commit()
        db.refresh(existing)
        return existing

    record = DeviceToken(
        user_id=user.user_id,
        device_token=device_token,
        platform=platform,
        updated_at=now,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def create_notification(
    db: Session,
    receiver_id: UUID,
    title: str,
    message: str,
    notification_type: NotificationType = NotificationType.REMINDER,
    schedule_id: UUID | None = None,
    occurrence_key: str | None = None,
    scheduled_at: datetime | None = None,
) -> Notification:
    """Create a notification record, avoiding duplicates for the same occurrence & type."""
    if occurrence_key:
        existing = (
            db.query(Notification)
            .filter(
                Notification.receiver_id == receiver_id,
                Notification.occurrence_key == occurrence_key,
                Notification.notification_type == notification_type.value,
            )
            .first()
        )
        if existing:
            return existing

    now = datetime.now(timezone.utc)
    has_device = db.query(DeviceToken).filter(DeviceToken.user_id == receiver_id).first() is not None
    notification = Notification(
        receiver_id=receiver_id,
        schedule_id=schedule_id,
        occurrence_key=occurrence_key,
        title=title,
        message=message,
        notification_type=notification_type.value,
        status=NotificationStatus.SENT.value if has_device else NotificationStatus.PENDING.value,
        is_read=False,
        scheduled_at=scheduled_at or now,
        sent_at=now if has_device else None,
    )
    db.add(notification)
    db.commit()
    db.refresh(notification)
    return notification


def list_notifications(
    db: Session,
    user: User,
    unread_only: bool = False,
) -> list[Notification]:
    query = db.query(Notification).filter(Notification.receiver_id == user.user_id)
    if unread_only:
        query = query.filter(Notification.is_read.is_(False))
    return query.order_by(Notification.created_at.desc()).all()


def mark_notification_read(
    db: Session,
    notification_id: UUID,
    user: User,
) -> Notification:
    notification = (
        db.query(Notification)
        .filter(Notification.notification_id == notification_id)
        .first()
    )
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found.",
        )
    if notification.receiver_id != user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to modify this notification.",
        )
    notification.is_read = True
    if notification.status == NotificationStatus.SENT.value:
        notification.status = NotificationStatus.DELIVERED.value
    db.commit()
    db.refresh(notification)
    return notification
