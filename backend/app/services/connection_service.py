from datetime import datetime, timedelta, timezone
import secrets
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hash_code
from app.models.family_connection import ConnectionStatus, FamilyConnection, Invitation
from app.models.user import User, UserRole


def _ensure_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


def create_invitation(db: Session, sender: User) -> tuple[Invitation, str]:
    if sender.role != UserRole.SENDER.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only senders can generate family invitation codes.",
        )

    for _ in range(10):
        plain_code = f"{secrets.randbelow(1_000_000):06d}"
        code_hash = hash_code(plain_code)
        if not db.query(Invitation).filter(Invitation.code_hash == code_hash).first():
            expires_at = datetime.now(timezone.utc) + timedelta(
                minutes=settings.INVITATION_EXPIRE_MINUTES
            )
            invitation = Invitation(
                sender_id=sender.user_id,
                code_hash=code_hash,
                expires_at=expires_at,
                is_used=False,
            )
            db.add(invitation)
            db.commit()
            db.refresh(invitation)
            return invitation, plain_code

    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="Could not generate a unique invitation code. Please try again.",
    )


def join_with_invitation(db: Session, receiver: User, invitation_code: str) -> FamilyConnection:
    if receiver.role != UserRole.RECEIVER.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only receivers can redeem family invitation codes.",
        )

    code_hash = hash_code(invitation_code)
    invitation = db.query(Invitation).filter(Invitation.code_hash == code_hash).first()
    if not invitation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invalid invitation code.",
        )
    if invitation.is_used:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This invitation code has already been used.",
        )
    if _ensure_utc(invitation.expires_at) < datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This invitation code has expired.",
        )

    duplicate = (
        db.query(FamilyConnection)
        .filter(
            FamilyConnection.sender_id == invitation.sender_id,
            FamilyConnection.receiver_id == receiver.user_id,
            FamilyConnection.status.in_(
                [ConnectionStatus.PENDING.value, ConnectionStatus.ACCEPTED.value]
            ),
        )
        .first()
    )
    if duplicate:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A pending or active connection already exists with this sender.",
        )

    invitation.is_used = True
    connection = FamilyConnection(
        sender_id=invitation.sender_id,
        receiver_id=receiver.user_id,
        invitation_code=code_hash,
        status=ConnectionStatus.PENDING.value,
    )
    db.add(connection)
    db.commit()
    db.refresh(connection)
    return connection


def list_pending_requests(db: Session, current_user: User) -> list[FamilyConnection]:
    return (
        db.query(FamilyConnection)
        .filter(
            or_(
                FamilyConnection.sender_id == current_user.user_id,
                FamilyConnection.receiver_id == current_user.user_id,
            ),
            FamilyConnection.status == ConnectionStatus.PENDING.value,
        )
        .order_by(FamilyConnection.created_at.desc())
        .all()
    )


def list_accepted_connections(db: Session, current_user: User) -> list[FamilyConnection]:
    return (
        db.query(FamilyConnection)
        .filter(
            or_(
                FamilyConnection.sender_id == current_user.user_id,
                FamilyConnection.receiver_id == current_user.user_id,
            ),
            FamilyConnection.status == ConnectionStatus.ACCEPTED.value,
        )
        .order_by(FamilyConnection.accepted_at.desc())
        .all()
    )


def _get_connection_or_404(db: Session, connection_id: UUID) -> FamilyConnection:
    connection = (
        db.query(FamilyConnection)
        .filter(FamilyConnection.connection_id == connection_id)
        .first()
    )
    if not connection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Family connection not found.",
        )
    return connection


def accept_connection(db: Session, connection_id: UUID, current_user: User) -> FamilyConnection:
    connection = _get_connection_or_404(db, connection_id)
    if current_user.user_id != connection.sender_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the inviting sender can accept this connection request.",
        )
    if connection.status != ConnectionStatus.PENDING.value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only pending connection requests can be accepted.",
        )

    connection.status = ConnectionStatus.ACCEPTED.value
    connection.accepted_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(connection)
    return connection


def reject_connection(db: Session, connection_id: UUID, current_user: User) -> FamilyConnection:
    connection = _get_connection_or_404(db, connection_id)
    if current_user.user_id not in (connection.sender_id, connection.receiver_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to reject this connection request.",
        )
    if connection.status != ConnectionStatus.PENDING.value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only pending connection requests can be rejected.",
        )

    connection.status = ConnectionStatus.REJECTED.value
    db.commit()
    db.refresh(connection)
    return connection


def delete_connection(db: Session, connection_id: UUID, current_user: User) -> None:
    connection = _get_connection_or_404(db, connection_id)
    if current_user.user_id not in (connection.sender_id, connection.receiver_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to remove this family connection.",
        )
    db.delete(connection)
    db.commit()


def is_connected(db: Session, sender_id: UUID, receiver_id: UUID) -> bool:
    return (
        db.query(FamilyConnection)
        .filter(
            FamilyConnection.sender_id == sender_id,
            FamilyConnection.receiver_id == receiver_id,
            FamilyConnection.status == ConnectionStatus.ACCEPTED.value,
        )
        .first()
        is not None
    )
