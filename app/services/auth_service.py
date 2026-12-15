from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    verify_password,
)
from app.models.user import User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse

# Precomputed dummy hash to equalize response timing when email is not found
_DUMMY_HASH = hash_password("dummy-timing-equalizer-password")


async def register_user(db: AsyncSession, payload: RegisterRequest) -> User:
    normalized_email = payload.email.lower().strip()

    existing = await db.execute(select(User).where(User.email == normalized_email))
    if existing.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists.",
        )

    user = User(
        email=normalized_email,
        hashed_password=hash_password(payload.password),
        full_name=payload.full_name.strip(),
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def login_user(db: AsyncSession, payload: LoginRequest) -> TokenResponse:
    normalized_email = payload.email.lower().strip()

    result = await db.execute(select(User).where(User.email == normalized_email))
    user = result.scalar_one_or_none()

    # Always run Argon2 verify so missing-user and wrong-password take similar time
    candidate_hash = user.hashed_password if user is not None else _DUMMY_HASH
    password_valid = verify_password(payload.password, candidate_hash)

    if user is None or not password_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive.",
        )

    user_id_str = str(user.id)
    return TokenResponse(
        access_token=create_access_token(user_id=user_id_str, role=user.role.value),
        refresh_token=create_refresh_token(user_id=user_id_str),
    )