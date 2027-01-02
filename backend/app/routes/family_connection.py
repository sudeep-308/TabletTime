from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.auth import MessageResponse
from app.schemas.family_connection import (
    FamilyConnectionResponse,
    InvitationCreateResponse,
    JoinConnectionRequest,
)
from app.services.connection_service import (
    accept_connection,
    create_invitation,
    delete_connection,
    join_with_invitation,
    list_accepted_connections,
    list_pending_requests,
    reject_connection,
)

router = APIRouter(prefix="/connections", tags=["Family Connections"])


@router.post("/invite", response_model=InvitationCreateResponse, status_code=status.HTTP_201_CREATED)
def generate_invitation(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    invitation, plain_code = create_invitation(db, current_user)
    return InvitationCreateResponse(
        invitation_id=invitation.invitation_id,
        invitation_code=plain_code,
        expires_at=invitation.expires_at,
    )


@router.post("/join", response_model=FamilyConnectionResponse, status_code=status.HTTP_201_CREATED)
def join_family(
    payload: JoinConnectionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    connection = join_with_invitation(db, current_user, payload.invitation_code)
    return FamilyConnectionResponse.model_validate(connection)


@router.get("/requests", response_model=list[FamilyConnectionResponse])
def get_pending_requests(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return [
        FamilyConnectionResponse.model_validate(conn)
        for conn in list_pending_requests(db, current_user)
    ]


@router.patch("/{connection_id}/accept", response_model=FamilyConnectionResponse)
def accept_request(
    connection_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    connection = accept_connection(db, connection_id, current_user)
    return FamilyConnectionResponse.model_validate(connection)


@router.patch("/{connection_id}/reject", response_model=FamilyConnectionResponse)
def reject_request(
    connection_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    connection = reject_connection(db, connection_id, current_user)
    return FamilyConnectionResponse.model_validate(connection)


@router.get("", response_model=list[FamilyConnectionResponse])
def get_connections(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return [
        FamilyConnectionResponse.model_validate(conn)
        for conn in list_accepted_connections(db, current_user)
    ]


@router.delete("/{connection_id}", response_model=MessageResponse)
def remove_connection(
    connection_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    delete_connection(db, connection_id, current_user)
    return MessageResponse(message="Family connection removed.")
