from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.family_connection import ConnectionStatus


class InvitationCreateResponse(BaseModel):
    invitation_id: UUID
    invitation_code: str
    expires_at: datetime
    message: str = "Share this 6-digit code with your family member."


class JoinConnectionRequest(BaseModel):
    invitation_code: str = Field(..., min_length=6, max_length=6, pattern=r"^\d{6}$")


class FamilyConnectionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    connection_id: UUID
    sender_id: UUID
    receiver_id: UUID
    status: ConnectionStatus
    created_at: datetime
    accepted_at: datetime | None = None
