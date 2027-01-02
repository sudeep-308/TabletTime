from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.notification import NotificationStatus, NotificationType


class DeviceRegisterRequest(BaseModel):
    device_token: str = Field(..., min_length=10, max_length=512)
    platform: str = Field(default="android", pattern=r"^(android|ios|web)$")


class DeviceRegisterResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    token_id: UUID
    user_id: UUID
    platform: str
    updated_at: datetime


class NotificationTestRequest(BaseModel):
    title: str = Field(default="TabletTime Test Reminder", min_length=1, max_length=160)
    message: str = Field(
        default="Time to check your scheduled medicine reminder.",
        min_length=1,
        max_length=1000,
    )


class NotificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    notification_id: UUID
    receiver_id: UUID
    schedule_id: UUID | None = None
    occurrence_key: str | None = None
    title: str
    message: str
    notification_type: NotificationType
    status: NotificationStatus
    is_read: bool
    scheduled_at: datetime
    sent_at: datetime | None = None
    created_at: datetime
