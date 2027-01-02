from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    create_password_reset_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.user import RevokedToken, User
from app.schemas.auth import (
    ForgotPasswordRequest,
    LoginRequest,
    RegisterRequest,
    ResetPasswordRequest,
)


def register_user(db: Session, payload: RegisterRequest) -> tuple[User, str, str]:
    normalized_email = payload.email.lower()
    existing = db.query(User).filter(User.email == normalized_email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user = User(
        full_name=payload.full_name.strip(),
        email=normalized_email,
        phone_number=payload.phone_number.strip() if payload.phone_number else None,
        password_hash=hash_password(payload.password),
        role=payload.role.value,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    access_token, _, _ = create_access_token(user.user_id, user.role)
    refresh_token, _, _ = create_refresh_token(user.user_id, user.role)
    return user, access_token, refresh_token


def authenticate_user(db: Session, payload: LoginRequest) -> tuple[User, str, str]:
    normalized_email = payload.email.lower()
    user = db.query(User).filter(User.email == normalized_email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated.",
        )

    access_token, _, _ = create_access_token(user.user_id, user.role)
    refresh_token, _, _ = create_refresh_token(user.user_id, user.role)
    return user, access_token, refresh_token


def revoke_token_if_valid(db: Session, token: str, expected_type: str) -> None:
    try:
        payload = decode_token(token, expected_type=expected_type)
    except HTTPException:
        return

    jti = payload.get("jti")
    exp = payload.get("exp")
    if not jti or not exp:
        return
    if db.query(RevokedToken).filter(RevokedToken.jti == jti).first():
        return

    expires_at = datetime.fromtimestamp(exp, tz=timezone.utc)
    db.add(RevokedToken(jti=jti, token_type=expected_type, expires_at=expires_at))
    db.commit()


def request_password_reset(db: Session, payload: ForgotPasswordRequest) -> str | None:
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user:
        return None
    reset_token, _, _ = create_password_reset_token(user.user_id, user.role)
    return reset_token


def reset_user_password(db: Session, payload: ResetPasswordRequest) -> None:
    token_data = decode_token(payload.reset_token, expected_type="reset")
    jti = token_data.get("jti")
    if jti and db.query(RevokedToken).filter(RevokedToken.jti == jti).first():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Password reset token has already been used.",
        )

    user_id = UUID(token_data["sub"])
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found.",
        )

    user.password_hash = hash_password(payload.new_password)
    if jti and token_data.get("exp"):
        db.add(
            RevokedToken(
                jti=jti,
                token_type="reset",
                expires_at=datetime.fromtimestamp(token_data["exp"], tz=timezone.utc),
            )
        )
    db.commit()
